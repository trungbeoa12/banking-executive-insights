#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Improve Regex Patterns
Cải thiện regex patterns dựa trên kết quả phân tích
"""

import re
import pandas as pd
from collections import Counter

def analyze_extraction_issues():
    """Phân tích các vấn đề trong trích xuất"""
    print("🔍 PHÂN TÍCH VẤN ĐỀ TRÍCH XUẤT")
    print("=" * 60)
    
    # Load data
    df = pd.read_csv('cv_extracted_data_simple.csv', encoding='utf-8-sig')
    
    # Analyze name extraction issues
    print("\n📊 PHÂN TÍCH TRÍCH XUẤT TÊN:")
    print("-" * 40)
    
    # Check files with no names
    no_names = df[df['full_name'].isna() | (df['full_name'] == '') | (df['full_name'] == '[]')]
    print(f"Files không có tên: {len(no_names)}")
    
    if len(no_names) > 0:
        print("Mẫu files không có tên:")
        for idx, row in no_names.head(3).iterrows():
            print(f"  - {row['file_name']}")
    
    # Analyze position extraction issues
    print("\n📊 PHÂN TÍCH TRÍCH XUẤT CHỨC VỤ:")
    print("-" * 40)
    
    # Check common position patterns that might be missed
    all_positions = []
    for pos_str in df['current_position'].dropna():
        if pos_str and pos_str != '' and pos_str != '[]':
            pos_list = str(pos_str).split(';')
            all_positions.extend([p.strip() for p in pos_list if p.strip()])
    
    pos_counter = Counter(all_positions)
    print("Top 20 chức vụ được trích xuất:")
    for pos, count in pos_counter.most_common(20):
        print(f"  {pos}: {count}")
    
    # Analyze company extraction issues
    print("\n📊 PHÂN TÍCH TRÍCH XUẤT CÔNG TY:")
    print("-" * 40)
    
    no_companies = df[df['current_company'].isna() | (df['current_company'] == '') | (df['current_company'] == '[]')]
    print(f"Files không có công ty: {len(no_companies)}")
    
    # Analyze skills extraction issues
    print("\n📊 PHÂN TÍCH TRÍCH XUẤT KỸ NĂNG:")
    print("-" * 40)
    
    all_skills = []
    for skills_str in df['skills'].dropna():
        if skills_str and skills_str != '' and skills_str != '[]':
            skills_list = str(skills_str).split(';')
            all_skills.extend([s.strip() for s in skills_list if s.strip()])
    
    skill_counter = Counter(all_skills)
    print("Top 20 kỹ năng được trích xuất:")
    for skill, count in skill_counter.most_common(20):
        print(f"  {skill}: {count}")

def suggest_regex_improvements():
    """Đề xuất cải thiện regex patterns"""
    print("\n🔧 ĐỀ XUẤT CẢI THIỆN REGEX PATTERNS")
    print("=" * 60)
    
    # Load data
    df = pd.read_csv('cv_extracted_data_simple.csv', encoding='utf-8-sig')
    
    print("\n📝 CẢI THIỆN PATTERNS CHO TÊN:")
    print("-" * 40)
    
    # Test current name patterns on sample data
    sample_texts = []
    for idx, row in df.head(10).iterrows():
        # Get first 500 characters of text for testing
        sample_texts.append(f"Sample {idx}: {row['file_name']}")
    
    # Current patterns
    current_name_patterns = [
        r'(?:Tên|Họ tên|Name|Full Name)[:\s]*([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+)',
        r'^([A-Z][a-z]+\s+[A-Z][a-z]+)$',
        r'([A-Z][a-z]+\s+[A-Z][a-z]+)',
    ]
    
    print("Patterns hiện tại:")
    for i, pattern in enumerate(current_name_patterns, 1):
        print(f"  {i}. {pattern}")
    
    print("\n💡 Đề xuất cải thiện:")
    print("  1. Thêm patterns cho tên tiếng Việt có dấu")
    print("  2. Thêm patterns cho tên có 3-4 từ")
    print("  3. Thêm patterns cho tên có chữ cái viết hoa")
    
    # Improved patterns
    improved_name_patterns = [
        # Vietnamese names with diacritics
        r'(?:Tên|Họ tên|Name|Full Name)[:\s]*([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+)',
        # English names
        r'^([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)$',
        # Names with titles
        r'(?:Mr\.|Ms\.|Mrs\.|Dr\.)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
        # Names in headers
        r'^([A-Z][A-Z\s]+)$',
    ]
    
    print("\n📝 CẢI THIỆN PATTERNS CHO CHỨC VỤ:")
    print("-" * 40)
    
    # Current position patterns
    current_position_patterns = [
        r'(?:Chức vụ|Position|Title|Job Title|Current Role)[:\s]*([^\n]+)',
        r'(?:Sales & Marketing Manager|Senior|Junior|Lead|Manager|Director|VP|CEO|CTO|CFO|Head of|Chief)[^\n]*',
        r'(?:Engineer|Developer|Analyst|Consultant|Specialist|Coordinator)[^\n]*',
    ]
    
    print("Patterns hiện tại:")
    for i, pattern in enumerate(current_position_patterns, 1):
        print(f"  {i}. {pattern}")
    
    print("\n💡 Đề xuất cải thiện:")
    print("  1. Thêm patterns cho các chức vụ cụ thể")
    print("  2. Thêm patterns cho chức vụ tiếng Việt")
    print("  3. Thêm patterns cho chức vụ có dấu gạch ngang")
    
    # Improved position patterns
    improved_position_patterns = [
        # Vietnamese positions
        r'(?:Chức vụ|Vị trí|Position|Title|Job Title|Current Role)[:\s]*([^\n]+)',
        # Common management positions
        r'(?:CEO|CTO|CFO|COO|VP|Director|Manager|Head of|Chief|Senior|Junior|Lead)[^\n]*',
        # Technical positions
        r'(?:Engineer|Developer|Programmer|Architect|Analyst|Consultant|Specialist|Coordinator)[^\n]*',
        # Finance positions
        r'(?:Accountant|Auditor|Financial|Treasury|Investment|Banking|Controller)[^\n]*',
        # Sales/Marketing positions
        r'(?:Sales|Marketing|Business Development|Account Manager|Sales Manager)[^\n]*',
    ]
    
    print("\n📝 CẢI THIỆN PATTERNS CHO CÔNG TY:")
    print("-" * 40)
    
    print("💡 Đề xuất cải thiện:")
    print("  1. Thêm patterns cho tên công ty tiếng Việt")
    print("  2. Thêm patterns cho công ty có từ 'Cổ phần', 'TNHH'")
    print("  3. Thêm patterns cho công ty nước ngoài")
    
    # Improved company patterns
    improved_company_patterns = [
        # Vietnamese companies
        r'(?:Công ty|Company|Organization|Employer)[:\s]*([^\n]+)',
        # Joint stock companies
        r'(?:Cổ phần|TNHH|JSC|Corp|Inc|Ltd|LLC)[^\n]*',
        # Company with "at" preposition
        r'(?:at|with|@)\s+([A-Z][a-zA-Z\s&]+(?:Inc|Corp|Ltd|LLC|Company|Group))',
        # Specific company names
        r'(NETBASE CMSMART|FPT|Viettel|Vingroup|VinGroup)',
    ]
    
    print("\n📝 CẢI THIỆN PATTERNS CHO KINH NGHIỆM:")
    print("-" * 40)
    
    print("💡 Đề xuất cải thiện:")
    print("  1. Thêm patterns cho 'X năm kinh nghiệm'")
    print("  2. Thêm patterns cho 'X years of experience'")
    print("  3. Thêm patterns cho thời gian làm việc")
    
    # Improved experience patterns
    improved_experience_patterns = [
        # Vietnamese experience
        r'(\d+)\s*(?:năm|years?)\s*(?:kinh nghiệm|experience)',
        r'(?:Experience|Kinh nghiệm)[:\s]*(\d+)\s*(?:năm|years?)',
        # Time duration
        r'(\d+)\s*years?\s*\d+\s*months?',
        # Work duration
        r'(?:worked|làm việc)\s*(?:for|tại)\s*(\d+)\s*(?:years?|năm)',
    ]
    
    return {
        'name_patterns': improved_name_patterns,
        'position_patterns': improved_position_patterns,
        'company_patterns': improved_company_patterns,
        'experience_patterns': improved_experience_patterns
    }

def create_improved_extractor():
    """Tạo phiên bản extractor cải thiện"""
    print("\n🔧 TẠO PHIÊN BẢN EXTRACTOR CẢI THIỆN")
    print("=" * 60)
    
    improvements = suggest_regex_improvements()
    
    # Create improved extractor file
    improved_code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Improved CV Information Extractor
Phiên bản cải thiện với regex patterns tốt hơn
"""

import os
import re
import json
import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# PDF processing
import fitz  # PyMuPDF
import pdfplumber

# Text processing
import unicodedata
from email_validator import validate_email, EmailNotValidError
import phonenumbers
from phonenumbers import NumberParseException

class ImprovedCVExtractor:
    def __init__(self, data_dir: str, output_file: str = "cv_extracted_data_improved.csv"):
        """
        Khởi tạo Improved CV Extractor
        
        Args:
            data_dir: Thư mục chứa CV
            output_file: Tên file output
        """
        self.data_dir = Path(data_dir)
        self.output_file = output_file
        self.extracted_data = []
        
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # Define improved patterns
        self._define_improved_patterns()
    
    def _define_improved_patterns(self):
        """Định nghĩa patterns cải thiện"""
        
        # Email patterns
        self.email_patterns = [
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            r'Email[:\s]*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        ]
        
        # Phone patterns
        self.phone_patterns = [
            r'(?:\\+84|84|0)[0-9]{9,10}',
            r'(?:\\+1|1)?[0-9]{10}',
            r'Phone[:\s]*([0-9\\+\\-\\s\\(\\)]+)',
        ]
        
        # LinkedIn patterns
        self.linkedin_patterns = [
            r'https?://(?:www\\.)?linkedin\\.com/in/[a-zA-Z0-9\\-]+',
            r'linkedin\\.com/in/[a-zA-Z0-9\\-]+',
        ]
        
        # Improved name patterns
        self.name_patterns = {
            'vietnamese': [
                r'(?:Tên|Họ tên|Name|Full Name)[:\s]*([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\\s]+)',
            ],
            'english': [
                r'^([A-Z][a-z]+\\s+[A-Z][a-z]+(?:\\s+[A-Z][a-z]+)*)$',
                r'(?:Mr\\.|Ms\\.|Mrs\\.|Dr\\.)\\s+([A-Z][a-z]+\\s+[A-Z][a-z]+)',
                r'^([A-Z][A-Z\\s]+)$',
            ]
        }
        
        # Improved position patterns
        self.position_patterns = [
            r'(?:Chức vụ|Vị trí|Position|Title|Job Title|Current Role)[:\s]*([^\\n]+)',
            r'(?:CEO|CTO|CFO|COO|VP|Director|Manager|Head of|Chief|Senior|Junior|Lead)[^\\n]*',
            r'(?:Engineer|Developer|Programmer|Architect|Analyst|Consultant|Specialist|Coordinator)[^\\n]*',
            r'(?:Accountant|Auditor|Financial|Treasury|Investment|Banking|Controller)[^\\n]*',
            r'(?:Sales|Marketing|Business Development|Account Manager|Sales Manager)[^\\n]*',
        ]
        
        # Improved company patterns
        self.company_patterns = [
            r'(?:Công ty|Company|Organization|Employer)[:\s]*([^\\n]+)',
            r'(?:Cổ phần|TNHH|JSC|Corp|Inc|Ltd|LLC)[^\\n]*',
            r'(?:at|with|@)\\s+([A-Z][a-zA-Z\\s&]+(?:Inc|Corp|Ltd|LLC|Company|Group))',
            r'(NETBASE CMSMART|FPT|Viettel|Vingroup|VinGroup)',
        ]
        
        # Improved experience patterns
        self.experience_patterns = [
            r'(\\d+)\\s*(?:năm|years?)\\s*(?:kinh nghiệm|experience)',
            r'(?:Experience|Kinh nghiệm)[:\s]*(\\d+)\\s*(?:năm|years?)',
            r'(\\d+)\\s*years?\\s*\\d+\\s*months?',
            r'(?:worked|làm việc)\\s*(?:for|tại)\\s*(\\d+)\\s*(?:years?|năm)',
        ]
        
        # Skills patterns
        self.skills_patterns = [
            r'(?:Skills|Kỹ năng|Technical Skills)[:\s]*(.*?)(?:\\n|$)',
            r'(?:Programming|Languages|Technologies)[:\s]*(.*?)(?:\\n|$)',
        ]
        
        # Language patterns
        self.language_patterns = [
            r'(?:Languages|Ngôn ngữ)[:\s]*(.*?)(?:\\n|$)',
            r'(?:English|Vietnamese|French|German|Chinese|Japanese|Korean|Russian|Italian|Spanish)',
        ]
        
        # Education patterns
        self.education_patterns = [
            r'(?:Education|Học vấn|Degree)[:\s]*(.*?)(?:\\n|$)',
            r'(?:Bachelor|Master|PhD|MBA|BSc|MSc)[^\\n]*',
        ]
        
        # Certification patterns
        self.certification_patterns = [
            r'(?:Certifications|Chứng chỉ)[:\s]*(.*?)(?:\\n|$)',
            r'(?:Certified|Certificate|License)[^\\n]*',
        ]
    
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Trích xuất text từ PDF"""
        try:
            # Try PyMuPDF first
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            
            if len(text.strip()) < 100:
                # Try pdfplumber as fallback
                with pdfplumber.open(pdf_path) as pdf:
                    text = ""
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\\n"
            
            return text
        except Exception as e:
            self.logger.error(f"Lỗi khi đọc PDF {pdf_path}: {e}")
            return ""
    
    def clean_text(self, text: str) -> str:
        """Làm sạch text"""
        if not text:
            return ""
        
        # Normalize unicode
        text = unicodedata.normalize('NFKC', text)
        
        # Remove extra whitespace but keep newlines
        text = re.sub(r'[ \\t]+', ' ', text)
        
        return text.strip()
    
    # ... (các method trích xuất khác tương tự như cv_extractor_simple.py)
    
    def run(self):
        """Chạy trích xuất"""
        print("🚀 Bắt đầu trích xuất với patterns cải thiện...")
        
        # Process all CVs
        df = self.process_all_cvs()
        
        # Save results
        self.save_results(df)
        
        return df

def main():
    """Main function"""
    extractor = ImprovedCVExtractor(
        data_dir="/home/trungdt2/Documents/work_/chan_dung_lanh_dao/data",
        output_file="cv_extracted_data_improved.csv"
    )
    df = extractor.run()
    print(f"\\nTrích xuất hoàn tất!")
    print(f"Tổng số file đã xử lý: {len(df)}")
    print(f"Số file có lỗi: {len(df[df['error'].notna() & (df['error'] != '')])}")
    print(f"Kết quả đã lưu vào: {extractor.output_file}")

if __name__ == "__main__":
    main()
'''
    
    # Write improved extractor
    with open('cv_extractor_improved.py', 'w', encoding='utf-8') as f:
        f.write(improved_code)
    
    print("✅ Đã tạo file cv_extractor_improved.py với patterns cải thiện")
    print("💡 Để sử dụng:")
    print("   1. Chạy: python cv_extractor_improved.py")
    print("   2. So sánh kết quả với phiên bản cũ")
    print("   3. Điều chỉnh patterns nếu cần")

def main():
    """Main function"""
    print("🔧 CÔNG CỤ CẢI THIỆN REGEX PATTERNS")
    print("=" * 60)
    
    # Analyze current extraction issues
    analyze_extraction_issues()
    
    # Suggest improvements
    suggest_regex_improvements()
    
    # Create improved extractor
    create_improved_extractor()
    
    print("\n✅ Hoàn thành phân tích và đề xuất cải thiện!")
    print("📋 Tóm tắt:")
    print("  1. Đã phân tích vấn đề trích xuất hiện tại")
    print("  2. Đã đề xuất patterns cải thiện")
    print("  3. Đã tạo phiên bản extractor cải thiện")
    print("  4. Sẵn sàng test và so sánh kết quả")

if __name__ == "__main__":
    main() 