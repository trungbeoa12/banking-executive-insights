#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test CV Extractor
Script để test trích xuất thông tin từ một vài file CV trước
"""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cv_extractor import CVExtractor

def test_single_cv(pdf_path: str):
    """
    Test trích xuất một file CV
    
    Args:
        pdf_path: Đường dẫn đến file PDF
    """
    print(f"Testing extraction for: {pdf_path}")
    
    # Initialize extractor
    extractor = CVExtractor(
        data_dir="/home/trungdt2/Documents/work_/chan_dung_lanh_dao/data",
        output_file="test_output.csv"
    )
    
    # Process single file
    result = extractor.process_single_cv(Path(pdf_path))
    
    # Print results
    print("\n" + "="*50)
    print("EXTRACTION RESULTS:")
    print("="*50)
    
    for key, value in result.items():
        if key not in ['file_path', 'file_name', 'raw_text_length', 'extraction_timestamp']:
            print(f"{key}: {value}")
    
    print("="*50)
    return result

def test_multiple_cvs(num_files: int = 5):
    """
    Test trích xuất nhiều file CV
    
    Args:
        num_files: Số file để test
    """
    print(f"Testing extraction for {num_files} files...")
    
    # Initialize extractor
    extractor = CVExtractor(
        data_dir="/home/trungdt2/Documents/work_/chan_dung_lanh_dao/data",
        output_file="test_output.csv"
    )
    
    # Find PDF files
    pdf_files = []
    for subdir in extractor.data_dir.iterdir():
        if subdir.is_dir():
            pdf_files.extend(list(subdir.glob("*.pdf")))
    
    # Take first N files
    test_files = pdf_files[:num_files]
    
    print(f"Found {len(pdf_files)} total files, testing {len(test_files)} files")
    
    # Process files
    results = []
    for i, pdf_path in enumerate(test_files):
        print(f"\nProcessing {i+1}/{len(test_files)}: {pdf_path.name}")
        result = extractor.process_single_cv(pdf_path)
        results.append(result)
        
        # Print summary
        print(f"  - Name: {result.get('full_name', 'N/A')}")
        print(f"  - Email: {result.get('email', 'N/A')}")
        print(f"  - Position: {result.get('current_position', 'N/A')}")
        print(f"  - Company: {result.get('current_company', 'N/A')}")
        print(f"  - Skills count: {len(result.get('skills', []))}")
    
    # Save results
    import pandas as pd
    df = pd.DataFrame(results)
    df = extractor._clean_dataframe(df)
    df.to_csv("test_output.csv", index=False, encoding='utf-8-sig')
    
    print(f"\nTest completed! Results saved to test_output.csv")
    print(f"Files processed: {len(results)}")
    print(f"Files with errors: {len([r for r in results if r.get('error')])}")
    
    return results

def main():
    """Main function"""
    print("CV Extractor Test Script")
    print("="*50)
    
    # Test with multiple files
    test_multiple_cvs(num_files=3)

if __name__ == "__main__":
    main() 