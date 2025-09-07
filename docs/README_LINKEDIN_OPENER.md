# LinkedIn URL Opener

Script để mở các URL LinkedIn lần lượt với tính năng đăng nhập tự động.

## Tính năng

- ✅ Đăng nhập tự động vào LinkedIn
- ✅ Mở các URL lần lượt từ file `queries2.txt`
- ✅ Lưu thông tin đăng nhập để sử dụng lại
- ✅ Tùy chỉnh thời gian delay giữa các URL
- ✅ Chế độ headless (chạy ẩn)
- ✅ Dừng bất cứ lúc nào

## Cài đặt

1. **Cài đặt các thư viện cần thiết:**
```bash
pip install -r requirements_selenium.txt
```

2. **Đảm bảo có file `queries2.txt`** chứa các URL LinkedIn (đã được tạo từ script trước)

## Sử dụng

### Cách 1: Chạy nhanh với cài đặt mặc định
```bash
python run_linkedin_opener.py
```

### Cách 2: Chạy với tùy chỉnh
```bash
python linkedin_url_opener.py
```

## Cài đặt mặc định

- **Headless mode**: False (hiển thị browser)
- **Delay**: 3 giây giữa các URL
- **Max URLs**: 10 URL (có thể thay đổi thành None để xử lý tất cả)

## Lần đầu sử dụng

1. Chạy script
2. Nhập email và password LinkedIn
3. Chọn có lưu thông tin đăng nhập hay không
4. Script sẽ tự động đăng nhập và mở các URL

## Thông tin lưu trữ

- Thông tin đăng nhập được lưu trong file `linkedin_config.json`
- Có thể xóa file này để nhập lại thông tin đăng nhập

## Lưu ý

- Đảm bảo có kết nối internet ổn định
- Không đóng browser trong khi script đang chạy
- Có thể dừng script bằng Ctrl+C
- LinkedIn có thể yêu cầu xác thực 2FA trong lần đầu đăng nhập

## Troubleshooting

### Lỗi Chrome driver
- Script sẽ tự động tải Chrome driver phù hợp
- Đảm bảo đã cài đặt Google Chrome

### Lỗi đăng nhập
- Kiểm tra email và password
- Xóa file `linkedin_config.json` để nhập lại
- LinkedIn có thể yêu cầu xác thực thêm

### Lỗi mở URL
- Kiểm tra kết nối internet
- Một số URL có thể không tồn tại hoặc bị chặn 