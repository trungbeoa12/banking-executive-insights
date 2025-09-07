#!/usr/bin/env python3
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
            data_dir: Đường dẫn thư mục chứa CV
            output_file: Tên file output
        """
        self.data_dir = Path(data_dir)
        self.output_file = output_file
        self.extracted_data = []
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('cv_extraction_improved.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Define improved patterns
        self._define_improved_patterns()
        
    def _define_improved_patterns(self):
        """Định nghĩa các regex patterns cải thiện"""
        
        # Email patterns
        self.email_patterns = [
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            r'Email[:\s]*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        ]
        
        # Phone patterns
        self.phone_patterns = [
            r'(?:\+84|84|0)[0-9]{9,10}',
            r'(?:\+1|1)?[0-9]{10}',
            r'Phone[:\s]*([0-9\+\-\s\(\)]+)',
        ]
        
        # LinkedIn patterns
        self.linkedin_patterns = [
            r'https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9\-]+',
            r'linkedin\.com/in/[a-zA-Z0-9\-]+',
        ]
        
        # Improved name patterns
        self.name_patterns = {
            'vietnamese': [
                r'(?:Tên|Họ tên|Name|Full Name)[:\s]*([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+)',
                r'^([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+)$',
            ],
            'english': [
                r'^([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)$',
                r'(?:Mr\.|Ms\.|Mrs\.|Dr\.)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
                r'^([A-Z][A-Z\s]+)$',
                r'([A-Z][a-z]+\s+[A-Z][a-z]+)',
            ]
        }
        
        # Improved position patterns
        self.position_patterns = [
            r'(?:Chức vụ|Vị trí|Position|Title|Job Title|Current Role)[:\s]*([^\n]+)',
            r'(?:CEO|CTO|CFO|COO|VP|Director|Manager|Head of|Chief|Senior|Junior|Lead)[^\n]*',
            r'(?:Engineer|Developer|Programmer|Architect|Analyst|Consultant|Specialist|Coordinator)[^\n]*',
            r'(?:Accountant|Auditor|Financial|Treasury|Investment|Banking|Controller)[^\n]*',
            r'(?:Sales|Marketing|Business Development|Account Manager|Sales Manager)[^\n]*',
        ]
        
        # Improved company patterns
        self.company_patterns = [
            r'(?:Công ty|Company|Organization|Employer)[:\s]*([^\n]+)',
            r'(?:Cổ phần|TNHH|JSC|Corp|Inc|Ltd|LLC)[^\n]*',
            r'(?:at|with|@)\s+([A-Z][a-zA-Z\s&]+(?:Inc|Corp|Ltd|LLC|Company|Group))',
            r'(NETBASE CMSMART|FPT|Viettel|Vingroup|VinGroup)',
        ]
        
        # Skills patterns
        self.skills_patterns = [
            r'(?:Skills|Kỹ năng|Technical Skills)[:\s]*(.*?)(?:\n|$)',
            r'(?:Programming|Languages|Technologies)[:\s]*(.*?)(?:\n|$)',
            r'(?:Python|Java|JavaScript|C\+\+|C#|PHP|Ruby|Go|Rust|Swift|Kotlin|Scala|R|MATLAB|SQL|NoSQL|MongoDB|Redis|PostgreSQL|MySQL|Oracle|AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git|React|Angular|Vue|Node\.js|Django|Flask|Spring|Laravel|TensorFlow|PyTorch|Scikit-learn|Pandas|NumPy|Tableau|Power BI)',
        ]
        
        # Improved experience patterns
        self.experience_patterns = [
            r'(\d+)\s*(?:năm|years?)\s*(?:kinh nghiệm|experience)',
            r'(?:Experience|Kinh nghiệm)[:\s]*(\d+)\s*(?:năm|years?)',
            r'(\d+)\s*years?\s*\d+\s*months?',
            r'(?:worked|làm việc)\s*(?:for|tại)\s*(\d+)\s*(?:years?|năm)',
        ]
        
        # Education patterns
        self.education_patterns = [
            r'(?:Education|Học vấn|Degree)[:\s]*(.*?)(?:\n|$)',
            r'(?:Bachelor|Master|PhD|MBA|BSc|MSc)[^\n]*',
            r'(?:University|College|Institute|School)[^\n]*',
        ]
        
        # Language patterns
        self.language_patterns = [
            r'(?:Languages|Ngôn ngữ)[:\s]*(.*?)(?:\n|$)',
            r'(?:English|Vietnamese|French|German|Chinese|Japanese|Korean|Russian|Italian|Spanish)',
        ]
        
        # Certification patterns
        self.certification_patterns = [
            r'(?:Certifications|Chứng chỉ)[:\s]*(.*?)(?:\n|$)',
            r'(?:Certified|Certificate|License)[^\n]*',
            r'(?:AWS|Azure|GCP|PMP|PMP|CISSP|CCNA|CCNP|CEH|CISA|ITIL|Agile|Scrum|Kanban)',
        ]
        
        # Date patterns
        self.date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
            r'(\d{1,2}\s+(?:tháng|month)\s+\d{4})',
        ]
        
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """
        Trích xuất text từ PDF file
        
        Args:
            pdf_path: Đường dẫn file PDF
            
        Returns:
            Text đã trích xuất
        """
        text = ""
        
        try:
            # Thử với PyMuPDF trước
            doc = fitz.open(pdf_path)
            for page in doc:
                text += page.get_text()
            doc.close()
            
            # Nếu text quá ngắn, thử với pdfplumber
            if len(text.strip()) < 100:
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                            
        except Exception as e:
            self.logger.error(f"Lỗi khi đọc PDF {pdf_path}: {e}")
            return ""
            
        return text
    
    def clean_text(self, text: str) -> str:
        """
        Làm sạch text
        
        Args:
            text: Text gốc
            
        Returns:
            Text đã làm sạch
        """
        if not text:
            return ""
            
        # Normalize unicode
        text = unicodedata.normalize('NFKC', text)
        
        # Remove extra whitespace but keep newlines
        text = re.sub(r'[ \t]+', ' ', text)
        
        return text.strip()
    
    def extract_emails(self, text: str) -> List[str]:
        """Trích xuất email"""
        emails = []
        for pattern in self.email_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                try:
                    validate_email(match)
                    emails.append(match)
                except EmailNotValidError:
                    continue
                    
        return list(set(emails))
    
    def extract_phones(self, text: str) -> List[str]:
        """Trích xuất số điện thoại"""
        phones = []
        
        for pattern in self.phone_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                try:
                    if isinstance(match, tuple):
                        match = match[0]
                    phone = phonenumbers.parse(match, "VN")
                    if phonenumbers.is_valid_number(phone):
                        phones.append(phonenumbers.format_number(phone, phonenumbers.PhoneNumberFormat.INTERNATIONAL))
                except NumberParseException:
                    continue
                    
        return list(set(phones))
    
    def extract_linkedin_urls(self, text: str) -> List[str]:
        """Trích xuất LinkedIn URLs"""
        urls = []
        
        for pattern in self.linkedin_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if not match.startswith('http'):
                    match = 'https://www.' + match
                urls.append(match)
                
        return list(set(urls))
    
    def extract_names(self, text: str) -> List[str]:
        """Trích xuất tên"""
        names = []
        
        # Split text into lines
        lines = text.split('\n')
        
        for line in lines[:20]:  # Xem 20 dòng đầu
            line = line.strip()
            
            # Check Vietnamese patterns
            for pattern in self.name_patterns['vietnamese']:
                matches = re.findall(pattern, line, re.IGNORECASE)
                for match in matches:
                    if len(match.strip()) > 2:
                        names.append(match.strip())
            
            # Check English patterns
            for pattern in self.name_patterns['english']:
                matches = re.findall(pattern, line, re.IGNORECASE)
                for match in matches:
                    if len(match.strip()) > 2:
                        names.append(match.strip())
        
        # Filter and clean names
        filtered_names = []
        for name in names:
            name = name.strip()
            # Remove names that are too long or contain common non-name words
            if (len(name) > 2 and len(name) < 50 and 
                not any(word in name.lower() for word in ['the', 'and', 'or', 'with', 'for', 'from', 'to', 'in', 'at', 'of', 'by'])):
                filtered_names.append(name)
                        
        return list(set(filtered_names))
    
    def extract_positions(self, text: str) -> List[str]:
        """Trích xuất chức vụ"""
        positions = []
        
        for pattern in self.position_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 3:
                    positions.append(match.strip())
                    
        return list(set(positions))
    
    def extract_companies(self, text: str) -> List[str]:
        """Trích xuất công ty"""
        companies = []
        
        for pattern in self.company_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 2:
                    companies.append(match.strip())
                    
        return list(set(companies))
    
    def extract_skills(self, text: str) -> List[str]:
        """Trích xuất kỹ năng"""
        skills = []
        
        for pattern in self.skills_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 2:
                    skills.append(match.strip())
                    
        return list(set(skills))
    
    def extract_education(self, text: str) -> List[Dict]:
        """Trích xuất thông tin học vấn"""
        education = []
        
        for pattern in self.education_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 5:
                    education.append({
                        'degree': match.strip(),
                        'school': '',
                        'year': ''
                    })
                    
        return education
    
    def extract_experience_years(self, text: str) -> Optional[int]:
        """Trích xuất số năm kinh nghiệm"""
        for pattern in self.experience_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    years = int(match)
                    if 0 <= years <= 50:
                        return years
                except ValueError:
                    continue
        return None
    
    def extract_languages(self, text: str) -> List[str]:
        """Trích xuất ngôn ngữ"""
        languages = []
        
        for pattern in self.language_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 2:
                    languages.append(match.strip())
                    
        return list(set(languages))
    
    def extract_certifications(self, text: str) -> List[str]:
        """Trích xuất chứng chỉ"""
        certifications = []
        
        for pattern in self.certification_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 2:
                    certifications.append(match.strip())
                    
        return list(set(certifications))
    
    def extract_career_summary(self, text: str) -> str:
        """Trích xuất tóm tắt sự nghiệp"""
        summary_patterns = [
            r'(?:Tóm tắt|Summary|Career Summary|Profile)[:\s]*([^\n]+)',
            r'(?:Experienced|Skilled|Professional)[^\n]{10,200}',
        ]
        
        for pattern in summary_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 20:
                    return match.strip()[:500]  # Giới hạn 500 ký tự
                    
        return ""
    
    def process_single_cv(self, pdf_path: Path) -> Dict[str, Any]:
        """
        Xử lý một file CV
        
        Args:
            pdf_path: Đường dẫn file PDF
            
        Returns:
            Dictionary chứa thông tin đã trích xuất
        """
        try:
            self.logger.info(f"Đang xử lý: {pdf_path.name}")
            
            # Extract text
            text = self.extract_text_from_pdf(pdf_path)
            if not text:
                return {
                    'file_name': pdf_path.name,
                    'file_path': str(pdf_path),
                    'error': 'Không thể đọc được text từ PDF'
                }
            
            # Clean text
            text = self.clean_text(text)
            
            # Extract information
            result = {
                'file_name': pdf_path.name,
                'file_path': str(pdf_path),
                'full_name': self.extract_names(text),
                'email': self.extract_emails(text),
                'phone_number': self.extract_phones(text),
                'linkedin_url': self.extract_linkedin_urls(text),
                'current_position': self.extract_positions(text),
                'current_company': self.extract_companies(text),
                'years_of_experience': self.extract_experience_years(text),
                'skills': self.extract_skills(text),
                'languages': self.extract_languages(text),
                'education': self.extract_education(text),
                'career_summary': self.extract_career_summary(text),
                'certifications': self.extract_certifications(text),
                'birth_date': None,
                'gender': None,
                'job_history': [],
                'error': None,
                'extraction_time': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Lỗi khi xử lý {pdf_path}: {e}")
            return {
                'file_name': pdf_path.name,
                'file_path': str(pdf_path),
                'error': str(e)
            }
    
    def process_all_cvs(self) -> pd.DataFrame:
        """
        Xử lý tất cả CV files
        
        Returns:
            DataFrame chứa kết quả
        """
        pdf_files = []
        
        # Tìm tất cả file PDF
        for subdir in self.data_dir.iterdir():
            if subdir.is_dir():
                pdf_files.extend(list(subdir.glob("*.pdf")))
        
        self.logger.info(f"Tìm thấy {len(pdf_files)} file PDF")
        
        # Process files
        for i, pdf_path in enumerate(pdf_files):
            try:
                result = self.process_single_cv(pdf_path)
                self.extracted_data.append(result)
                
                # Save progress every 50 files
                if (i + 1) % 50 == 0:
                    self.save_progress()
                    self.logger.info(f"Đã xử lý {i + 1}/{len(pdf_files)} files")
                    
            except Exception as e:
                self.logger.error(f"Lỗi khi xử lý {pdf_path}: {e}")
                self.extracted_data.append({
                    'file_name': pdf_path.name,
                    'file_path': str(pdf_path),
                    'error': str(e)
                })
        
        # Convert to DataFrame
        df = pd.DataFrame(self.extracted_data)
        df = self._clean_dataframe(df)
        
        return df
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Làm sạch DataFrame
        
        Args:
            df: DataFrame gốc
            
        Returns:
            DataFrame đã làm sạch
        """
        # Convert lists to strings
        list_columns = ['full_name', 'email', 'phone_number', 'linkedin_url', 
                       'current_position', 'current_company', 'skills', 
                       'languages', 'certifications']
        
        for col in list_columns:
            if col in df.columns:
                df[col] = df[col].apply(lambda x: '; '.join(x) if isinstance(x, list) else x)
        
        # Convert complex objects to JSON
        complex_columns = ['education', 'job_history']
        for col in complex_columns:
            if col in df.columns:
                df[col] = df[col].apply(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, list) else x)
        
        return df
    
    def save_progress(self):
        """Lưu tiến độ tạm thời"""
        if self.extracted_data:
            temp_df = pd.DataFrame(self.extracted_data)
            temp_df = self._clean_dataframe(temp_df)
            temp_df.to_csv(f"temp_{self.output_file}", index=False, encoding='utf-8-sig')
    
    def save_results(self, df: pd.DataFrame):
        """
        Lưu kết quả
        
        Args:
            df: DataFrame kết quả
        """
        # Save CSV
        df.to_csv(self.output_file, index=False, encoding='utf-8-sig')
        
        # Save Excel
        excel_file = self.output_file.replace('.csv', '.xlsx')
        df.to_excel(excel_file, index=False, engine='openpyxl')
        
        # Save summary stats
        self._save_summary_stats(df)
        
        self.logger.info(f"Kết quả đã lưu vào {self.output_file} và {excel_file}")
    
    def _save_summary_stats(self, df: pd.DataFrame):
        """Lưu thống kê tổng hợp"""
        stats = {
            'total_files': len(df),
            'files_with_errors': len(df[df['error'].notna() & (df['error'] != '')]),
            'success_rate': (len(df) - len(df[df['error'].notna() & (df['error'] != '')])) / len(df) * 100,
            'files_with_names': len(df[df['full_name'].notna() & (df['full_name'] != '')]),
            'files_with_emails': len(df[df['email'].notna() & (df['email'] != '')]),
            'files_with_phones': len(df[df['phone_number'].notna() & (df['phone_number'] != '')]),
            'files_with_positions': len(df[df['current_position'].notna() & (df['current_position'] != '')]),
            'files_with_companies': len(df[df['current_company'].notna() & (df['current_company'] != '')]),
            'files_with_skills': len(df[df['skills'].notna() & (df['skills'] != '')]),
            'extraction_time': datetime.now().isoformat()
        }
        
        with open('extraction_stats_improved.json', 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
    
    def run(self) -> pd.DataFrame:
        """
        Chạy toàn bộ quy trình
        
        Returns:
            DataFrame kết quả
        """
        self.logger.info("🚀 Bắt đầu trích xuất với patterns cải thiện...")
        
        # Process all CVs
        df = self.process_all_cvs()
        
        # Save results
        self.save_results(df)
        
        self.logger.info("✅ Hoàn thành trích xuất với patterns cải thiện!")
        return df

def main():
    """Main function"""
    extractor = ImprovedCVExtractor(
        data_dir="/home/trungdt2/Documents/work_/chan_dung_lanh_dao/data",
        output_file="cv_extracted_data_improved.csv"
    )
    
    df = extractor.run()
    
    print(f"\n🎉 Trích xuất hoàn tất với patterns cải thiện!")
    print(f"📊 Tổng số file đã xử lý: {len(df)}")
    print(f"❌ Số file có lỗi: {len(df[df['error'].notna() & (df['error'] != '')])}")
    print(f"💾 Kết quả đã lưu vào: {extractor.output_file}")

if __name__ == "__main__":
    main()
