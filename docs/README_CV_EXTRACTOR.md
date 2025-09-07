# CV Information Extractor

Script Python để trích xuất thông tin từ các file PDF CV với khả năng xử lý cả tiếng Việt và tiếng Anh.

## Tính năng

### Trích xuất thông tin
- **Thông tin cá nhân**: Tên đầy đủ, ngày sinh, giới tính
- **Liên hệ**: Email, số điện thoại, LinkedIn URL
- **Nghề nghiệp**: Chức vụ hiện tại, công ty hiện tại, số năm kinh nghiệm
- **Kỹ năng**: Danh sách kỹ năng kỹ thuật và chuyên môn
- **Ngôn ngữ**: Các ngôn ngữ thành thạo
- **Học vấn**: Bằng cấp, trường học, chuyên ngành
- **Tóm tắt sự nghiệp**: Mô tả ngắn gọn về kinh nghiệm
- **Lịch sử công việc**: Danh sách các công việc trước đây
- **Chứng chỉ**: Các chứng chỉ chuyên môn

### Khả năng xử lý
- ✅ PDF từ LinkedIn, Word, hệ thống tuyển dụng
- ✅ Tiếng Việt và tiếng Anh
- ✅ Định dạng CV không chuẩn
- ✅ Xử lý lỗi và tiếp tục chương trình
- ✅ Lưu tiến độ tự động
- ✅ Xuất ra CSV và Excel

## Cài đặt

### 1. Cài đặt Python dependencies

**Phiên bản cơ bản:**
```bash
pip install -r requirements_cv_extractor.txt
```

**Phiên bản nâng cao (với mô hình ngôn ngữ miễn phí):**
```bash
pip install -r requirements_advanced.txt
```

### 2. Cài đặt spaCy model
```bash
python -m spacy download xx_ent_wiki_sm
```

## Sử dụng

### 1. Test với một vài file trước
```bash
python test_cv_extractor.py
```

### 2. Chạy trích xuất toàn bộ (phiên bản cơ bản)
```bash
python cv_extractor.py
```

### 3. Chạy trích xuất toàn bộ (phiên bản nâng cao)
```bash
python cv_extractor_advanced.py
```

## Cấu trúc thư mục

```
chan_dung_lanh_dao/
├── data/
│   ├── linkedin/          # CV từ LinkedIn
│   └── viet_cr/           # CV tiếng Việt
├── cv_extractor.py        # Script cơ bản
├── cv_extractor_advanced.py  # Script nâng cao với AI
├── test_cv_extractor.py   # Script test
├── requirements_cv_extractor.txt
├── requirements_advanced.txt
└── README_CV_EXTRACTOR.md
```

## Output

### File CSV
- `cv_extracted_data.csv` - Kết quả từ phiên bản cơ bản
- `cv_extracted_data_advanced.csv` - Kết quả từ phiên bản nâng cao
- `test_output.csv` - Kết quả test

### File Excel
- `cv_extracted_data.xlsx` - Kết quả từ phiên bản cơ bản
- `cv_extracted_data_advanced.xlsx` - Kết quả từ phiên bản nâng cao

### File thống kê
- `extraction_stats.json` - Thống kê từ phiên bản cơ bản
- `extraction_stats_advanced.json` - Thống kê từ phiên bản nâng cao

### File log
- `cv_extraction.log` - Log từ phiên bản cơ bản
- `cv_extraction_advanced.log` - Log từ phiên bản nâng cao

## Các cột trong output

| Cột | Mô tả |
|-----|-------|
| `file_path` | Đường dẫn file PDF |
| `file_name` | Tên file |
| `full_name` | Tên đầy đủ |
| `birth_date` | Ngày sinh |
| `gender` | Giới tính |
| `email` | Email (phân cách bằng ;) |
| `phone_number` | Số điện thoại (phân cách bằng ;) |
| `linkedin_url` | LinkedIn URL (phân cách bằng ;) |
| `current_position` | Chức vụ hiện tại (phân cách bằng ;) |
| `current_company` | Công ty hiện tại (phân cách bằng ;) |
| `years_of_experience` | Số năm kinh nghiệm |
| `skills` | Kỹ năng (phân cách bằng ;) |
| `languages` | Ngôn ngữ (phân cách bằng ;) |
| `education` | Thông tin học vấn (JSON) |
| `career_summary` | Tóm tắt sự nghiệp |
| `job_history` | Lịch sử công việc (JSON) |
| `certifications` | Chứng chỉ (phân cách bằng ;) |
| `raw_text_length` | Độ dài text trích xuất |
| `extraction_timestamp` | Thời gian trích xuất |
| `used_free_model` | Có sử dụng mô hình AI miễn phí không (chỉ phiên bản nâng cao) |

## Phiên bản nâng cao

Phiên bản nâng cao sử dụng mô hình ngôn ngữ miễn phí (Llama-2, Mistral) để tăng độ chính xác:

### Mô hình được hỗ trợ
- **Llama-2-7B-Chat-GGML** (mặc định)
- **Mistral-7B-Instruct-GGML**
- **Gemma-2B-IT-GGML**

### Cách thay đổi mô hình
Trong file `cv_extractor_advanced.py`, thay đổi dòng:
```python
model_path = "TheBloke/Llama-2-7B-Chat-GGML"
```

Thành:
```python
model_path = "TheBloke/Mistral-7B-Instruct-v0.1-GGML"
```

## Xử lý lỗi

- Script sẽ tiếp tục chạy ngay cả khi có lỗi với một số file
- Lỗi được ghi vào file log
- Tiến độ được lưu tự động mỗi 50-100 file
- File có lỗi sẽ có thông tin trong cột `error`

## Tùy chỉnh

### Thêm pattern regex mới
Trong file `cv_extractor.py`, thêm vào method `_define_patterns()`:

```python
# Thêm pattern cho trường mới
self.new_field_patterns = [
    r'(?:New Field|Trường mới)[:\s]*([^,\n]+)',
]
```

### Thêm method trích xuất mới
```python
def extract_new_field(self, text: str) -> List[str]:
    """Trích xuất trường mới"""
    results = []
    for pattern in self.new_field_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        results.extend(matches)
    return list(set(results))
```

## Hiệu suất

### Thời gian xử lý ước tính
- **Phiên bản cơ bản**: ~2-5 giây/file
- **Phiên bản nâng cao**: ~5-15 giây/file (tùy thuộc vào mô hình AI)

### Yêu cầu hệ thống
- **RAM**: Tối thiểu 8GB (16GB khuyến nghị cho phiên bản nâng cao)
- **CPU**: Multi-core processor
- **GPU**: Không bắt buộc, nhưng sẽ tăng tốc độ cho phiên bản nâng cao

## Troubleshooting

### Lỗi thường gặp

1. **Không tìm thấy spaCy model**
   ```bash
   python -m spacy download xx_ent_wiki_sm
   ```

2. **Lỗi memory khi chạy phiên bản nâng cao**
   - Giảm `gpu_layers=0` trong file `cv_extractor_advanced.py`
   - Sử dụng mô hình nhỏ hơn

3. **Lỗi encoding**
   - Đảm bảo file PDF có encoding UTF-8
   - Kiểm tra file log để xem lỗi chi tiết

### Tối ưu hóa

1. **Tăng tốc độ xử lý**
   - Sử dụng GPU nếu có
   - Giảm số file xử lý đồng thời
   - Sử dụng phiên bản cơ bản nếu không cần độ chính xác cao

2. **Tăng độ chính xác**
   - Sử dụng phiên bản nâng cao
   - Tùy chỉnh patterns regex
   - Thêm từ khóa đặc thù cho ngành

## Liên hệ

Nếu có vấn đề hoặc cần hỗ trợ, vui lòng kiểm tra:
1. File log để xem lỗi chi tiết
2. Thống kê trong file JSON
3. Test với một vài file trước khi chạy toàn bộ 