#!/usr/bin/env python3
"""Sổ niêm phong lệnh quỹ giấy Thần Tài — chỉ ghi thêm, không bao giờ viết đè.

Mỗi sự kiện (mở lệnh, đóng lệnh) là một dòng JSON, khoá với dòng trước bằng SHA-256.
Lệnh cũ bị sửa hoặc xoá trong sổ lệnh thì sổ niêm phong ghi THÊM dòng "amended" /
"removed"; dòng cũ giữ nguyên nên ai cũng thấy.

Giới hạn cần nói thật: dòng "baseline" (lệnh có sẵn khi bắt đầu niêm phong) chỉ chứng minh
nội dung đã tồn tại từ ngày niêm phong, KHÔNG chứng minh nó được ghi trước khi lệnh diễn ra.

Dùng:
  python -X utf8 scripts/seal_trade_ledger.py seal            # ghi thêm sự kiện mới
  python -X utf8 scripts/seal_trade_ledger.py seal --stamp    # + đóng dấu thời gian OpenTimestamps
  python -X utf8 scripts/seal_trade_ledger.py publish         # niêm phong + đẩy lên TCS-COMMUNITY
  python -X utf8 scripts/seal_trade_ledger.py verify          # người ngoài tự kiểm (chỉ cần Python)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "data" / "live_trades_history.json"
SEAL_DIR = ROOT / "data" / "trade_seals"
PUBLIC_REMOTE = "https://github.com/TCS-PLATFORM-OFFICIAL/TCS-COMMUNITY.git"
# Bản sao riêng cho việc công bố: được phép reset --hard vì không ai làm việc trong đó.
PUBLIC_CLONE = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "TCS" / "community-seal"

# Chỉ công bố các trường này: không có ghi chú chiến lược hay điểm nội bộ.
OPEN_FIELDS = ("symbol", "action", "entry_date", "entry_price", "quantity", "currency")
CLOSE_FIELDS = ("exit_date", "exit_price", "pnl", "status")

PUBLIC_README = """# Sổ niêm phong lệnh — Quỹ GIẤY Thần Tài (tiền ảo)

- `ledger.jsonl`: mỗi dòng là một lần mở hoặc đóng lệnh, nối với dòng trước bằng SHA-256.
  Sổ chỉ ghi thêm. Lệnh bị sửa/xoá sau này hiện thành dòng `amended` / `removed`.
- `heads/`: mã băm cuối và bằng chứng thời gian OpenTimestamps (`.ots`), kiểm tại opentimestamps.org.
- Tự kiểm chuỗi (chỉ cần Python): `python verify_seals.py verify --dir .`

**Giới hạn:** dòng `baseline` là các lệnh đã có khi bắt đầu niêm phong. Chúng chỉ chứng minh nội dung
tồn tại từ ngày niêm phong, KHÔNG chứng minh được ghi trước khi lệnh diễn ra.
Đây không phải lời khuyên đầu tư.
"""


def _canonical(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _entry_hash(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()


def read_ledger(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def verify(entries: list[dict]) -> list[str]:
    errors: list[str] = []
    prev = None
    for i, e in enumerate(entries, 1):
        if e.get("seq") != i:
            errors.append(f"dòng {i}: số thứ tự sai")
        if e.get("prev_hash") != prev:
            errors.append(f"dòng {i}: không nối với dòng trước")
        if e.get("hash") != _entry_hash(e):
            errors.append(f"dòng {i}: nội dung đã bị sửa")
        prev = e.get("hash")
    return errors


def _events(trades: list[dict]) -> dict[tuple[str, str], dict]:
    events: dict[tuple[str, str], dict] = {}
    for t in trades:
        status = str(t.get("status", "")).upper()
        if not t.get("id") or not (status == "OPEN" or status.startswith("CLOSED")):
            continue
        events[(t["id"], "OPEN")] = {f: t.get(f) for f in OPEN_FIELDS}
        if status.startswith("CLOSED"):
            events[(t["id"], "CLOSE")] = {f: t.get(f) for f in CLOSE_FIELDS}
    return events


def new_entries(ledger: list[dict], trades: list[dict], now: str) -> list[dict]:
    sealed = {(e["trade_id"], e["kind"]): e["record"] for e in ledger}
    current = _events(trades)
    changes: list[tuple[str, str, str, dict | None]] = []
    for key, record in current.items():
        if key not in sealed:
            changes.append((*key, "new" if ledger else "baseline", record))
        elif sealed[key] != record:
            changes.append((*key, "amended", record))
    for key, record in sealed.items():
        if record is not None and key not in current:
            changes.append((*key, "removed", None))

    out: list[dict] = []
    prev = ledger[-1]["hash"] if ledger else None
    for offset, (trade_id, kind, change, record) in enumerate(changes, len(ledger) + 1):
        entry = {
            "seq": offset,
            "sealed_at_utc": now,
            "trade_id": trade_id,
            "kind": kind,
            "change": change,
            "record": record,
            "prev_hash": prev,
        }
        entry["hash"] = prev = _entry_hash(entry)
        out.append(entry)
    return out


def seal(history: Path, seal_dir: Path, allow_mass_change: bool = False) -> list[dict]:
    """Ghi thêm sự kiện mới. Raise ValueError nếu dữ liệu đầu vào không đáng tin."""
    raw = json.loads(history.read_text(encoding="utf-8"))
    trades = raw.get("trades", []) if isinstance(raw, dict) else raw
    if not _events(trades):
        # Sổ lệnh rỗng gần như chắc chắn là file hỏng — không được ghi "removed" hàng loạt.
        raise ValueError(f"{history} không có lệnh nào — dừng, không niêm phong")

    path = seal_dir / "ledger.jsonl"
    ledger = read_ledger(path)
    errors = verify(ledger)
    if errors:
        raise ValueError("Sổ niêm phong đã bị sửa: " + "; ".join(errors[:3]))

    added = new_entries(ledger, trades, datetime.now(timezone.utc).isoformat(timespec="seconds"))
    rewritten = sum(e["change"] in ("amended", "removed") for e in added)
    if rewritten > max(5, len(ledger) // 10) and not allow_mass_change:
        raise ValueError(f"{rewritten} dòng bị sửa/xoá cùng lúc — nghi sổ lệnh hỏng, cần người kiểm tra")
    if added:
        seal_dir.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as fd:
            fd.writelines(_canonical(e) + "\n" for e in added)
    return added


def stamp_head(seal_dir: Path) -> int:
    """Đóng dấu thời gian công khai cho mã băm cuối (chỉ gửi mã băm, không gửi nội dung)."""
    head = read_ledger(seal_dir / "ledger.jsonl")[-1]
    head_file = seal_dir / "heads" / f"head_{head['seq']:06d}.txt"
    if head_file.with_name(head_file.name + ".ots").exists():
        return 0
    head_file.parent.mkdir(parents=True, exist_ok=True)
    head_file.write_text(head["hash"] + "\n", encoding="utf-8", newline="\n")

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from ots_attest_2027 import cmd_stamp

    return cmd_stamp(argparse.Namespace(files=[str(head_file)], calendar=None, force=False))


def upgrade_proofs(seal_dir: Path) -> None:
    """Xin chứng thực khối Bitcoin cho vài bằng chứng gần nhất còn đang chờ."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ots_attest_2027 as ots

    pending = [
        str(p)
        for p in sorted((seal_dir / "heads").glob("*.ots"))[-5:]
        if not any(ots._has_bitcoin(s) for s in ots._walk(ots._deserialize(p).timestamp))
    ]
    if pending:
        ots.cmd_upgrade(argparse.Namespace(files=pending, rounds=1, require_bitcoin=False))


def _git(cwd: Path, *args: str) -> str:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    res = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                         encoding="utf-8", errors="replace", timeout=180, env=env)
    if res.returncode != 0:
        raise ValueError(f"git {args[0]} lỗi: {res.stderr.strip()[-300:]}")
    return res.stdout


def publish(history: Path, clone: Path, remote: str, stamp: bool = True) -> list[dict]:
    """Lấy sổ công khai mới nhất, ghi thêm, đóng dấu rồi đẩy. Lỗi giữa chừng thì lần sau làm lại."""
    if not (clone / ".git").exists():
        clone.parent.mkdir(parents=True, exist_ok=True)
        _git(clone.parent, "clone", "--depth", "1", remote, str(clone))
    _git(clone, "fetch", "--depth", "1", "origin", "main")
    _git(clone, "reset", "--hard", "-q", "FETCH_HEAD")
    _git(clone, "clean", "-fdq")

    seal_dir = clone / "trade-seals"
    added = seal(history, seal_dir)
    if stamp:
        # Đóng dấu là phần cộng thêm: lịch OpenTimestamps lỗi thì vẫn công bố, lần sau thử lại.
        try:
            stamp_head(seal_dir)
            upgrade_proofs(seal_dir)
        except Exception as exc:
            print(f"CẢNH BÁO: chưa đóng dấu thời gian được: {exc}")
    (seal_dir / "README.md").write_text(PUBLIC_README, encoding="utf-8", newline="\n")
    shutil.copyfile(Path(__file__), seal_dir / "verify_seals.py")

    _git(clone, "add", "trade-seals")
    if _git(clone, "status", "--porcelain", "trade-seals").strip():
        _git(clone, "commit", "-q", "-m", f"chore(trade-seals): +{len(added)} dong niem phong")
        _git(clone, "push", "-q", "origin", "HEAD:main")
    return added


def _write_status(degraded: bool, reason: str, added: int) -> None:
    """Cờ degraded được cảnh báo W10 của hệ thống tự bắt (data/*_latest.json)."""
    status = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "degraded": degraded, "reason": reason, "added": added}
    (ROOT / "data" / "trade_seal_publish_latest.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sổ niêm phong lệnh quỹ giấy (chỉ ghi thêm)")
    ap.add_argument("command", choices=["seal", "publish", "verify"])
    ap.add_argument("--stamp", action="store_true", help="đóng dấu OpenTimestamps mã băm cuối")
    ap.add_argument("--history", type=Path, default=HISTORY)
    ap.add_argument("--dir", type=Path, default=SEAL_DIR)
    ap.add_argument("--clone", type=Path, default=PUBLIC_CLONE)
    ap.add_argument("--remote", default=PUBLIC_REMOTE)
    args = ap.parse_args(argv)

    if args.command == "verify":
        entries = read_ledger(args.dir / "ledger.jsonl")
        errors = verify(entries)
        if errors or not entries:
            print("KHÔNG HỢP LỆ: " + ("; ".join(errors[:5]) if errors else "sổ trống"))
            return 1
        print(f"HỢP LỆ: {len(entries)} dòng nối liền · mã băm cuối {entries[-1]['hash']}")
        return 0

    try:
        if args.command == "publish":
            added = publish(args.history, args.clone, args.remote)
        else:
            added = seal(args.history, args.dir)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"LỖI: {exc}")
        if args.command == "publish":
            _write_status(degraded=True, reason=str(exc)[:300], added=0)
        return 1
    if args.command == "publish":
        _write_status(degraded=False, reason="", added=len(added))
    counts: dict[str, int] = {}
    for e in added:
        counts[e["change"]] = counts.get(e["change"], 0) + 1
    print(f"Đã ghi thêm {len(added)} dòng {counts or ''}".rstrip())
    if args.command == "seal" and args.stamp and (args.dir / "ledger.jsonl").exists():
        return stamp_head(args.dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
