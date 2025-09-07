#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Advanced CV Information Extractor with Free Language Models
Trích xuất thông tin từ CV PDF files với mô hình ngôn ngữ miễn phí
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

# NLP and ML
import spacy
from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
import torch
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Text processing
import unicodedata
from email_validator import validate_email, EmailNotValidError
import phonenumbers
from phonenumbers import NumberParseException

# Vietnamese text processing
import underthesea
from underthesea import word_tokenize, pos_tag, sent_tokenize

# Free language models
try:
    from ctransformers import AutoModelForCausalLM, AutoTokenizer as CTAutoTokenizer
    CT_AVAILABLE = True
except ImportError:
    CT_AVAILABLE = False
    print("ctransformers not available. Install with: pip install ctransformers")

class AdvancedCVExtractor:
    def __init__(self, data_dir: str, output_file: str = "cv_extracted_data_advanced.csv"):
        """
        Khởi tạo Advanced CV Extractor
        
        Args:
            data_dir: Thư mục chứa các file PDF
            output_file: Tên file output CSV
        """
        self.data_dir = Path(data_dir)
        self.output_file = output_file
        self.extracted_data = []
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('cv_extraction_advanced.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Initialize NLP models
        self._initialize_nlp_models()
        
        # Define patterns
        self._define_patterns()
        
        # Initialize free language model
        self._initialize_free_language_model()
        
    def _initialize_nlp_models(self):
        """Khởi tạo các mô hình NLP"""
        try:
            # Load Vietnamese language model
            self.nlp_vi = spacy.load("xx_ent_wiki_sm")  # Multi-language model
        except OSError:
            self.logger.warning("Vietnamese spaCy model not found. Installing...")
            os.system("python -m spacy download xx_ent_wiki_sm")
            self.nlp_vi = spacy.load("xx_ent_wiki_sm")
        
        # Initialize sentence transformer for semantic search
        try:
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            self.logger.warning(f"Could not load sentence transformer: {e}")
            self.sentence_model = None
            
        # Initialize NER pipeline for better entity extraction
        try:
            self.ner_pipeline = pipeline("ner", model="dbmdz/bert-large-cased-finetuned-conll03-english")
        except Exception as e:
            self.logger.warning(f"Could not load NER pipeline: {e}")
            self.ner_pipeline = None
    
    def _initialize_free_language_model(self):
        """Khởi tạo mô hình ngôn ngữ miễn phí"""
        self.free_model = None
        
        if CT_AVAILABLE:
            try:
                # Try to load a free model (you can change this to other models)
                # Options: TheBloke/Llama-2-7B-Chat-GGML, TheBloke/Mistral-7B-Instruct-v0.1-GGML
                model_path = "TheBloke/Llama-2-7B-Chat-GGML"
                self.logger.info(f"Loading free language model: {model_path}")
                
                # This will download the model if not available locally
                self.free_model = AutoModelForCausalLM.from_pretrained(
                    model_path,
                    model_type="llama",
                    gpu_layers=0,  # Set to higher number if you have GPU
                    lib="avx2"  # or "basic" depending on your CPU
                )
                self.free_tokenizer = CTAutoTokenizer.from_pretrained(model_path)
                
                self.logger.info("Free language model loaded successfully")
                
            except Exception as e:
                self.logger.warning(f"Could not load free language model: {e}")
                self.logger.info("Continuing without free language model...")
    
    def _define_patterns(self):
        """Định nghĩa các pattern regex để trích xuất thông tin"""
        
        # Email patterns
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        
        # Phone patterns (Vietnamese and international)
        self.phone_patterns = [
            r'(\+84|84|0)[0-9]{9,10}',  # Vietnamese
            r'\+[1-9]\d{1,14}',  # International
            r'\([0-9]{3}\)\s*[0-9]{3}-[0-9]{4}',  # US format
            r'[0-9]{3}-[0-9]{3}-[0-9]{4}',  # US format
        ]
        
        # LinkedIn patterns
        self.linkedin_patterns = [
            r'linkedin\.com/in/[a-zA-Z0-9\-_]+',
            r'linkedin\.com/profile/[a-zA-Z0-9\-_]+',
            r'@[a-zA-Z0-9\-_]+',  # LinkedIn handle
        ]
        
        # Date patterns
        self.date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',  # DD/MM/YYYY
            r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b',  # YYYY/MM/DD
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b',
            r'\b(?:Tháng|T|Ngày)\s*\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
        ]
        
        # Name patterns
        self.name_patterns = {
            'vietnamese': [
                r'(?:Tên|Họ tên|Name|Full Name)[:\s]*([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+)',
                r'^([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+)$',
            ],
            'english': [
                r'(?:Name|Full Name|Fullname)[:\s]*([A-Z][a-z\s]+)',
                r'^([A-Z][a-z\s]+)$',
            ]
        }
        
        # Position patterns
        self.position_patterns = [
            r'(?:Chức vụ|Position|Title|Job Title|Role)[:\s]*([^,\n]+)',
            r'(?:Manager|Director|CEO|CTO|CFO|VP|Senior|Junior|Lead|Head|Chief|Staff|Officer|Specialist|Analyst|Engineer|Developer|Designer|Consultant|Advisor|Coordinator|Assistant|Intern)',
        ]
        
        # Company patterns
        self.company_patterns = [
            r'(?:Công ty|Company|Organization|Employer|Work at|Currently at)[:\s]*([^,\n]+)',
            r'(?:Ltd|LLC|Inc|Corp|Company|Group|Solutions|Systems|Technologies|Software|Digital|Media|Consulting|Services)',
        ]
        
        # Skills patterns
        self.skills_patterns = [
            r'(?:Kỹ năng|Skills|Technical Skills|Programming Languages|Technologies|Tools|Frameworks|Platforms)[:\s]*([^.\n]+)',
            r'(?:Python|Java|JavaScript|C\+\+|C#|PHP|Ruby|Go|Rust|Swift|Kotlin|TypeScript|React|Angular|Vue|Node\.js|Django|Flask|Spring|Laravel|Docker|Kubernetes|AWS|Azure|GCP|MySQL|PostgreSQL|MongoDB|Redis|Git|Jenkins|Jira|Agile|Scrum)',
        ]
        
        # Education patterns
        self.education_patterns = [
            r'(?:Học vấn|Education|Degree|University|College|School)[:\s]*([^.\n]+)',
            r'(?:Bachelor|Master|PhD|MBA|BSc|MSc|BA|MA|Engineer|Engineering|Computer Science|Information Technology|Business|Economics|Finance|Marketing)',
        ]
        
        # Experience patterns
        self.experience_patterns = [
            r'(?:Kinh nghiệm|Experience|Work History|Employment History)[:\s]*([^.\n]+)',
            r'(\d+)\s*(?:năm|years?)\s*(?:kinh nghiệm|experience)',
            r'(?:Senior|Junior|Lead|Manager|Director|VP|CEO|CTO|CFO)\s+(\d+)\s*(?:năm|years?)',
        ]
    
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """
        Trích xuất text từ PDF file
        
        Args:
            pdf_path: Đường dẫn đến file PDF
            
        Returns:
            Text content từ PDF
        """
        text = ""
        
        try:
            # Try PyMuPDF first
            doc = fitz.open(pdf_path)
            for page in doc:
                text += page.get_text()
            doc.close()
            
            # If text is too short, try pdfplumber
            if len(text.strip()) < 100:
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                            
        except Exception as e:
            self.logger.error(f"Error extracting text from {pdf_path}: {e}")
            return ""
        
        return text
    
    def clean_text(self, text: str) -> str:
        """
        Làm sạch text
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep Vietnamese characters
        text = re.sub(r'[^\w\sÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ@.-]', ' ', text)
        
        # Normalize unicode
        text = unicodedata.normalize('NFC', text)
        
        return text.strip()
    
    def extract_with_free_model(self, text: str, field: str) -> str:
        """
        Sử dụng mô hình ngôn ngữ miễn phí để trích xuất thông tin
        
        Args:
            text: Text content
            field: Field to extract (name, position, company, etc.)
            
        Returns:
            Extracted information
        """
        if not self.free_model:
            return ""
        
        try:
            # Create prompt based on field
            prompts = {
                'name': f"Extract the full name from this CV text. Return only the name:\n\n{text[:1000]}",
                'position': f"Extract the current job position/title from this CV text. Return only the position:\n\n{text[:1000]}",
                'company': f"Extract the current company name from this CV text. Return only the company name:\n\n{text[:1000]}",
                'email': f"Extract all email addresses from this CV text. Return only the emails separated by commas:\n\n{text[:1000]}",
                'phone': f"Extract all phone numbers from this CV text. Return only the phone numbers separated by commas:\n\n{text[:1000]}",
                'skills': f"Extract technical skills from this CV text. Return only the skills separated by commas:\n\n{text[:1000]}",
            }
            
            if field not in prompts:
                return ""
            
            prompt = prompts[field]
            
            # Generate response
            inputs = self.free_tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
            
            with torch.no_grad():
                outputs = self.free_model.generate(
                    inputs.input_ids,
                    max_length=100,
                    temperature=0.1,
                    do_sample=True,
                    pad_token_id=self.free_tokenizer.eos_token_id
                )
            
            response = self.free_tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract the generated part (remove the prompt)
            if prompt in response:
                result = response.replace(prompt, "").strip()
            else:
                result = response.strip()
            
            return result
            
        except Exception as e:
            self.logger.debug(f"Error in free model extraction for {field}: {e}")
            return ""
    
    def extract_emails(self, text: str) -> List[str]:
        """Trích xuất email addresses"""
        emails = re.findall(self.email_pattern, text)
        valid_emails = []
        
        for email in emails:
            try:
                validate_email(email)
                valid_emails.append(email.lower())
            except EmailNotValidError:
                continue
        
        # Try free model if regex didn't find enough emails
        if len(valid_emails) == 0:
            free_model_emails = self.extract_with_free_model(text, 'email')
            if free_model_emails:
                # Parse the comma-separated emails
                additional_emails = [e.strip() for e in free_model_emails.split(',') if '@' in e]
                for email in additional_emails:
                    try:
                        validate_email(email)
                        valid_emails.append(email.lower())
                    except EmailNotValidError:
                        continue
        
        return list(set(valid_emails))
    
    def extract_phones(self, text: str) -> List[str]:
        """Trích xuất phone numbers"""
        phones = []
        
        for pattern in self.phone_patterns:
            matches = re.findall(pattern, text)
            phones.extend(matches)
        
        # Clean and validate phone numbers
        cleaned_phones = []
        for phone in phones:
            try:
                # Parse with phonenumbers library
                parsed = phonenumbers.parse(phone, "VN")
                if phonenumbers.is_valid_number(parsed):
                    cleaned_phones.append(phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL))
            except NumberParseException:
                # If parsing fails, just clean the number
                cleaned_phone = re.sub(r'[^\d+]', '', phone)
                if len(cleaned_phone) >= 10:
                    cleaned_phones.append(cleaned_phone)
        
        # Try free model if regex didn't find enough phones
        if len(cleaned_phones) == 0:
            free_model_phones = self.extract_with_free_model(text, 'phone')
            if free_model_phones:
                # Parse the comma-separated phones
                additional_phones = [p.strip() for p in free_model_phones.split(',') if any(c.isdigit() for c in p)]
                cleaned_phones.extend(additional_phones)
        
        return list(set(cleaned_phones))
    
    def extract_linkedin_urls(self, text: str) -> List[str]:
        """Trích xuất LinkedIn URLs"""
        urls = []
        
        for pattern in self.linkedin_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            urls.extend(matches)
        
        # Clean URLs
        cleaned_urls = []
        for url in urls:
            if not url.startswith('http'):
                url = 'https://www.linkedin.com/' + url.lstrip('/')
            cleaned_urls.append(url)
        
        return list(set(cleaned_urls))
    
    def extract_names(self, text: str) -> List[str]:
        """Trích xuất tên đầy đủ"""
        names = []
        
        # Try Vietnamese patterns first
        for pattern in self.name_patterns['vietnamese']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            names.extend(matches)
        
        # Try English patterns
        for pattern in self.name_patterns['english']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            names.extend(matches)
        
        # Use NER pipeline if available
        if self.ner_pipeline:
            try:
                ner_results = self.ner_pipeline(text[:1000])  # Limit text length
                for entity in ner_results:
                    if entity['entity'] == 'B-PER' or entity['entity'] == 'I-PER':
                        names.append(entity['word'])
            except Exception as e:
                self.logger.debug(f"Error in NER extraction: {e}")
        
        # Try free model if regex didn't find names
        if len(names) == 0:
            free_model_name = self.extract_with_free_model(text, 'name')
            if free_model_name:
                names.append(free_model_name)
        
        # Clean names
        cleaned_names = []
        for name in names:
            name = name.strip()
            if len(name) > 2 and len(name.split()) >= 2:
                cleaned_names.append(name)
        
        return list(set(cleaned_names))
    
    def extract_positions(self, text: str) -> List[str]:
        """Trích xuất chức vụ hiện tại"""
        positions = []
        
        for pattern in self.position_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            positions.extend(matches)
        
        # Use NLP to find position mentions
        try:
            doc = self.nlp_vi(text)
            for ent in doc.ents:
                if ent.label_ in ['WORK_OF_ART', 'ORG']:
                    # Check if it looks like a position
                    if any(keyword in ent.text.lower() for keyword in ['manager', 'director', 'engineer', 'developer', 'analyst', 'specialist']):
                        positions.append(ent.text)
        except Exception as e:
            self.logger.debug(f"Error in NLP position extraction: {e}")
        
        # Try free model if regex didn't find positions
        if len(positions) == 0:
            free_model_position = self.extract_with_free_model(text, 'position')
            if free_model_position:
                positions.append(free_model_position)
        
        return list(set(positions))
    
    def extract_companies(self, text: str) -> List[str]:
        """Trích xuất tên công ty"""
        companies = []
        
        for pattern in self.company_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            companies.extend(matches)
        
        # Use NLP to find company names
        try:
            doc = self.nlp_vi(text)
            for ent in doc.ents:
                if ent.label_ == 'ORG':
                    companies.append(ent.text)
        except Exception as e:
            self.logger.debug(f"Error in NLP company extraction: {e}")
        
        # Try free model if regex didn't find companies
        if len(companies) == 0:
            free_model_company = self.extract_with_free_model(text, 'company')
            if free_model_company:
                companies.append(free_model_company)
        
        return list(set(companies))
    
    def extract_skills(self, text: str) -> List[str]:
        """Trích xuất kỹ năng"""
        skills = []
        
        for pattern in self.skills_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            skills.extend(matches)
        
        # Extract skills from comma-separated lists
        skill_sections = re.findall(r'(?:Skills|Kỹ năng|Technical|Programming)[:\s]*([^.\n]+)', text, re.IGNORECASE)
        for section in skill_sections:
            # Split by common separators
            section_skills = re.split(r'[,;•\n]', section)
            skills.extend([skill.strip() for skill in section_skills if skill.strip()])
        
        # Try free model if regex didn't find enough skills
        if len(skills) < 3:
            free_model_skills = self.extract_with_free_model(text, 'skills')
            if free_model_skills:
                # Parse the comma-separated skills
                additional_skills = [skill.strip() for skill in free_model_skills.split(',') if skill.strip()]
                skills.extend(additional_skills)
        
        # Clean and filter skills
        cleaned_skills = []
        for skill in skills:
            skill = skill.strip()
            if len(skill) > 2 and len(skill) < 50:
                cleaned_skills.append(skill)
        
        return list(set(cleaned_skills))
    
    def extract_education(self, text: str) -> List[Dict]:
        """Trích xuất thông tin học vấn"""
        education = []
        
        # Find education sections
        education_sections = re.findall(r'(?:Education|Học vấn|Degree|University|College)[:\s]*([^.\n]+)', text, re.IGNORECASE)
        
        for section in education_sections:
            edu_info = {}
            
            # Extract degree
            degree_match = re.search(r'(Bachelor|Master|PhD|MBA|BSc|MSc|BA|MA|Engineer|Engineering)', section, re.IGNORECASE)
            if degree_match:
                edu_info['degree'] = degree_match.group(1)
            
            # Extract university
            university_match = re.search(r'([A-Z][a-z\s]+(?:University|College|School|Institute))', section, re.IGNORECASE)
            if university_match:
                edu_info['university'] = university_match.group(1)
            
            # Extract field of study
            field_match = re.search(r'(Computer Science|Information Technology|Business|Economics|Finance|Marketing|Engineering|Mathematics|Physics|Chemistry|Biology|Medicine|Law|Arts|Literature)', section, re.IGNORECASE)
            if field_match:
                edu_info['field'] = field_match.group(1)
            
            if edu_info:
                education.append(edu_info)
        
        return education
    
    def extract_experience_years(self, text: str) -> Optional[int]:
        """Trích xuất số năm kinh nghiệm"""
        experience_patterns = [
            r'(\d+)\s*(?:năm|years?)\s*(?:kinh nghiệm|experience)',
            r'(?:Senior|Junior|Lead|Manager|Director|VP|CEO|CTO|CFO)\s+(\d+)\s*(?:năm|years?)',
            r'(\d+)\s*(?:năm|years?)\s*(?:trong|in)\s*(?:lĩnh vực|field)',
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    years = int(match.group(1))
                    if 0 <= years <= 50:  # Reasonable range
                        return years
                except ValueError:
                    continue
        
        return None
    
    def extract_job_history(self, text: str) -> List[Dict]:
        """Trích xuất lịch sử công việc"""
        job_history = []
        
        # Find job history sections
        job_sections = re.findall(r'(?:Work Experience|Employment History|Lịch sử công việc|Kinh nghiệm làm việc)[:\s]*([^.\n]+)', text, re.IGNORECASE)
        
        for section in job_sections:
            job_info = {}
            
            # Extract company name
            company_match = re.search(r'([A-Z][a-z\s]+(?:Ltd|LLC|Inc|Corp|Company|Group|Solutions|Systems|Technologies))', section, re.IGNORECASE)
            if company_match:
                job_info['company'] = company_match.group(1)
            
            # Extract position
            position_match = re.search(r'(Manager|Director|CEO|CTO|CFO|VP|Senior|Junior|Lead|Head|Chief|Staff|Officer|Specialist|Analyst|Engineer|Developer|Designer|Consultant|Advisor|Coordinator|Assistant|Intern)', section, re.IGNORECASE)
            if position_match:
                job_info['position'] = position_match.group(1)
            
            # Extract duration
            duration_match = re.search(r'(\d{4})\s*[-–]\s*(\d{4}|Present|Hiện tại)', section, re.IGNORECASE)
            if duration_match:
                job_info['start_year'] = duration_match.group(1)
                job_info['end_year'] = duration_match.group(2)
            
            if job_info:
                job_history.append(job_info)
        
        return job_history
    
    def extract_languages(self, text: str) -> List[str]:
        """Trích xuất ngôn ngữ"""
        languages = []
        
        language_patterns = [
            r'(?:Languages|Ngôn ngữ|Language Skills)[:\s]*([^.\n]+)',
            r'(Vietnamese|English|Chinese|Japanese|Korean|French|German|Spanish|Italian|Portuguese|Russian|Arabic|Hindi|Thai)',
        ]
        
        for pattern in language_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            languages.extend(matches)
        
        # Clean languages
        cleaned_languages = []
        for lang in languages:
            lang = lang.strip()
            if len(lang) > 2 and len(lang) < 20:
                cleaned_languages.append(lang)
        
        return list(set(cleaned_languages))
    
    def extract_certifications(self, text: str) -> List[str]:
        """Trích xuất chứng chỉ"""
        certifications = []
        
        cert_patterns = [
            r'(?:Certifications|Chứng chỉ|Certificates)[:\s]*([^.\n]+)',
            r'(AWS|Azure|GCP|PMP|PMP|CISSP|CCNA|CCNP|CEH|CISA|CISM|ITIL|Agile|Scrum|Six Sigma|Lean|ISO|Microsoft|Oracle|SAP|Salesforce|Adobe|Google|Facebook|Apple)',
        ]
        
        for pattern in cert_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            certifications.extend(matches)
        
        return list(set(certifications))
    
    def extract_career_summary(self, text: str) -> str:
        """Trích xuất tóm tắt sự nghiệp"""
        summary_patterns = [
            r'(?:Summary|Tóm tắt|Career Summary|Professional Summary)[:\s]*([^.\n]+)',
            r'(?:About|Giới thiệu|Profile)[:\s]*([^.\n]+)',
        ]
        
        for pattern in summary_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                summary = match.group(1).strip()
                if len(summary) > 20 and len(summary) < 500:
                    return summary
        
        return ""
    
    def extract_gender(self, text: str) -> Optional[str]:
        """Trích xuất giới tính (nếu có)"""
        gender_patterns = [
            r'(?:Gender|Giới tính)[:\s]*(Male|Female|Nam|Nữ)',
            r'(Male|Female|Nam|Nữ)',
        ]
        
        for pattern in gender_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                gender = match.group(1).lower()
                if gender in ['male', 'nam']:
                    return 'Male'
                elif gender in ['female', 'nữ']:
                    return 'Female'
        
        return None
    
    def extract_birth_date(self, text: str) -> Optional[str]:
        """Trích xuất ngày sinh (nếu có)"""
        birth_patterns = [
            r'(?:Birth|Ngày sinh|Date of Birth|DOB)[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(?:Birth|Ngày sinh|Date of Birth|DOB)[:\s]*(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
        ]
        
        for pattern in birth_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def process_single_cv(self, pdf_path: Path) -> Dict[str, Any]:
        """
        Xử lý một file CV
        
        Args:
            pdf_path: Đường dẫn đến file PDF
            
        Returns:
            Dictionary chứa thông tin trích xuất
        """
        try:
            # Extract text
            raw_text = self.extract_text_from_pdf(pdf_path)
            if not raw_text:
                return {'file_path': str(pdf_path), 'error': 'No text extracted'}
            
            # Clean text
            text = self.clean_text(raw_text)
            
            # Extract information
            result = {
                'file_path': str(pdf_path),
                'file_name': pdf_path.name,
                'full_name': self.extract_names(text),
                'birth_date': self.extract_birth_date(text),
                'gender': self.extract_gender(text),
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
                'job_history': self.extract_job_history(text),
                'certifications': self.extract_certifications(text),
                'raw_text_length': len(text),
                'extraction_timestamp': datetime.now().isoformat(),
                'used_free_model': self.free_model is not None,
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing {pdf_path}: {e}")
            return {
                'file_path': str(pdf_path),
                'error': str(e)
            }
    
    def process_all_cvs(self) -> pd.DataFrame:
        """
        Xử lý tất cả CV files trong thư mục
        
        Returns:
            DataFrame chứa thông tin trích xuất
        """
        pdf_files = []
        
        # Find all PDF files in subdirectories
        for subdir in self.data_dir.iterdir():
            if subdir.is_dir():
                pdf_files.extend(list(subdir.glob("*.pdf")))
        
        self.logger.info(f"Found {len(pdf_files)} PDF files to process")
        
        # Process each file
        for i, pdf_path in enumerate(pdf_files):
            self.logger.info(f"Processing {i+1}/{len(pdf_files)}: {pdf_path.name}")
            
            result = self.process_single_cv(pdf_path)
            self.extracted_data.append(result)
            
            # Save progress every 50 files (more frequent due to free model)
            if (i + 1) % 50 == 0:
                self.save_progress()
        
        # Convert to DataFrame
        df = pd.DataFrame(self.extracted_data)
        
        # Clean up the DataFrame
        df = self._clean_dataframe(df)
        
        return df
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Làm sạch DataFrame
        
        Args:
            df: Raw DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        # Convert lists to strings for CSV compatibility
        list_columns = ['full_name', 'email', 'phone_number', 'linkedin_url', 'current_position', 
                       'current_company', 'skills', 'languages', 'certifications']
        
        for col in list_columns:
            if col in df.columns:
                df[col] = df[col].apply(lambda x: '; '.join(x) if isinstance(x, list) else x)
        
        # Convert complex objects to JSON strings
        complex_columns = ['education', 'job_history']
        for col in complex_columns:
            if col in df.columns:
                df[col] = df[col].apply(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, list) else x)
        
        # Fill NaN values
        df = df.fillna('')
        
        return df
    
    def save_progress(self):
        """Lưu tiến độ hiện tại"""
        if self.extracted_data:
            temp_df = pd.DataFrame(self.extracted_data)
            temp_df = self._clean_dataframe(temp_df)
            temp_df.to_csv(f"{self.output_file}.temp", index=False, encoding='utf-8-sig')
            self.logger.info(f"Progress saved to {self.output_file}.temp")
    
    def save_results(self, df: pd.DataFrame):
        """
        Lưu kết quả cuối cùng
        
        Args:
            df: DataFrame chứa kết quả
        """
        # Save to CSV
        df.to_csv(self.output_file, index=False, encoding='utf-8-sig')
        self.logger.info(f"Results saved to {self.output_file}")
        
        # Save to Excel (if possible)
        try:
            excel_file = self.output_file.replace('.csv', '.xlsx')
            df.to_excel(excel_file, index=False, engine='openpyxl')
            self.logger.info(f"Results also saved to {excel_file}")
        except Exception as e:
            self.logger.warning(f"Could not save to Excel: {e}")
        
        # Save summary statistics
        self._save_summary_stats(df)
    
    def _save_summary_stats(self, df: pd.DataFrame):
        """Lưu thống kê tổng quan"""
        stats = {
            'total_files_processed': len(df),
            'files_with_errors': len(df[df['error'].notna() & (df['error'] != '')]),
            'files_with_names': len(df[df['full_name'].notna() & (df['full_name'] != '')]),
            'files_with_emails': len(df[df['email'].notna() & (df['email'] != '')]),
            'files_with_phones': len(df[df['phone_number'].notna() & (df['phone_number'] != '')]),
            'files_with_linkedin': len(df[df['linkedin_url'].notna() & (df['linkedin_url'] != '')]),
            'files_with_positions': len(df[df['current_position'].notna() & (df['current_position'] != '')]),
            'files_with_companies': len(df[df['current_company'].notna() & (df['current_company'] != '')]),
            'files_with_skills': len(df[df['skills'].notna() & (df['skills'] != '')]),
            'files_using_free_model': len(df[df['used_free_model'] == True]) if 'used_free_model' in df.columns else 0,
        }
        
        with open('extraction_stats_advanced.json', 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
        
        self.logger.info("Summary statistics saved to extraction_stats_advanced.json")
    
    def run(self):
        """Chạy toàn bộ quá trình trích xuất"""
        self.logger.info("Starting Advanced CV extraction process...")
        
        # Process all CVs
        df = self.process_all_cvs()
        
        # Save results
        self.save_results(df)
        
        self.logger.info("Advanced CV extraction completed!")
        return df


def main():
    """Main function"""
    # Initialize extractor
    extractor = AdvancedCVExtractor(
        data_dir="/home/trungdt2/Documents/work_/chan_dung_lanh_dao/data",
        output_file="cv_extracted_data_advanced.csv"
    )
    
    # Run extraction
    df = extractor.run()
    
    # Print summary
    print(f"\nAdvanced Extraction completed!")
    print(f"Total files processed: {len(df)}")
    print(f"Files with errors: {len(df[df['error'].notna() & (df['error'] != '')])}")
    print(f"Files using free model: {len(df[df['used_free_model'] == True]) if 'used_free_model' in df.columns else 0}")
    print(f"Results saved to: {extractor.output_file}")


if __name__ == "__main__":
    main() 