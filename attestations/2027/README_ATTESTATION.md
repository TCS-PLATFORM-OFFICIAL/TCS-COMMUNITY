# BẰNG CHỨNG CÔNG KHAI TRƯỚC KỲ (EX-ANTE ATTESTATION) — THIÊN CƠ SÁCH 2027

**Attestation ID:** `TCS-2027-EXANTE-20261229` · **Ngày chốt:** 29/12/2026 (Việt Nam, UTC+7)
**Mã băm nội dung (SHA-256):** `5e2d85bd7c65b4073a7e2166b6741aa40062c828e6ab5126658a2dbc3badffa1`
**Tag phát hành:** `v2027.0-preregistered-20261229`

---

## 1. Chuyện này để làm gì (giải thích đơn giản)

Ai cũng có thể "đoán" sau khi sự việc đã xảy ra. Để chứng minh bộ dự báo năm 2027 đã được **chốt
trước** khi sự việc xảy ra, chúng tôi **không công bố nội dung** (đây là sản phẩm thu phí) mà chỉ công bố:

1. **Mã băm SHA-256** của toàn bộ bộ dự báo (như dấu niêm phong: đổi 1 chữ là mã băm đổi),
2. **Bằng chứng thời gian OpenTimestamps** — mã băm được gửi lên các lịch công khai, sau vài giờ sẽ
   được khóa vào **một block của chuỗi Bitcoin**.

Nghĩa là: kể từ sau khi block Bitcoin đó được đào, **không ai — kể cả chúng tôi — sửa được bộ dự báo
2027 mà không làm lộ** (vì mã băm sẽ không còn khớp). Khi hết năm 2027, bên thứ ba sẽ mở niêm phong và
tự kiểm chứng bằng 2 lệnh đơn giản (mục 4).

> Cách kiểm nhanh: **niêm phong mở công khai ngày 29/12/2026 → công bố nội dung sau khi kỳ dự báo kết
> thúc → mã băm trùng khớp → chứng minh bộ dự báo đã có từ 29/12/2026.**

---

## 2. Dữ liệu được niêm phong (các sự thật công khai)

| Hạng mục | Giá trị |
|---|---|
| Sản phẩm | Thiên Cơ Sách 2027 (Đinh Mùi) |
| Số ô dự báo | **144** ô = 12 tháng × 12 diễn tiến |
| Cấu trúc nguồn | Hợp nhất 1-1 hai nguồn: **EXCEL** (bảng dự báo nhập từ workbook) + **FACTORY** (máy sinh) |
| Dải thời gian bao phủ | 09/12/2026 → 28/11/2027 |
| Ô thiếu cửa sổ ngày | **0** |
| Ô trùng mã định danh | **0** |
| Năm bản ghi | 2026 (2 tháng đầu kỳ) và 2027 |
| Kích thước tệp niêm phong | 671.712 byte |
| Digest tệp `forecast_2027_parsed.json` | `5e2d85bd7c65b4073a7e2166b6741aa40062c828e6ab5126658a2dbc3badffa1` |
| Digest tệp `forecast_2027_preregistered_20261229.json` | giống hệt trên (cùng nội dung, khác tên lưu trữ) |

### Ranh giới trung thực (đọc kỹ mục này)

Niêm phong được thực hiện ngày **29/12/2026 11:24 (giờ VN)**. Tại thời điểm đó:

- **137/144 ô** còn mở cửa sổ ngày (chưa kết thúc) → **nằm trong phần "dự báo trước"**.
- **135/144 ô** có cửa sổ ngày **bắt đầu sau** ngày niêm phong → hoàn toàn chưa xảy ra.
- **7/144 ô** (`CANH_TY-DT01` … `CANH_TY-DT07`, cửa sổ kết thúc từ 11/12 đến 26/12/2026) **đã đóng trước
  ngày niêm phong** → vẫn nằm trong bộ 144 ô, **nhưng không được tính vào phần dự báo trước**; 7 ô này
  được tách riêng thành một lô chấm minh bạch (audit batch) khi công bố.

Nói cách khác: chúng tôi **không** tuyên bố "toàn bộ 144 ô đều được chốt trước khi sự việc xảy ra".
Con số đúng là: **137 ô** có cửa sổ còn mở tại thời điểm niêm phong, trong đó **135 ô** chưa bắt đầu.

---

## 3. Tệp trong thư mục này

| Tệp | Ý nghĩa |
|---|---|
| `forecast_2027_parsed.json.sha256` | Dòng mã băm để kiểm tệp nội dung khi mở niêm phong |
| `forecast_2027_parsed.json.ots` | Bằng chứng thời gian OpenTimestamps cho tệp nội dung |
| `forecast_2027_preregistered_20261229.sha256` | Bản lưu trữ mã băm (tên tệp khác, cùng digest) |
| `forecast_2027_preregistered_20261229.sha256.ots` | Bằng chứng thời gian cho chính tệp `.sha256` |
| `PROOF_PENDING_ATTESTATIONS.txt` | Cây bằng chứng (4 lịch công khai đã nhận) in ra lúc niêm phong |
| `METADATA.json` | Siêu dữ liệu (digest, cấu trúc, danh sách tệp + mã băm từng tệp) |

**KHÔNG công bố:** nội dung dự báo (`forecast_2027_parsed.json`) — sản phẩm thu phí. Chỉ công bố
mã băm + bằng chứng thời gian.

---

## 4. Cách tự kiểm chứng (bên thứ ba, không cần tin chúng tôi)

### Bước A — Kiểm mã băm (khi nội dung được công bố)

```bash
# Linux / macOS
sha256sum -c forecast_2027_parsed.json.sha256
# → forecast_2027_parsed.json: OK

# Windows PowerShell
(Get-FileHash .\forecast_2027_parsed.json -Algorithm SHA256).Hash
# → so với 5e2d85bd7c65b4073a7e2166b6741aa40062c828e6ab5126658a2dbc3badffa1
```

### Bước B — Kiểm bằng chứng thời gian

```bash
pip install opentimestamps-client
ots upgrade forecast_2027_parsed.json.ots      # tải chứng thực block Bitcoin mới nhất
ots verify  forecast_2027_parsed.json.ots      # đối chiếu digest + block
ots info    forecast_2027_parsed.json.ots      # xem rõ: "Bitcoin block #<số>"
```

Kết quả đúng phải hiện **một số hiệu block Bitcoin** (ví dụ `Bitcoin block #878123`) — đó là thời
điểm bất khả xâm phạm của mã băm. Nếu chỉ thấy `PendingAttestation` thì chạy lại `ots upgrade`
(chứng thực Bitcoin cần vài giờ sau khi gửi lên lịch).

### Bước C — Kiểm chéo độc lập

Mọi thao tác trên đều dùng **thư viện + lịch công khai của OpenTimestamps** (không phải hệ thống của
chúng tôi): <https://opentimestamps.org> · lịch đã nhận: `a.pool.opentimestamps.org`,
`b.pool.opentimestamps.org`, `a.pool.eternitywall.com`, `ots.btc.catallaxy.com`.

---

## 5. Trạng thái bằng chứng

- `29/12/2026 11:24 ICT` — **PENDING_BITCOIN_CONFIRMATION**: cả 4 lịch công khai đã nhận (xem
  `PROOF_PENDING_ATTESTATIONS.txt`).
- Sau **3–6 giờ** (hoặc phiên sáng 30/12/2026) — chạy `ots upgrade` để khóa **số hiệu block Bitcoin**
  vào tệp `.ots`, rồi **cập nhật lại tệp `.ots` đã nâng cấp** vào bản phát hành này. Sau bước này,
  bằng chứng là **vĩnh viễn** (không phụ thuộc máy chủ nào của chúng tôi).

---

## 6. Kết quả đo lường quá khứ (tham chiếu)

Bộ quy tắc chấm điểm và toàn bộ kết quả 2025–2026 được công khai ở thư mục `track-record/` của repo
này: <https://github.com/TCS-PLATFORM-OFFICIAL/TCS-COMMUNITY/tree/main/track-record>

Tóm tắt (tính đến 29/12/2026): **397/415 ô** dự báo 2025–2026 đã chấm theo bộ quy tắc cố định —
**211 HIT / 103 PARTIAL / 83 MISS** → **66,1% khớp chặt**, **79,1% khớp nới rộng** (HIT + PARTIAL).
18 ô còn lại chưa chấm (17 ô không có cửa sổ ngày trong văn bản gốc + 1 ô chưa hết cửa sổ).

---

## 7. Miễn trừ trách nhiệm

Tài liệu này là bằng chứng thời gian cho **một sản phẩm phân tích, tư vấn tham khảo**. Không phải
khuyến nghị đầu tư, không cam kết lợi nhuận, không bảo đảm tính đúng của dự báo. Người dùng tự chịu
trách nhiệm với quyết định của mình.

---

## English summary

This folder is a **public ex-ante attestation** for the paid "Thien Co Sach 2027" forecast book
(144 forecast cells, 12 months × 12 developments, merged from two independent producers: EXCEL + FACTORY).
The forecast **content is not published** (paid product); only its **SHA-256 digest** and
**OpenTimestamps proofs** are published. Sealed on 2026-12-29.

Honest boundary: at sealing time **137 of 144 cells** still had open date windows (135 not yet started);
**7 cells** had already closed before sealing and are therefore *excluded* from the "blind forecast" claim.

Verify at reveal time: `sha256sum -c forecast_2027_parsed.json.sha256` then
`ots upgrade` / `ots verify` / `ots info` on `forecast_2027_parsed.json.ots`.
