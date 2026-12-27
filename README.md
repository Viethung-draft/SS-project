# Xử lý âm thanh cho video ca nhạc

Đồ án Tín hiệu và hệ thống. Ứng dụng chạy trên máy người dùng, nhận MP4, WAV và MP3 tối đa 250 MB. Bạn có thể quan sát phổ, giảm tiếng ù và xì, chỉnh EQ ba dải, nghe đối chiếu rồi xuất MP4 hoặc WAV.

## Chạy trên Windows

Cài Python 3.13 bản 64-bit. Trên GitHub, chọn **Code → Download ZIP**, giải nén và mở PowerShell trong thư mục chứa `web.py`.

```powershell
python -m pip install --target .deps -r requirements.txt
python web.py
```

Mở [phòng thu trên máy](http://127.0.0.1:8765) bằng Chrome. Giữ cửa sổ PowerShell mở khi sử dụng. Nhấn Ctrl+C để dừng. Những lần sau chỉ cần chạy `python web.py`.

## Thử với mẫu guitar

1. Phát mẫu và tạm dừng trong giây đầu, khi chỉ có tiếng nền. Chọn cột gần 50 Hz để đọc tần số đỉnh và mức phổ.
2. Bật hoặc tắt **Lọc tiếng ù cố định** với hai tần số 50 và 100 Hz. Dùng **Nghe bản gốc** để so sánh.
3. Chọn video của bạn. Quan sát một đoạn ít nhạc và tìm đỉnh kéo dài qua nhiều thời điểm trước khi thử lọc. Đỉnh cao có thể đến từ nhạc cụ. Lọc cùng tần số sẽ làm giảm cả tiếng đàn.
4. Chỉnh mức giảm rè và EQ, chọn **Xuất bản đã chỉnh** rồi **Tải xuống**.

## Cách xử lý

Biểu đồ hiển thị mức đỉnh của 29 dải trên bản gốc, từ 20 Hz đến 20 kHz. FFT dùng 16.384 mẫu ở 48 kHz, khoảng cách giữa các điểm phổ xấp xỉ 2,93 Hz. Giá trị dB là mức phổ số tương đối. Biểu đồ giữ số đo khi tạm dừng.

Web Audio điều chỉnh mức giảm theo bảy dải khi nghe. Khi xuất, FFmpeg dùng bộ lọc phổ afftdn, notch và EQ nên kết quả có thể khác bản nghe thử. MP4 giữ luồng hình gốc và mã hóa âm thanh AAC. Tệp người dùng được xử lý cục bộ.
