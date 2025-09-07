# LinkedIn Profile Crawler

Một tool tự động crawl thông tin từ các profile LinkedIn sử dụng Selenium WebDriver.

## 🚀 Tính năng

- **Crawl Google Search**: Tìm kiếm các profile LinkedIn thông qua Google
- **Manual Login**: Đăng nhập thủ công để tránh bị chặn
- **Experience Extraction**: Trích xuất thông tin kinh nghiệm làm việc
- **Multi-tab Support**: Xử lý cả trường hợp mở tab mới khi click "Show all positions"
- **Error Handling**: Xử lý lỗi tốt và tiếp tục crawl các profile khác

## 📋 Yêu cầu

- Python 3.8+
- Chrome WebDriver
- Các thư viện Python (xem `requirements.txt`)

## 🛠️ Cài đặt

1. Clone repository:
```bash
git clone <repository-url>
cd Chan_dung_cbql
```

2. Cài đặt dependencies:
```bash
pip install -r requirements.txt
```

3. Cài đặt Chrome WebDriver:
```bash
# Ubuntu/Debian
sudo apt-get install chromium-chromedriver

# Hoặc download từ: https://chromedriver.chromium.org/
```

## 📖 Cách sử dụng

### 1. Crawl URLs từ Google Search

```bash
python google_linkedin_crawler.py
```

Script này sẽ:
- Tìm kiếm các profile LinkedIn trên Google
- Lưu URLs vào file `profile_links.csv`

### 2. Crawl thông tin Profile

```bash
python crawl_linkeind.py
```

Script này sẽ:
- Mở trình duyệt và chờ bạn đăng nhập LinkedIn thủ công
- Đọc URLs từ file `linkedin_urls.csv`
- Crawl thông tin từng profile
- Lưu kết quả vào file `linkedin_profile_results.csv`

## 📁 Cấu trúc file

```
Chan_dung_cbql/
├── google_linkedin_crawler.py    # Crawl URLs từ Google
├── crawl_linkeind.py             # Crawl thông tin profile
├── requirements.txt              # Dependencies
├── linkedin_urls.csv             # Danh sách URLs (input)
├── linkedin_profile_results.csv  # Kết quả crawl (output)
└── README.md                     # Hướng dẫn sử dụng
```

## 🔧 Cấu hình

### Thay đổi query tìm kiếm

Trong `google_linkedin_crawler.py`, thay đổi biến `query`:

```python
query = 'site:linkedin.com/in ("Giám đốc" OR "Trưởng phòng") ("Ngân hàng" OR "Finance") (Hà Nội OR HCM)'
```

### Thay đổi số lượng profile crawl

Trong `crawl_linkeind.py`, thay đổi dòng:

```python
urls = df["LinkedIn URL"].dropna().tolist()[:5]  # crawl 5 dòng đầu
```

## ⚠️ Lưu ý

- **Đăng nhập thủ công**: Script sẽ chờ bạn đăng nhập LinkedIn thủ công trong 30 giây
- **Rate limiting**: Có delay ngẫu nhiên giữa các request để tránh bị chặn
- **Compliance**: Tuân thủ Terms of Service của LinkedIn
- **Data usage**: Chỉ sử dụng dữ liệu cho mục đích hợp pháp

## 🐛 Troubleshooting

### Lỗi Chrome WebDriver
```bash
# Kiểm tra version Chrome
google-chrome --version

# Download ChromeDriver tương ứng
# https://chromedriver.chromium.org/
```

### Lỗi đăng nhập
- Đảm bảo đăng nhập thành công trong 30 giây
- Kiểm tra kết nối internet
- Thử lại nếu bị captcha

## 📄 License

MIT License - Xem file LICENSE để biết thêm chi tiết.

## 🤝 Đóng góp

Mọi đóng góp đều được chào đón! Vui lòng:
1. Fork project
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Tạo Pull Request 