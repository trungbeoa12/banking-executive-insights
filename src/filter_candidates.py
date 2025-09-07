#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Filter Candidates
Lọc ứng viên phù hợp với các tiêu chí
"""

import pandas as pd
import numpy as np
from pathlib import Path

class CandidateFilter:
    def __init__(self, csv_file: str = 'cv_extracted_data_simple.csv'):
        """Khởi tạo filter"""
        self.df = pd.read_csv(csv_file, encoding='utf-8-sig')
        print(f"Đã tải {len(self.df)} ứng viên")
    
    def filter_by_experience(self, min_years: int = 5, max_years: int = 20):
        """Lọc theo kinh nghiệm"""
        print(f"\n🔍 Lọc ứng viên có {min_years}-{max_years} năm kinh nghiệm...")
        
        # Convert experience to numeric
        exp_data = pd.to_numeric(self.df['years_of_experience'], errors='coerce')
        filtered = self.df[(exp_data >= min_years) & (exp_data <= max_years)]
        
        print(f"Tìm thấy {len(filtered)} ứng viên")
        return filtered
    
    def filter_by_position(self, keywords: list):
        """Lọc theo chức vụ"""
        print(f"\n🔍 Lọc ứng viên có chức vụ chứa: {', '.join(keywords)}...")
        
        filtered = self.df[self.df['current_position'].str.contains('|'.join(keywords), 
                                                                   case=False, na=False)]
        
        print(f"Tìm thấy {len(filtered)} ứng viên")
        return filtered
    
    def filter_by_skills(self, required_skills: list, min_skills: int = 1):
        """Lọc theo kỹ năng"""
        print(f"\n🔍 Lọc ứng viên có ít nhất {min_skills} kỹ năng trong: {', '.join(required_skills)}...")
        
        def has_required_skills(skills_str):
            if pd.isna(skills_str) or skills_str == '' or skills_str == '[]':
                return False
            skills = str(skills_str).lower().split(';')
            skills = [s.strip() for s in skills if s.strip()]
            matching_skills = [s for s in skills if any(req.lower() in s for req in required_skills)]
            return len(matching_skills) >= min_skills
        
        filtered = self.df[self.df['skills'].apply(has_required_skills)]
        
        print(f"Tìm thấy {len(filtered)} ứng viên")
        return filtered
    
    def filter_by_languages(self, languages: list):
        """Lọc theo ngôn ngữ"""
        print(f"\n🔍 Lọc ứng viên biết ngôn ngữ: {', '.join(languages)}...")
        
        def knows_language(lang_str):
            if pd.isna(lang_str) or lang_str == '' or lang_str == '[]':
                return False
            langs = str(lang_str).lower().split(';')
            langs = [l.strip() for l in langs if l.strip()]
            return any(lang.lower() in l for l in langs for lang in languages)
        
        filtered = self.df[self.df['languages'].apply(knows_language)]
        
        print(f"Tìm thấy {len(filtered)} ứng viên")
        return filtered
    
    def filter_senior_management(self):
        """Lọc ứng viên quản lý cấp cao"""
        print(f"\n🔍 Lọc ứng viên quản lý cấp cao...")
        
        senior_keywords = [
            'ceo', 'cto', 'cfo', 'coo', 'vp', 'director', 'head of', 'chief',
            'manager', 'senior', 'lead', 'principal', 'executive'
        ]
        
        filtered = self.df[self.df['current_position'].str.contains('|'.join(senior_keywords), 
                                                                   case=False, na=False)]
        
        print(f"Tìm thấy {len(filtered)} ứng viên quản lý cấp cao")
        return filtered
    
    def filter_tech_roles(self):
        """Lọc ứng viên kỹ thuật"""
        print(f"\n🔍 Lọc ứng viên kỹ thuật...")
        
        tech_keywords = [
            'engineer', 'developer', 'programmer', 'architect', 'analyst',
            'scientist', 'specialist', 'consultant', 'technician'
        ]
        
        filtered = self.df[self.df['current_position'].str.contains('|'.join(tech_keywords), 
                                                                   case=False, na=False)]
        
        print(f"Tìm thấy {len(filtered)} ứng viên kỹ thuật")
        return filtered
    
    def filter_finance_roles(self):
        """Lọc ứng viên tài chính"""
        print(f"\n🔍 Lọc ứng viên tài chính...")
        
        finance_keywords = [
            'finance', 'accounting', 'audit', 'tax', 'treasury', 'investment',
            'banking', 'financial', 'controller', 'accountant', 'analyst'
        ]
        
        filtered = self.df[self.df['current_position'].str.contains('|'.join(finance_keywords), 
                                                                   case=False, na=False)]
        
        print(f"Tìm thấy {len(filtered)} ứng viên tài chính")
        return filtered
    
    def save_filtered_results(self, filtered_df: pd.DataFrame, filename: str):
        """Lưu kết quả lọc"""
        output_file = f"filtered_{filename}.csv"
        filtered_df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"✅ Đã lưu {len(filtered_df)} ứng viên vào {output_file}")
        
        # Also save as Excel
        excel_file = f"filtered_{filename}.xlsx"
        filtered_df.to_excel(excel_file, index=False)
        print(f"✅ Đã lưu {len(filtered_df)} ứng viên vào {excel_file}")
    
    def show_sample_results(self, filtered_df: pd.DataFrame, num_samples: int = 5):
        """Hiển thị mẫu kết quả"""
        print(f"\n📋 Mẫu {min(num_samples, len(filtered_df))} ứng viên:")
        print("-" * 80)
        
        for idx, row in filtered_df.head(num_samples).iterrows():
            print(f"\n👤 {row['file_name']}")
            if pd.notna(row['full_name']) and row['full_name'] != '':
                names = str(row['full_name']).split(';')[:2]
                print(f"   Tên: {', '.join(names)}")
            if pd.notna(row['current_position']) and row['current_position'] != '':
                positions = str(row['current_position']).split(';')[:2]
                print(f"   Chức vụ: {', '.join(positions)}")
            if pd.notna(row['current_company']) and row['current_company'] != '':
                companies = str(row['current_company']).split(';')[:2]
                print(f"   Công ty: {', '.join(companies)}")
            if pd.notna(row['years_of_experience']) and row['years_of_experience'] != '':
                print(f"   Kinh nghiệm: {row['years_of_experience']} năm")
            if pd.notna(row['skills']) and row['skills'] != '' and row['skills'] != '[]':
                skills = str(row['skills']).split(';')[:3]
                print(f"   Kỹ năng: {', '.join(skills)}")

def main():
    """Main function"""
    print("🎯 BỘ LỌC ỨNG VIÊN")
    print("=" * 60)
    
    # Initialize filter
    filter_tool = CandidateFilter()
    
    while True:
        print("\n📋 Chọn loại lọc:")
        print("1. Lọc theo kinh nghiệm")
        print("2. Lọc theo chức vụ")
        print("3. Lọc theo kỹ năng")
        print("4. Lọc theo ngôn ngữ")
        print("5. Lọc quản lý cấp cao")
        print("6. Lọc kỹ thuật")
        print("7. Lọc tài chính")
        print("8. Lọc tùy chỉnh (kết hợp nhiều điều kiện)")
        print("0. Thoát")
        
        choice = input("\nNhập lựa chọn (0-8): ").strip()
        
        if choice == '0':
            print("👋 Tạm biệt!")
            break
        
        elif choice == '1':
            min_exp = int(input("Kinh nghiệm tối thiểu (năm): ") or "5")
            max_exp = int(input("Kinh nghiệm tối đa (năm): ") or "20")
            filtered = filter_tool.filter_by_experience(min_exp, max_exp)
            filter_tool.show_sample_results(filtered)
            if len(filtered) > 0:
                save = input("Lưu kết quả? (y/n): ").strip().lower()
                if save == 'y':
                    filter_tool.save_filtered_results(filtered, f"experience_{min_exp}_{max_exp}_years")
        
        elif choice == '2':
            keywords = input("Nhập từ khóa chức vụ (phân cách bằng dấu phẩy): ").strip()
            keywords = [k.strip() for k in keywords.split(',') if k.strip()]
            filtered = filter_tool.filter_by_position(keywords)
            filter_tool.show_sample_results(filtered)
            if len(filtered) > 0:
                save = input("Lưu kết quả? (y/n): ").strip().lower()
                if save == 'y':
                    filter_tool.save_filtered_results(filtered, f"position_{'_'.join(keywords)}")
        
        elif choice == '3':
            skills = input("Nhập kỹ năng cần thiết (phân cách bằng dấu phẩy): ").strip()
            skills = [s.strip() for s in skills.split(',') if s.strip()]
            min_skills = int(input("Số kỹ năng tối thiểu: ") or "1")
            filtered = filter_tool.filter_by_skills(skills, min_skills)
            filter_tool.show_sample_results(filtered)
            if len(filtered) > 0:
                save = input("Lưu kết quả? (y/n): ").strip().lower()
                if save == 'y':
                    filter_tool.save_filtered_results(filtered, f"skills_{'_'.join(skills)}")
        
        elif choice == '4':
            langs = input("Nhập ngôn ngữ (phân cách bằng dấu phẩy): ").strip()
            langs = [l.strip() for l in langs.split(',') if l.strip()]
            filtered = filter_tool.filter_by_languages(langs)
            filter_tool.show_sample_results(filtered)
            if len(filtered) > 0:
                save = input("Lưu kết quả? (y/n): ").strip().lower()
                if save == 'y':
                    filter_tool.save_filtered_results(filtered, f"languages_{'_'.join(langs)}")
        
        elif choice == '5':
            filtered = filter_tool.filter_senior_management()
            filter_tool.show_sample_results(filtered)
            if len(filtered) > 0:
                save = input("Lưu kết quả? (y/n): ").strip().lower()
                if save == 'y':
                    filter_tool.save_filtered_results(filtered, "senior_management")
        
        elif choice == '6':
            filtered = filter_tool.filter_tech_roles()
            filter_tool.show_sample_results(filtered)
            if len(filtered) > 0:
                save = input("Lưu kết quả? (y/n): ").strip().lower()
                if save == 'y':
                    filter_tool.save_filtered_results(filtered, "tech_roles")
        
        elif choice == '7':
            filtered = filter_tool.filter_finance_roles()
            filter_tool.show_sample_results(filtered)
            if len(filtered) > 0:
                save = input("Lưu kết quả? (y/n): ").strip().lower()
                if save == 'y':
                    filter_tool.save_filtered_results(filtered, "finance_roles")
        
        elif choice == '8':
            print("🔧 Lọc tùy chỉnh - Kết hợp nhiều điều kiện")
            print("(Tính năng này sẽ được phát triển thêm)")
        
        else:
            print("❌ Lựa chọn không hợp lệ!")

if __name__ == "__main__":
    main() 