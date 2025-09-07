# Mô hình ngôn ngữ miễn phí cho CV Extractor

## Tổng quan

Phiên bản nâng cao của CV Extractor sử dụng các mô hình ngôn ngữ miễn phí để tăng độ chính xác trong việc trích xuất thông tin từ CV. Các mô hình này chạy hoàn toàn offline và không yêu cầu API key.

## Các mô hình được hỗ trợ

### 1. Llama-2-7B-Chat-GGML (Mặc định)
- **Kích thước**: ~4GB
- **Chất lượng**: Rất tốt
- **Tốc độ**: Trung bình
- **Yêu cầu RAM**: 8GB+
- **Link**: `TheBloke/Llama-2-7B-Chat-GGML`

### 2. Mistral-7B-Instruct-GGML
- **Kích thước**: ~4GB
- **Chất lượng**: Tuyệt vời
- **Tốc độ**: Nhanh
- **Yêu cầu RAM**: 8GB+
- **Link**: `TheBloke/Mistral-7B-Instruct-v0.1-GGML`

### 3. Gemma-2B-IT-GGML
- **Kích thước**: ~1.5GB
- **Chất lượng**: Tốt
- **Tốc độ**: Rất nhanh
- **Yêu cầu RAM**: 4GB+
- **Link**: `TheBloke/Gemma-2B-IT-GGML`

### 4. Phi-2-GGML
- **Kích thước**: ~1.5GB
- **Chất lượng**: Tốt
- **Tốc độ**: Rất nhanh
- **Yêu cầu RAM**: 4GB+
- **Link**: `TheBloke/phi-2-GGML`

## Cách thay đổi mô hình

### Trong file `cv_extractor_advanced.py`:

```python
# Thay đổi dòng này
model_path = "TheBloke/Llama-2-7B-Chat-GGML"

# Thành một trong các mô hình sau:
model_path = "TheBloke/Mistral-7B-Instruct-v0.1-GGML"  # Tốt nhất
model_path = "TheBloke/Gemma-2B-IT-GGML"               # Nhanh nhất
model_path = "TheBloke/phi-2-GGML"                     # Cân bằng
```

### Cấu hình GPU (nếu có):

```python
# Cho GPU
gpu_layers=35  # Sử dụng GPU cho 35 layer đầu

# Cho CPU only
gpu_layers=0   # Chỉ sử dụng CPU
```

## So sánh hiệu suất

| Mô hình | Kích thước | Chất lượng | Tốc độ | RAM tối thiểu |
|---------|------------|------------|--------|---------------|
| Llama-2-7B | 4GB | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 8GB |
| Mistral-7B | 4GB | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 8GB |
| Gemma-2B | 1.5GB | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 4GB |
| Phi-2 | 1.5GB | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 4GB |

## Tối ưu hóa hiệu suất

### 1. Cho hệ thống yếu (RAM < 8GB):
```python
model_path = "TheBloke/Gemma-2B-IT-GGML"
gpu_layers = 0
lib = "basic"  # Thay vì "avx2"
```

### 2. Cho hệ thống mạnh (RAM > 16GB):
```python
model_path = "TheBloke/Mistral-7B-Instruct-v0.1-GGML"
gpu_layers = 35  # Nếu có GPU
lib = "avx2"
```

### 3. Cho hệ thống trung bình (RAM 8-16GB):
```python
model_path = "TheBloke/Llama-2-7B-Chat-GGML"
gpu_layers = 0
lib = "avx2"
```

## Cách tải mô hình

### Tự động (khuyến nghị):
Mô hình sẽ được tải tự động khi chạy script lần đầu tiên.

### Thủ công:
```bash
# Tạo thư mục models
mkdir -p models

# Tải mô hình (ví dụ với Mistral)
wget https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.1-GGML/resolve/main/mistral-7b-instruct-v0.1.Q4_K_M.gguf -O models/mistral-7b-instruct-v0.1.Q4_K_M.gguf
```

## Xử lý lỗi thường gặp

### 1. Lỗi "Out of memory":
- Giảm `gpu_layers` xuống 0
- Sử dụng mô hình nhỏ hơn (Gemma-2B)
- Tăng swap space

### 2. Lỗi "Model not found":
- Kiểm tra kết nối internet
- Thử mô hình khác
- Tải thủ công

### 3. Lỗi "CUDA out of memory":
- Giảm `gpu_layers`
- Sử dụng CPU only
- Giảm batch size

## Tùy chỉnh prompts

Bạn có thể tùy chỉnh prompts để tăng độ chính xác:

```python
# Trong method extract_with_free_model()
prompts = {
    'name': f"Extract the full name from this CV text. Return only the name:\n\n{text[:1000]}",
    'position': f"Extract the current job position/title from this CV text. Return only the position:\n\n{text[:1000]}",
    'company': f"Extract the current company name from this CV text. Return only the company name:\n\n{text[:1000]}",
    'email': f"Extract all email addresses from this CV text. Return only the emails separated by commas:\n\n{text[:1000]}",
    'phone': f"Extract all phone numbers from this CV text. Return only the phone numbers separated by commas:\n\n{text[:1000]}",
    'skills': f"Extract technical skills from this CV text. Return only the skills separated by commas:\n\n{text[:1000]}",
}
```

## Kết luận

- **Mistral-7B**: Lựa chọn tốt nhất cho chất lượng
- **Gemma-2B**: Lựa chọn tốt nhất cho tốc độ
- **Llama-2-7B**: Lựa chọn cân bằng
- **Phi-2**: Lựa chọn thay thế cho Gemma-2B

Chọn mô hình phù hợp với tài nguyên hệ thống và yêu cầu về độ chính xác. 