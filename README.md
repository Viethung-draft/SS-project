# Hệ thống khử nhiễu và equalizer cho video ca nhạc

Đồ án môn **Tín hiệu và hệ thống**. Nhóm xây dựng ứng dụng web giúp người quay video ca nhạc tìm tiếng ù trên phổ tần số, giảm tiếng rè và điều chỉnh âm sắc. Bạn có thể nghe thay đổi ngay khi video đang phát, so sánh với bản gốc rồi lưu kết quả thành một tệp mới.

## Tài liệu đồ án

- [Tải báo cáo cuối kỳ (Word, DOCX)](https://raw.githubusercontent.com/Viethung-draft/SS-project/main/BaoCao_CuoiKy_XuLyAmThanh.docx)
- [Tải bài thuyết trình (PowerPoint, 20 slide, PPTX)](https://raw.githubusercontent.com/Viethung-draft/SS-project/main/ThuyetTrinh_XuLyAmThanh_HUST_v4.pptx)

## Thành viên nhóm

| Họ và tên | Mã số sinh viên |
| --- | --- |
| Nguyễn Việt Hưng | 202514680 |
| Vũ Đình Đăng Hiển | 202516776 |
| Đỗ Văn Đức | 202514650 |

## Cài đặt trên Windows

Ứng dụng chạy trên máy của bạn. Bạn cần Python 3.13 bản 64-bit, trình duyệt Chrome và kết nối Internet trong lần cài thư viện đầu tiên. Dự án có sẵn một đoạn guitar mẫu để bạn thử trước khi chọn video riêng.

### 1. Tải và giải nén

1. [Tải mã nguồn dạng ZIP](https://github.com/Viethung-draft/SS-project/archive/refs/heads/main.zip) hoặc chọn **Code → Download ZIP** trên GitHub.
2. Nhấp chuột phải vào tệp ZIP, chọn **Extract All…** rồi mở thư mục đã giải nén. Đi vào thư mục con cho đến khi thấy cả `web.py` và `requirements.txt`.
3. Nhấp vào thanh địa chỉ của File Explorer, gõ `powershell` rồi nhấn **Enter**. Cửa sổ lệnh sẽ mở ngay tại thư mục dự án.

### 2. Kiểm tra Python và cài thư viện

Chạy lệnh sau để xem phiên bản Python trên máy.

```powershell
python --version
```

Nếu máy chưa nhận lệnh, hãy cài [Python cho Windows](https://www.python.org/downloads/windows/), chọn **Add python.exe to PATH** nếu trình cài đặt có tùy chọn này, rồi mở lại PowerShell. Nếu máy đã có Python Launcher, bạn cũng có thể thay `python` bằng `py -3.13` trong các lệnh.

Cài thư viện vào thư mục `.deps` của dự án. Gói `imageio-ffmpeg` cung cấp FFmpeg để xử lý và xuất tệp.

```powershell
python -m pip install --target .deps -r requirements.txt
```

### 3. Mở ứng dụng

```powershell
python web.py
```

Khi PowerShell hiện địa chỉ, mở [http://127.0.0.1:8765](http://127.0.0.1:8765) bằng Chrome. Giữ cửa sổ PowerShell mở trong lúc sử dụng. Để dừng ứng dụng, quay lại cửa sổ đó và nhấn **Ctrl+C**.

**Những lần sau**, mở PowerShell trong thư mục dự án và chạy lại `python web.py`. Các tệp âm thanh và video được xử lý trên máy của bạn.

## Thử giảm tiếng ù với mẫu guitar

1. Nhấn **Phát** ở mục **Guitar mẫu**. Giây đầu tiên chỉ có tiếng nền. Tạm dừng trong khoảng này để giữ các cột phổ đứng yên.
2. Chọn cột gần **50 Hz** và đọc số đo phía trên biểu đồ. Chọn lại cột đó để trở về chế độ hiển thị đỉnh mạnh nhất toàn phổ.
3. Kéo **Rè và xì nền** về **0%**, giữ ba thanh EQ ở **0 dB** và bỏ chọn **Nghe bản gốc**. Như vậy bạn có thể nghe riêng tác dụng của bộ lọc tiếng ù.
4. Tua về đầu và phát lại hai lần, lần đầu tắt **Lọc tiếng ù cố định**, lần sau bật với giá trị `50, 100`. Giữ cùng âm lượng khi so sánh. Chú ý tiếng ù trong giây đầu và độ đầy của tiếng đàn sau đó.

## Xử lý video của bạn

### Chọn tệp và tìm vùng có tiếng rè

Nhấn **Chọn tệp** và mở một tệp tối đa **250 MB**. Khi đổi tệp, ứng dụng tắt lọc tiếng ù cố định và giữ các mức EQ, giảm rè đã chỉnh. Để bắt đầu từ đầu, chọn **Đặt lại EQ** và kéo **Rè và xì nền** về **0%**.

| Đầu vào | Tệp tải về |
| --- | --- |
| Video MP4 có âm thanh | `da-xu-ly.mp4` |
| Âm thanh WAV hoặc MP3 | `da-xu-ly.wav` |

Phát đoạn nghe rõ tiếng rè, ưu tiên khoảng nghỉ giữa hai câu hát. Trục ngang đi từ âm trầm đến âm cao. Cột càng cao thì thành phần mạnh nhất trong dải đó càng lớn. Chọn một cột để theo dõi khoảng tần số, vị trí đỉnh theo Hz và mức đỉnh theo dB.

**Biểu đồ luôn hiển thị bản gốc**, kể cả khi bạn đang nghe bản đã chỉnh. Một đỉnh cao có thể thuộc về giọng hát hoặc nhạc cụ. Hãy kiểm tra vài khoảng nghỉ để xem đỉnh có xuất hiện đều ở cùng một tần số hay không.

### Chọn cách giảm nhiễu

| Bạn nghe thấy gì? | Thao tác |
| --- | --- |
| Tiếng ù đều, có đỉnh hẹp kéo dài | Bật **Lọc tiếng ù cố định** và nhập tần số đỉnh. Ví dụ, nếu đỉnh nằm gần 50 Hz, thử nhập `50`. Chỉ thêm `100` nếu quan sát thấy tiếng ù ở đó. |
| Tiếng xì trải trên nhiều dải | Tăng dần **Rè và xì nền** từ 0%. Nếu tiếng hát bị đục hoặc tiếng đàn mất chi tiết, giảm lại. |
| Tiếng rè chỉ xuất hiện ở đoạn hát lớn | Nghe đối chiếu bản gốc. Nếu âm thanh đã méo do quá tải lúc thu, bộ lọc có thể chỉ cải thiện được một phần. |

Ô tần số nhận tối đa 12 số nguyên từ 20 đến 20.000 Hz, cách nhau bằng dấu phẩy. Ví dụ `50, 100` là hai tần số riêng biệt. Nhập `1000` cho 1 kHz. Bộ lọc cũng làm giảm tiếng nhạc trùng với tần số đã chọn.

### Chỉnh EQ và nghe đối chiếu

Mỗi thanh điều chỉnh từ −12 đến +12 dB. Thử thay đổi từng thanh khoảng 1–2 dB rồi nghe lại cùng một đoạn.

| Thanh chỉnh | Tần số mốc | Khi nào nên thử? |
| --- | --- | --- |
| Bass | 120 Hz | Tăng nếu âm trầm mỏng, giảm nếu tiếng bass lấn giọng hát. |
| Mid | 1 kHz | Tăng nhẹ nếu giọng hát chìm, giảm nếu tiếng trung quá gắt. |
| Treble | 6 kHz | Tăng để nghe rõ chi tiết, giảm nếu tiếng xì hoặc âm gió quá sắc. |

Bật **Nghe bản gốc** để nghe âm thanh ban đầu. Bỏ chọn để nghe các thay đổi. Nút **Đặt lại EQ** đưa ba thanh về 0 dB và giữ mức giảm nhiễu hiện tại.

### Xuất và lưu kết quả

1. Bỏ chọn **Nghe bản gốc** để kiểm tra lần cuối. Nút này chỉ đổi âm thanh nghe thử. Khi xuất, ứng dụng luôn dùng các thông số đã chỉnh.
2. Nhấn **Xuất bản đã chỉnh** và đợi mục **Sau xử lý** xuất hiện.
3. Phát thử kết quả rồi nhấn **Tải xuống**. Nếu muốn giữ nhiều phiên bản, hãy tải từng bản trước khi thay đổi thông số vì ứng dụng sẽ ẩn kết quả cũ khi bạn chỉnh tiếp.

## Nguyên lý xử lý tín hiệu

- **Phân tích phổ:** Web Audio lấy mẫu ở 48 kHz và dùng FFT 16.384 điểm. Hai điểm phổ liên tiếp cách nhau khoảng 2,93 Hz. Giao diện gom các điểm thành 29 dải từ 20 Hz đến 20 kHz và hiển thị mức đỉnh mỗi dải.
- **Nghe trực tiếp:** Trình duyệt dùng bộ lọc notch cho các tần số đã chọn, điều chỉnh mức giảm theo bảy dải, sau đó áp dụng EQ và nén động để hạn chế đỉnh âm lớn.
- **Xuất tệp:** FFmpeg giảm nhiễu phổ bằng `afftdn` khi mức giảm rè lớn hơn 0%, áp dụng notch, EQ và giới hạn biên độ. Với MP4, chương trình sao chép luồng hình và mã hóa âm thanh AAC. Hai cách giảm nhiễu có thể cho kết quả nghe khác nhau, vì vậy hãy nghe mục **Sau xử lý** trước khi tải.

## Xử lý lỗi thường gặp

| Hiện tượng | Cách kiểm tra |
| --- | --- |
| PowerShell báo thiếu `web.py` hoặc `requirements.txt` | Chạy `dir` để kiểm tra thư mục hiện tại. Mở lại PowerShell tại thư mục chứa cả hai tệp. |
| Xuất tệp báo thiếu `imageio_ffmpeg` | Chạy lại lệnh cài thư viện ở bước 2 và đợi quá trình cài đặt hoàn tất. |
| Chrome không mở được trang | Kiểm tra cửa sổ chạy `python web.py` và dùng đúng địa chỉ `http://127.0.0.1:8765`. |
| Kéo EQ nhưng chưa nghe thấy thay đổi | Phát trình nghe ở đầu trang và bỏ chọn **Nghe bản gốc**. Trình phát **Sau xử lý** phát bản đã xuất. |
| Xuất video thất bại | Kiểm tra tệp có âm thanh, dung lượng tối đa 250 MB và xem thông báo lỗi FFmpeg trong PowerShell. |