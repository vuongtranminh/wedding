# Lưu lời chúc / xác nhận tham dự vào Google Sheet

> **Đã cài xong (06/12/2026)**
> - Sheet: https://docs.google.com/spreadsheets/d/1feprJhe68w2FPzZe7C9VB4rtw8OKsbn5ZlFkobL97_w/edit (tab **LoiChuc**)
> - Apps Script: dự án "Thiệp cưới – Lưu lời chúc" tại https://script.google.com/home
> - Web App URL đã dán vào `RSVP_ENDPOINT` trong `index.html`.
>
> Phần dưới chỉ cần khi muốn cài lại từ đầu. Script đang mở sheet theo `SHEET_ID` trong Code.gs.

Làm một lần, khoảng 5 phút.

## 1. Tạo Google Sheet
1. Vào https://sheets.new (đăng nhập Google của bạn), đặt tên ví dụ **Thiệp cưới – Lời chúc**.
2. Menu **Tiện ích mở rộng → Apps Script**.

## 2. Dán mã
1. Xoá hết nội dung trong `Code.gs` của Apps Script.
2. Dán toàn bộ nội dung file [Code.gs](Code.gs) trong thư mục này vào, bấm **Lưu** (biểu tượng đĩa).

## 3. Triển khai thành Web App
1. Bấm **Triển khai (Deploy) → Tùy chọn triển khai mới (New deployment)**.
2. Bấm biểu tượng bánh răng → chọn **Ứng dụng web (Web app)**.
3. Điền:
   - **Thực thi với tư cách (Execute as):** Tôi (Me)
   - **Người có quyền truy cập (Who has access):** **Bất kỳ ai (Anyone)**
4. Bấm **Triển khai** → **Cấp quyền truy cập** → chọn tài khoản Google của bạn.
   Nếu hiện "Google chưa xác minh ứng dụng này": bấm **Nâng cao → Đi tới … (không an toàn)** → **Cho phép**
   (đây là script của chính bạn, chỉ ghi vào sheet này).
5. Sao chép **URL ứng dụng web**, dạng `https://script.google.com/macros/s/XXXX/exec`.

## 4. Dán URL vào thiệp
Mở `index.html`, tìm dòng:

```js
const RSVP_ENDPOINT = '';
```

dán URL vào giữa hai dấu nháy:

```js
const RSVP_ENDPOINT = 'https://script.google.com/macros/s/XXXX/exec';
```

Rồi build lại file gộp:

```bash
python3 build_single.py
```

## Kết quả
- Mỗi lần khách bấm **Gửi lời chúc & xác nhận tham dự**, sheet **LoiChuc** có thêm 1 dòng:
  Thời gian · Tên · Quan hệ · Lời chúc · Tham dự.
- Phần lời chúc trên thiệp đọc lại từ sheet, nên mọi khách đều thấy lời chúc của nhau.
  Cột **Tham dự** không hiện cho khách, chỉ bạn xem trong sheet.
- Muốn ẩn một lời chúc khỏi thiệp: xoá ô **Lời chúc** của dòng đó (hoặc xoá cả dòng).

## Khi sửa Code.gs
Sau khi sửa mã trong Apps Script phải **Triển khai → Quản lý các bản triển khai → ✏️ → Phiên bản: Phiên bản mới → Triển khai**,
URL giữ nguyên nên không cần sửa thiệp.
