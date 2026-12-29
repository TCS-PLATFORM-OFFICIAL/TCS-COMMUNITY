# Sổ niêm phong lệnh — Quỹ GIẤY Thần Tài (tiền ảo)

- `ledger.jsonl`: mỗi dòng là một lần mở hoặc đóng lệnh, nối với dòng trước bằng SHA-256.
  Sổ chỉ ghi thêm. Lệnh bị sửa/xoá sau này hiện thành dòng `amended` / `removed`.
- `heads/`: mã băm cuối và bằng chứng thời gian OpenTimestamps (`.ots`), kiểm tại opentimestamps.org.
- Tự kiểm chuỗi (chỉ cần Python): `python verify_seals.py verify --dir .`

**Giới hạn:** dòng `baseline` là các lệnh đã có khi bắt đầu niêm phong. Chúng chỉ chứng minh nội dung
tồn tại từ ngày niêm phong, KHÔNG chứng minh được ghi trước khi lệnh diễn ra.
Đây không phải lời khuyên đầu tư.
