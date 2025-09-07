#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick Analysis of CV Extraction Results
Phân tích nhanh kết quả trích xuất CV
"""

import pandas as pd
import json
from pathlib import Path

def quick_analysis():
    """Phân tích nhanh kết quả"""
    
    # Load data
    df = pd.read_csv('cv_extracted_data_simple.csv', encoding='utf-8-sig')
    
    print("📊 PHÂN TÍCH NHANH KẾT QUẢ TRÍCH XUẤT CV")
    print("=" * 60)
    
    # Basic stats
    print(f"📁 Tổng số file: {len(df)}")
    print(f"❌ File có lỗi: {len(df[df['error'].notna() & (df['error'] != '')])}")
    print(f"✅ Tỷ lệ thành công: {((len(df) - len(df[df['error'].notna() & (df['error'] != '')])) / len(df) * 100):.1f}%")
    
    # Field completion rates
    print("\n📈 Tỷ lệ hoàn thành các trường:")
    fields = ['full_name', 'email', 'phone_number', 'linkedin_url', 'current_position', 
              'current_company', 'years_of_experience', 'skills', 'languages']
    
    for field in fields:
        if field in df.columns:
            completed = len(df[df[field].notna() & (df[field] != '') & (df[field] != '[]')])
            rate = completed / len(df) * 100
            print(f"  {field}: {completed}/{len(df)} ({rate:.1f}%)")
    
    # Sample results
    print("\n🎯 Mẫu kết quả trích xuất:")
    print("-" * 40)
    
    # Show first 3 successful extractions
    successful = df[df['error'].isna() | (df['error'] == '')].head(3)
    
    for idx, row in successful.iterrows():
        print(f"\n📄 File: {row['file_name']}")
        if pd.notna(row['full_name']) and row['full_name'] != '':
            names = str(row['full_name']).split(';')[:3]  # Show first 3 names
            print(f"  👤 Tên: {', '.join(names)}")
        if pd.notna(row['current_position']) and row['current_position'] != '':
            positions = str(row['current_position']).split(';')[:2]  # Show first 2 positions
            print(f"  💼 Chức vụ: {', '.join(positions)}")
        if pd.notna(row['current_company']) and row['current_company'] != '':
            companies = str(row['current_company']).split(';')[:2]  # Show first 2 companies
            print(f"  🏢 Công ty: {', '.join(companies)}")
        if pd.notna(row['years_of_experience']) and row['years_of_experience'] != '':
            print(f"  ⏰ Kinh nghiệm: {row['years_of_experience']} năm")
        if pd.notna(row['skills']) and row['skills'] != '' and row['skills'] != '[]':
            skills = str(row['skills']).split(';')[:3]  # Show first 3 skills
            print(f"  🛠️  Kỹ năng: {', '.join(skills)}")
    
    # Top positions and companies
    print("\n🏆 TOP CHỨC VỤ VÀ CÔNG TY:")
    print("-" * 40)
    
    # Count positions
    all_positions = []
    for positions in df['current_position'].dropna():
        if positions != '' and positions != '[]':
            pos_list = str(positions).split(';')
            all_positions.extend([pos.strip() for pos in pos_list if pos.strip()])
    
    if all_positions:
        from collections import Counter
        pos_counter = Counter(all_positions)
        print("  📊 Top 10 chức vụ:")
        for pos, count in pos_counter.most_common(10):
            print(f"    {pos}: {count}")
    
    # Count companies
    all_companies = []
    for companies in df['current_company'].dropna():
        if companies != '' and companies != '[]':
            comp_list = str(companies).split(';')
            all_companies.extend([comp.strip() for comp in comp_list if comp.strip()])
    
    if all_companies:
        comp_counter = Counter(all_companies)
        print("\n  🏢 Top 10 công ty:")
        for comp, count in comp_counter.most_common(10):
            print(f"    {comp}: {count}")
    
    # Experience distribution
    print("\n⏰ PHÂN BỐ KINH NGHIỆM:")
    print("-" * 40)
    
    exp_data = df['years_of_experience'].dropna()
    exp_data = exp_data[exp_data != '']
    
    if len(exp_data) > 0:
        try:
            exp_numeric = pd.to_numeric(exp_data, errors='coerce').dropna()
            if len(exp_numeric) > 0:
                print(f"  📊 Trung bình: {exp_numeric.mean():.1f} năm")
                print(f"  📊 Trung vị: {exp_numeric.median():.1f} năm")
                print(f"  📊 Min: {exp_numeric.min():.1f} năm")
                print(f"  📊 Max: {exp_numeric.max():.1f} năm")
                
                # Experience categories
                junior = len(exp_numeric[exp_numeric < 3])
                mid = len(exp_numeric[(exp_numeric >= 3) & (exp_numeric < 7)])
                senior = len(exp_numeric[(exp_numeric >= 7) & (exp_numeric < 15)])
                expert = len(exp_numeric[exp_numeric >= 15])
                
                print(f"  👶 Junior (<3 năm): {junior} ({junior/len(exp_numeric)*100:.1f}%)")
                print(f"  👨‍💼 Mid-level (3-7 năm): {mid} ({mid/len(exp_numeric)*100:.1f}%)")
                print(f"  👴 Senior (7-15 năm): {senior} ({senior/len(exp_numeric)*100:.1f}%)")
                print(f"  🧙‍♂️ Expert (15+ năm): {expert} ({expert/len(exp_numeric)*100:.1f}%)")
        except:
            print("  ❌ Không thể phân tích dữ liệu kinh nghiệm")
    
    print("\n✅ Phân tích hoàn tất!")
    print("💡 Gợi ý:")
    print("  - Mở file Excel để xem chi tiết")
    print("  - Sử dụng filter để tìm ứng viên phù hợp")
    print("  - Chạy analyze_results.py để phân tích chi tiết hơn")

if __name__ == "__main__":
    quick_analysis() 