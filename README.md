# Poscake Order Weight Updater

Công cụ dòng lệnh (CLI) giúp tự động cập nhật khối lượng cho danh sách đơn hàng Poscake một cách nhanh chóng và chính xác. Tool hỗ trợ quét thông tin đơn và phân phối lại khối lượng mục tiêu cho các sản phẩm trong đơn.

## Tính năng chính
- **Nhập liệu thông minh**: Tự động lọc lấy Mã đơn hàng (Order ID) từ các đường link dạng `.../29/01/54/123930`.
- **Hiển thị chi tiết**: Xem trước tên sản phẩm và khối lượng hiện tại của từng đơn trước khi xử lý.
- **Phân phối khối lượng thông minh**:
    - Tự động chia `Target Weight` (Khối lượng mục tiêu) cho tất cả sản phẩm trong đơn.
    - **Làm tròn đẹp**: Ưu tiên chia khối lượng thành các số tròn trăm (ví dụ 1600g, 1700g).
    - Đảm bảo **Tổng khối lượng** luôn chính xác tuyệt đối bằng `Target Weight`.
- **Giao diện hiện đại**: Sử dụng thanh tiến trình (Progress bar), bảng thống kê màu sắc trực quan (Rich library).

## Yêu cầu tệp cài đặt
- Python 3.8+
- Các thư viện phụ thuộc (cài đặt qua `requirements.txt`)

## Cài đặt

1. **Clone hoặc tải source code về máy.**
2. **Cài đặt thư viện:**
   Mở terminal tại thư mục dự án và chạy:
   ```bash
   pip install -r requirements.txt
   ```
3. **Cấu hình:**
   Tạo file `.env` (hoặc chỉnh sửa file có sẵn) và điền thông tin API của bạn:
   ```ini
   shop_id=YOUR_SHOP_ID
   api_key=YOUR_API_KEY
   ```

## Hướng dẫn sử dụng

1. **Chạy chương trình:**
   ```bash
   python main.py
   ```

2. **Nhập danh sách đơn:**
   - Paste danh sách mã đơn hoặc đường link vào màn hình console.
   - Nhấn **Enter** xuống dòng.
   - Nhấn **Enter** thêm một lần nữa để xác nhận kết thúc nhập.

3. **Nhập khối lượng mục tiêu:**
   - Nhập số Gram bạn muốn set cho đơn hàng (ví dụ: `5000` cho 5kg).
   - Tool sẽ hiện xác nhận quy đổi ra Kg (ví dụ: `5.0 kg`).

4. **Xác nhận và Xử lý:**
   - Nhập `y` để bắt đầu.
   - Theo dõi tiến trình chạy trên màn hình.
   - Xem báo cáo Thành công/Thất bại sau khi hoàn tất.

## Logic phân phối cân nặng
Tool không chia đều máy móc (ví dụ 3333g) mà cố gắng làm tròn số đẹp nhất có thể:
- Ví dụ: Target **5000g** chia cho **3 sản phẩm**.
- Kết quả chia: **1700g**, **1700g**, **1600g** (Tổng đúng 5000g, số đẹp tròn trăm).

## Cấu trúc dự án
- `main.py`: Logic chính của chương trình.
- `poscake_api.py`: Module giao tiếp với Poscake API.
- `.env`: File cấu hình bảo mật.

## Tạo tool exe
pyinstaller Pancake-thay-doi-can-nang-don-hang.spec --clean --noconfirm

Lưu ý copy .env vào cùng thư mục file để chạy