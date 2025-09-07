#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test trích xuất từ một file CV cụ thể
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cv_extractor_simple import SimpleCVExtractor
from pathlib import Path

def test_single_cv():
    """Test trích xuất từ một file CV"""
    extractor = SimpleCVExtractor(
        data_dir="/home/trungdt2/Documents/work_/chan_dung_lanh_dao/data",
        output_file="test_single.csv"
    )
    
    # Test với file cụ thể
    pdf_path = Path("data/linkedin/alisia-do-550b9163.pdf")
    
    print(f"Testing file: {pdf_path}")
    
    # Extract text
    text = extractor.extract_text_from_pdf(pdf_path)
    print(f"Text length: {len(text)}")
    print(f"First 500 chars: {text[:500]}")
    print("-" * 50)
    
    # Clean text
    clean_text = extractor.clean_text(text)
    print(f"Clean text length: {len(clean_text)}")
    print(f"First 500 chars: {clean_text[:500]}")
    print("-" * 50)
    
    # Test extraction methods
    print("Testing extraction methods:")
    print(f"Names: {extractor.extract_names(clean_text)}")
    print(f"Emails: {extractor.extract_emails(clean_text)}")
    print(f"Phones: {extractor.extract_phones(clean_text)}")
    print(f"LinkedIn: {extractor.extract_linkedin_urls(clean_text)}")
    print(f"Positions: {extractor.extract_positions(clean_text)}")
    print(f"Companies: {extractor.extract_companies(clean_text)}")
    print(f"Skills: {extractor.extract_skills(clean_text)}")
    print(f"Languages: {extractor.extract_languages(clean_text)}")
    print(f"Education: {extractor.extract_education(clean_text)}")
    print(f"Experience: {extractor.extract_experience_years(clean_text)}")
    print(f"Certifications: {extractor.extract_certifications(clean_text)}")
    print(f"Summary: {extractor.extract_career_summary(clean_text)}")
    
    # Process full CV
    result = extractor.process_single_cv(pdf_path)
    print("-" * 50)
    print("Full result:")
    for key, value in result.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    test_single_cv() 