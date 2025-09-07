#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Full CV Processing Pipeline
Chạy toàn bộ quy trình từ trích xuất đến phân tích
"""

import os
import sys
import time
from pathlib import Path
import subprocess

def run_command(command, description):
    """Chạy command và hiển thị kết quả"""
    print(f"\n{'='*60}")
    print(f"🔄 {description}")
    print(f"{'='*60}")
    print(f"Command: {command}")
    
    start_time = time.time()
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    end_time = time.time()
    
    if result.stdout:
        print("Output:")
        print(result.stdout)
    
    if result.stderr:
        print("Errors/Warnings:")
        print(result.stderr)
    
    print(f"⏱️  Thời gian thực hiện: {end_time - start_time:.1f} giây")
    
    if result.returncode == 0:
        print("✅ Thành công!")
        return True
    else:
        print(f"❌ Lỗi! Return code: {result.returncode}")
        return False

def check_file_exists(file_path):
    """Kiểm tra file có tồn tại không"""
    return Path(file_path).exists()

def main():
    """Main function"""
    print("🚀 CV PROCESSING PIPELINE")
    print("="*60)
    print("Quy trình xử lý toàn bộ CV từ trích xuất đến phân tích")
    print("="*60)
    
    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Cảnh báo: Virtual environment có thể chưa được kích hoạt")
        print("   Chạy: source venv/bin/activate")
        response = input("   Bạn có muốn tiếp tục không? (y/n): ")
        if response.lower() != 'y':
            return
    
    # Step 1: Test with a few files
    print("\n📋 Bước 1: Test với một vài file CV")
    if not run_command("python test_cv_extractor.py", "Test trích xuất với 3 file"):
        print("❌ Test thất bại! Dừng quy trình.")
        return
    
    # Check if test output exists
    if not check_file_exists("test_output.csv"):
        print("❌ Không tìm thấy file test_output.csv")
        return
    
    # Ask user which version to run
    print("\n🤔 Chọn phiên bản để chạy:")
    print("1. Phiên bản cơ bản (nhanh, độ chính xác trung bình)")
    print("2. Phiên bản nâng cao (chậm hơn, độ chính xác cao hơn)")
    print("3. Cả hai phiên bản")
    
    choice = input("Nhập lựa chọn (1/2/3): ").strip()
    
    success = True
    
    if choice in ['1', '3']:
        # Step 2: Run basic extraction
        print("\n📋 Bước 2: Trích xuất cơ bản")
        if not run_command("python cv_extractor.py", "Trích xuất thông tin cơ bản"):
            success = False
    
    if choice in ['2', '3']:
        # Step 3: Run advanced extraction
        print("\n📋 Bước 3: Trích xuất nâng cao")
        if not run_command("python cv_extractor_advanced.py", "Trích xuất thông tin nâng cao"):
            success = False
    
    if not success:
        print("❌ Có lỗi trong quá trình trích xuất! Dừng quy trình.")
        return
    
    # Step 4: Analyze results
    print("\n📋 Bước 4: Phân tích kết quả")
    if not run_command("python analyze_results.py", "Phân tích kết quả trích xuất"):
        print("❌ Phân tích thất bại!")
        return
    
    # Summary
    print("\n" + "="*60)
    print("🎉 QUY TRÌNH HOÀN THÀNH!")
    print("="*60)
    
    # List output files
    output_files = [
        "test_output.csv",
        "cv_extracted_data.csv", 
        "cv_extracted_data_advanced.csv",
        "cv_analysis_results.json",
        "cv_analysis_charts.png"
    ]
    
    print("\n📁 Các file kết quả:")
    for file in output_files:
        if check_file_exists(file):
            size = Path(file).stat().st_size / 1024  # KB
            print(f"  ✅ {file} ({size:.1f} KB)")
        else:
            print(f"  ❌ {file} (không tìm thấy)")
    
    # Show statistics
    print("\n📊 Thống kê:")
    for file in ["extraction_stats.json", "extraction_stats_advanced.json"]:
        if check_file_exists(file):
            print(f"  📈 {file}")
    
    print("\n🎯 Bước tiếp theo:")
    print("1. Xem file CSV để kiểm tra kết quả trích xuất")
    print("2. Xem file JSON để xem thống kê chi tiết")
    print("3. Xem file PNG để xem biểu đồ phân tích")
    print("4. Tùy chỉnh script nếu cần cải thiện độ chính xác")
    
    print("\n💡 Gợi ý:")
    print("- Sử dụng Excel để mở file CSV và lọc dữ liệu")
    print("- Kiểm tra file log để xem các lỗi chi tiết")
    print("- Chạy lại với phiên bản khác nếu kết quả chưa tốt")

if __name__ == "__main__":
    main() 