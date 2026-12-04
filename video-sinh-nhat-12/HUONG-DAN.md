# Video "Hành trình 12 năm" – mừng sinh nhật con (24/12/2015 – 24/12/2026)

**File video:** `video-sinh-nhat-12-tuoi.mp4`. Video dọc 1080×1920 (hợp với Zalo, Facebook, TikTok), dài 66 giây, có nhạc nền hộp nhạc.

## Bố cục
1. **Mở đầu (0–6s):** sao băng, ngày 24.12.2015 "Đêm Giáng sinh năm ấy, một ngôi sao nhỏ đã đến bên bố mẹ", rồi chữ vàng "12 NĂM".
2. **12 chương (6–54s):** mỗi năm từ 2015 đến 2026 có 4 giây, gồm 1 khung ảnh polaroid, số năm, số tuổi, lời nhắn và thanh hành trình chạy dần.
3. **Kết (54–66s):** pháo hoa, số 12 lớn, "Chúc mừng sinh nhật", lời chúc, giai điệu Happy Birthday.

## Thêm ảnh của con
- Bỏ ảnh vào thư mục `anh/`, đặt tên theo năm: `2015.jpg`, `2016.jpg`, … `2026.jpg`. Mỗi năm 1 ảnh, ưu tiên ảnh vuông hoặc ảnh có mặt con ở giữa.
- Năm nào chưa có ảnh thì video tự hiện khung trang trí (biểu tượng + "Ảnh năm …").

## Sửa chữ
Mở `config.js` để đổi tên con (`tenCon`), lời ký, lời nhắn từng năm và lời chúc.

## Dựng lại video
```
node render.js            # xuất video-sinh-nhat-12-tuoi.mp4
node render.js --preview  # chỉ xuất vài ảnh xem thử vào xem-thu/
```
Nhạc nền do `nhac.py` tự tổng hợp nên không vướng bản quyền. Font chữ Be Vietnam Pro, Dancing Script và Pacifico dùng giấy phép OFL.
