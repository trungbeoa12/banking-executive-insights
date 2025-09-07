# 🚀 Quick Start Guide

## 1. Cài đặt nhanh

```bash
# Clone repository
git clone https://github.com/yourusername/banking-leadership-analysis.git
cd banking-leadership-analysis

# Cài đặt dependencies
pip install -r requirements.txt
python -m spacy download xx_ent_wiki_sm
```

## 2. Chuẩn bị dữ liệu

```bash
# Tạo thư mục dữ liệu
mkdir -p data/cv_files data/linkedin_profiles

# Copy CV files vào data/cv_files/
# Copy LinkedIn URLs vào data/linkedin_profiles/
```

## 3. Chạy phân tích

```bash
# Chạy toàn bộ pipeline
python src/run_full_pipeline.py

# Hoặc chạy từng bước:
python src/cv_extractor_advanced.py    # Trích xuất CV
python src/improved_company_analysis.py # Phân tích công ty
```

## 4. Xem kết quả

- **Dữ liệu**: `results/*.csv`, `results/*.xlsx`
- **Biểu đồ**: `results/*.png`
- **Báo cáo**: `results/*.json`

## 5. Sử dụng Docker

```bash
# Build và chạy
docker-compose up banking-analysis

# Hoặc chạy Jupyter
docker-compose up jupyter
```

## 6. Troubleshooting

### Lỗi Chrome WebDriver
```bash
# Ubuntu/Debian
sudo apt-get install chromium-chromedriver
```

### Lỗi memory
```bash
# Giảm batch size
export MAX_FILES_PER_BATCH=50
```

### Lỗi LinkedIn login
- Đảm bảo đăng nhập thành công trong 30 giây
- Kiểm tra kết nối internet
