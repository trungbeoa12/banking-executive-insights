#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Advanced Company Analysis for CV Data
Phân tích nâng cao về công ty, loại hình doanh nghiệp, ngân hàng, thời gian làm việc
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
from pathlib import Path
import json
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')

# Cấu hình font cho tiếng Việt
plt.rcParams['font.family'] = ['DejaVu Sans', 'Liberation Sans', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

class AdvancedCompanyAnalyzer:
    def __init__(self, csv_file: str):
        self.csv_file = csv_file
        self.df = None
        self.analysis_results = {}
        
        # Định nghĩa các từ khóa cho phân loại công ty
        self.company_keywords = {
            'ngan_hang': [
                'bank', 'ngân hàng', 'vietcombank', 'bidv', 'agribank', 'techcombank', 
                'mbbank', 'acb', 'vcb', 'tcb', 'vpb', 'shb', 'hdbank', 'sacombank',
                'vib', 'ocb', 'tpb', 'msb', 'seabank', 'kienlongbank', 'namabank',
                'pgbank', 'lienvietpostbank', 'vietinbank', 'bacabank', 'gpbank',
                'baovietbank', 'saigonbank', 'donga', 'eximbank', 'anbinhbank'
            ],
            'cong_ty_tai_chinh': [
                'finance', 'tài chính', 'investment', 'đầu tư', 'securities', 'chứng khoán',
                'insurance', 'bảo hiểm', 'fund', 'quỹ', 'asset management', 'quản lý tài sản',
                'credit', 'tín dụng', 'leasing', 'thuê mua', 'factoring', 'chiết khấu'
            ],
            'cong_ty_cong_nghe': [
                'technology', 'công nghệ', 'software', 'phần mềm', 'it', 'information technology',
                'digital', 'số', 'ai', 'artificial intelligence', 'machine learning',
                'data', 'dữ liệu', 'system', 'hệ thống', 'platform', 'nền tảng',
                'app', 'application', 'mobile', 'di động', 'web', 'internet'
            ],
            'cong_ty_xuat_nhap_khau': [
                'import', 'export', 'xuất khẩu', 'nhập khẩu', 'trading', 'thương mại',
                'trade', 'mậu dịch', 'logistics', 'hậu cần', 'supply chain', 'chuỗi cung ứng'
            ],
            'cong_ty_san_xuat': [
                'manufacturing', 'sản xuất', 'production', 'factory', 'nhà máy',
                'industrial', 'công nghiệp', 'textile', 'dệt may', 'electronics', 'điện tử',
                'automotive', 'ô tô', 'chemical', 'hóa chất', 'construction', 'xây dựng'
            ],
            'cong_ty_dich_vu': [
                'service', 'dịch vụ', 'consulting', 'tư vấn', 'audit', 'kiểm toán',
                'legal', 'luật', 'law', 'education', 'giáo dục', 'healthcare', 'y tế',
                'hospitality', 'khách sạn', 'restaurant', 'nhà hàng', 'retail', 'bán lẻ'
            ],
            'cong_ty_nha_nuoc': [
                'state', 'nhà nước', 'government', 'chính phủ', 'ministry', 'bộ',
                'department', 'sở', 'authority', 'cơ quan', 'institute', 'viện',
                'academy', 'học viện', 'university', 'đại học', 'college', 'cao đẳng'
            ],
            'cong_ty_quoc_te': [
                'international', 'quốc tế', 'global', 'toàn cầu', 'multinational',
                'foreign', 'nước ngoài', 'japan', 'nhật', 'korea', 'hàn', 'singapore',
                'singapore', 'thailand', 'thái', 'malaysia', 'malaysia', 'china', 'trung quốc',
                'usa', 'mỹ', 'europe', 'châu âu', 'australia', 'úc'
            ]
        }
        
        # Từ khóa cho ngân hàng cụ thể
        self.bank_keywords = {
            'ngan_hang_nha_nuoc': ['state bank', 'ngân hàng nhà nước', 'sbv', 'state bank of vietnam'],
            'ngan_hang_thuong_mai': [
                'vietcombank', 'bidv', 'agribank', 'techcombank', 'mbbank', 'acb', 'vcb', 'tcb',
                'vpb', 'shb', 'hdbank', 'sacombank', 'vib', 'ocb', 'tpb', 'msb', 'seabank',
                'kienlongbank', 'namabank', 'pgbank', 'lienvietpostbank', 'vietinbank',
                'bacabank', 'gpbank', 'baovietbank', 'saigonbank', 'donga', 'eximbank', 'anbinhbank'
            ],
            'ngan_hang_quoc_te': [
                'hsbc', 'citibank', 'standard chartered', 'anz', 'deutsche bank',
                'credit suisse', 'uob', 'ocbc', 'dbs', 'maybank', 'cimb', 'public bank'
            ],
            'cong_ty_tai_chinh': [
                'prudential', 'manulife', 'aia', 'sun life', 'generali', 'bảo việt',
                'pvi', 'pti', 'vndirect', 'ssi', 'hsc', 'tcv', 'mbs', 'vps', 'fpts'
            ]
        }
    
    def load_data(self):
        """Tải dữ liệu từ file CSV"""
        try:
            self.df = pd.read_csv(self.csv_file, encoding='utf-8')
            print(f"✅ Đã tải {len(self.df)} bản ghi từ {self.csv_file}")
            return True
        except Exception as e:
            print(f"❌ Lỗi khi tải dữ liệu: {e}")
            return False
    
    def clean_company_data(self):
        """Làm sạch dữ liệu công ty"""
        # Kiểm tra các cột có thể chứa thông tin công ty
        company_columns = ['current_company', 'company']
        company_col = None
        
        for col in company_columns:
            if col in self.df.columns:
                company_col = col
                break
        
        if company_col is None:
            # Nếu không có cột company riêng, thử trích xuất từ current_position
            if 'current_position' in self.df.columns:
                self.df['company_clean'] = self.df['current_position'].fillna('').astype(str)
                print(f"✅ Sử dụng current_position để trích xuất thông tin công ty")
            else:
                print("❌ Không tìm thấy cột thông tin công ty")
                return
        else:
            self.df['company_clean'] = self.df[company_col].fillna('').astype(str)
        
        # Làm sạch dữ liệu
        self.df['company_clean'] = self.df['company_clean'].str.strip()
        self.df['company_clean'] = self.df['company_clean'].replace('', np.nan)
        
        # Chuẩn hóa tên công ty
        self.df['company_normalized'] = self.df['company_clean'].str.lower()
        self.df['company_normalized'] = self.df['company_normalized'].str.replace(r'[^\w\s]', ' ', regex=True)
        self.df['company_normalized'] = self.df['company_normalized'].str.replace(r'\s+', ' ', regex=True)
        
        print(f"✅ Đã làm sạch dữ liệu công ty")
    
    def classify_companies(self):
        """Phân loại công ty theo loại hình"""
        if 'company_normalized' not in self.df.columns:
            print("❌ Chưa có dữ liệu công ty đã làm sạch")
            return
        
        # Thêm cột phân loại
        self.df['company_type'] = 'khac'
        
        for company_type, keywords in self.company_keywords.items():
            for keyword in keywords:
                mask = self.df['company_normalized'].str.contains(keyword, case=False, na=False)
                self.df.loc[mask, 'company_type'] = company_type
        
        # Thống kê phân loại
        company_stats = self.df['company_type'].value_counts()
        print("\n📊 Phân loại công ty:")
        for company_type, count in company_stats.items():
            percentage = (count / len(self.df)) * 100
            print(f"  {company_type}: {count} ({percentage:.1f}%)")
        
        self.analysis_results['company_classification'] = company_stats.to_dict()
    
    def analyze_banking_sector(self):
        """Phân tích chi tiết ngành ngân hàng"""
        if 'company_normalized' not in self.df.columns:
            return
        
        banking_data = []
        
        for bank_type, keywords in self.bank_keywords.items():
            for keyword in keywords:
                mask = self.df['company_normalized'].str.contains(keyword, case=False, na=False)
                if mask.any():
                    companies = self.df[mask]['company_clean'].unique()
                    for company in companies:
                        banking_data.append({
                            'company': company,
                            'bank_type': bank_type,
                            'keyword': keyword
                        })
        
        if banking_data:
            banking_df = pd.DataFrame(banking_data)
            bank_stats = banking_df['bank_type'].value_counts()
            
            print("\n🏦 Phân tích ngành ngân hàng:")
            for bank_type, count in bank_stats.items():
                print(f"  {bank_type}: {count} công ty")
            
            self.analysis_results['banking_analysis'] = {
                'bank_stats': bank_stats.to_dict(),
                'banking_companies': banking_df.to_dict('records')
            }
    
    def analyze_work_duration(self):
        """Phân tích thời gian làm việc"""
        # Kiểm tra các cột có thể chứa thông tin kinh nghiệm
        experience_columns = ['years_of_experience', 'experience', 'job_history']
        experience_col = None
        
        for col in experience_columns:
            if col in self.df.columns:
                experience_col = col
                break
        
        if experience_col is None:
            print("❌ Không có dữ liệu kinh nghiệm")
            return
        
        # Trích xuất thời gian từ kinh nghiệm
        duration_patterns = [
            r'(\d+)\s*(?:năm|year|yr)',
            r'(\d+)\s*(?:tháng|month|mon)',
            r'(\d+)\s*(?:tuần|week)',
            r'(\d+)\s*(?:ngày|day)'
        ]
        
        durations = []
        for exp in self.df[experience_col].dropna():
            if isinstance(exp, str):
                for pattern in duration_patterns:
                    matches = re.findall(pattern, exp, re.IGNORECASE)
                    for match in matches:
                        try:
                            duration = int(match)
                            if 'năm' in exp.lower() or 'year' in exp.lower():
                                durations.append(duration * 12)  # Chuyển về tháng
                            elif 'tháng' in exp.lower() or 'month' in exp.lower():
                                durations.append(duration)
                            elif 'tuần' in exp.lower() or 'week' in exp.lower():
                                durations.append(duration // 4)  # Ước tính tháng
                            elif 'ngày' in exp.lower() or 'day' in exp.lower():
                                durations.append(duration // 30)  # Ước tính tháng
                        except:
                            continue
        
        if durations:
            avg_duration = np.mean(durations)
            median_duration = np.median(durations)
            max_duration = np.max(durations)
            min_duration = np.min(durations)
            
            print(f"\n⏰ Phân tích thời gian làm việc:")
            print(f"  Trung bình: {avg_duration:.1f} tháng ({avg_duration/12:.1f} năm)")
            print(f"  Trung vị: {median_duration:.1f} tháng ({median_duration/12:.1f} năm)")
            print(f"  Tối đa: {max_duration} tháng ({max_duration/12:.1f} năm)")
            print(f"  Tối thiểu: {min_duration} tháng ({min_duration/12:.1f} năm)")
            
            self.analysis_results['work_duration'] = {
                'average_months': avg_duration,
                'median_months': median_duration,
                'max_months': max_duration,
                'min_months': min_duration,
                'all_durations': durations
            }
    
    def analyze_position_duration(self):
        """Phân tích thời gian làm việc theo chức vụ"""
        # Kiểm tra các cột có thể chứa thông tin chức vụ và kinh nghiệm
        position_columns = ['current_position', 'position']
        experience_columns = ['years_of_experience', 'experience', 'job_history']
        
        position_col = None
        experience_col = None
        
        for col in position_columns:
            if col in self.df.columns:
                position_col = col
                break
        
        for col in experience_columns:
            if col in self.df.columns:
                experience_col = col
                break
        
        if position_col is None or experience_col is None:
            print("❌ Không đủ dữ liệu để phân tích thời gian theo chức vụ")
            return
        
        position_durations = defaultdict(list)
        
        for idx, row in self.df.iterrows():
            if pd.notna(row[position_col]) and pd.notna(row[experience_col]):
                position = str(row[position_col]).lower()
                experience = str(row[experience_col])
                
                # Trích xuất thời gian
                duration_patterns = [
                    r'(\d+)\s*(?:năm|year|yr)',
                    r'(\d+)\s*(?:tháng|month|mon)'
                ]
                
                for pattern in duration_patterns:
                    matches = re.findall(pattern, experience, re.IGNORECASE)
                    for match in matches:
                        try:
                            duration = int(match)
                            if 'năm' in experience.lower() or 'year' in experience.lower():
                                duration = duration * 12
                            position_durations[position].append(duration)
                        except:
                            continue
        
        # Tính toán thống kê theo chức vụ
        position_stats = {}
        for position, durations in position_durations.items():
            if len(durations) >= 3:  # Chỉ xét chức vụ có ít nhất 3 người
                position_stats[position] = {
                    'count': len(durations),
                    'avg_months': np.mean(durations),
                    'median_months': np.median(durations),
                    'max_months': np.max(durations),
                    'min_months': np.min(durations)
                }
        
        if position_stats:
            print(f"\n👔 Phân tích thời gian làm việc theo chức vụ:")
            for position, stats in sorted(position_stats.items(), key=lambda x: x[1]['avg_months'], reverse=True)[:10]:
                print(f"  {position}: {stats['count']} người, TB {stats['avg_months']:.1f} tháng")
            
            self.analysis_results['position_duration'] = position_stats
    
    def create_visualizations(self):
        """Tạo biểu đồ phân tích"""
        fig, axes = plt.subplots(2, 3, figsize=(20, 12))
        fig.suptitle('Phân Tích Nâng Cao - Công Ty & Thời Gian Làm Việc', fontsize=16, fontweight='bold')
        
        # 1. Phân loại công ty
        if 'company_classification' in self.analysis_results:
            company_data = self.analysis_results['company_classification']
            if company_data:
                ax1 = axes[0, 0]
                labels = list(company_data.keys())
                sizes = list(company_data.values())
                colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))
                
                wedges, texts, autotexts = ax1.pie(sizes, labels=labels, autopct='%1.1f%%', 
                                                  colors=colors, startangle=90)
                ax1.set_title('Phân Loại Công Ty', fontweight='bold')
        
        # 2. Phân tích ngân hàng
        if 'banking_analysis' in self.analysis_results:
            bank_data = self.analysis_results['banking_analysis']['bank_stats']
            if bank_data:
                ax2 = axes[0, 1]
                bank_types = list(bank_data.keys())
                bank_counts = list(bank_data.values())
                
                bars = ax2.bar(bank_types, bank_counts, color='skyblue', alpha=0.7)
                ax2.set_title('Phân Tích Ngành Ngân Hàng', fontweight='bold')
                ax2.set_ylabel('Số Lượng Công Ty')
                ax2.tick_params(axis='x', rotation=45)
                
                # Thêm số liệu trên cột
                for bar, count in zip(bars, bank_counts):
                    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                            str(count), ha='center', va='bottom')
        
        # 3. Thời gian làm việc
        if 'work_duration' in self.analysis_results:
            durations = self.analysis_results['work_duration']['all_durations']
            if durations:
                ax3 = axes[0, 2]
                ax3.hist(durations, bins=30, color='lightgreen', alpha=0.7, edgecolor='black')
                ax3.set_title('Phân Bố Thời Gian Làm Việc', fontweight='bold')
                ax3.set_xlabel('Thời Gian (Tháng)')
                ax3.set_ylabel('Số Lượng')
                ax3.axvline(np.mean(durations), color='red', linestyle='--', 
                           label=f'TB: {np.mean(durations):.1f} tháng')
                ax3.legend()
        
        # 4. Top công ty theo số lượng ứng viên
        if 'company_clean' in self.df.columns:
            company_counts = self.df['company_clean'].value_counts().head(10)
            if not company_counts.empty:
                ax4 = axes[1, 0]
                company_names = list(company_counts.index)
                counts = list(company_counts.values)
                
                bars = ax4.barh(range(len(company_names)), counts, color='orange', alpha=0.7)
                ax4.set_yticks(range(len(company_names)))
                ax4.set_yticklabels(company_names)
                ax4.set_title('Top 10 Công Ty (Số Lượng Ứng Viên)', fontweight='bold')
                ax4.set_xlabel('Số Lượng Ứng Viên')
                
                # Thêm số liệu
                for i, count in enumerate(counts):
                    ax4.text(count + 0.1, i, str(count), va='center')
        
        # 5. Thời gian làm việc theo chức vụ
        if 'position_duration' in self.analysis_results:
            position_data = self.analysis_results['position_duration']
            if position_data:
                # Lấy top 10 chức vụ có thời gian trung bình cao nhất
                top_positions = sorted(position_data.items(), 
                                     key=lambda x: x[1]['avg_months'], reverse=True)[:10]
                
                ax5 = axes[1, 1]
                positions = [pos for pos, _ in top_positions]
                avg_durations = [data['avg_months'] for _, data in top_positions]
                
                bars = ax5.bar(range(len(positions)), avg_durations, color='purple', alpha=0.7)
                ax5.set_title('Thời Gian TB Theo Chức Vụ', fontweight='bold')
                ax5.set_ylabel('Thời Gian (Tháng)')
                ax5.set_xticks(range(len(positions)))
                ax5.set_xticklabels(positions, rotation=45, ha='right')
                
                # Thêm số liệu
                for i, duration in enumerate(avg_durations):
                    ax5.text(i, duration + 0.1, f'{duration:.1f}', ha='center', va='bottom')
        
        # 6. Phân tích kỹ năng theo công ty
        if 'skills' in self.df.columns and 'company_clean' in self.df.columns:
            # Tìm công ty có nhiều kỹ năng nhất
            company_skills = self.df.groupby('company_clean')['skills'].apply(
                lambda x: ';'.join(x.dropna().astype(str))
            ).str.count(';').add(1)
            
            top_skill_companies = company_skills.nlargest(8)
            if not top_skill_companies.empty:
                ax6 = axes[1, 2]
                companies = list(top_skill_companies.index)
                skill_counts = list(top_skill_companies.values)
                
                bars = ax6.bar(range(len(companies)), skill_counts, color='coral', alpha=0.7)
                ax6.set_title('Công Ty Có Nhiều Kỹ Năng Nhất', fontweight='bold')
                ax6.set_ylabel('Số Lượng Kỹ Năng')
                ax6.set_xticks(range(len(companies)))
                ax6.set_xticklabels(companies, rotation=45, ha='right')
                
                # Thêm số liệu
                for i, count in enumerate(skill_counts):
                    ax6.text(i, count + 0.1, str(count), ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('advanced_company_analysis.png', dpi=300, bbox_inches='tight')
        print(f"\n📊 Biểu đồ đã được lưu vào: advanced_company_analysis.png")
        # plt.show()  # Comment out để tránh hiển thị GUI
    
    def save_analysis(self):
        """Lưu kết quả phân tích"""
        output_file = 'advanced_company_analysis.json'
        
        def convert_numpy_types(obj):
            if isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy types
                return obj.item()
            else:
                return obj
        
        converted_results = convert_numpy_types(self.analysis_results)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(converted_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Kết quả phân tích đã được lưu vào: {output_file}")
    
    def run_analysis(self):
        """Chạy toàn bộ phân tích"""
        print("🚀 Bắt đầu phân tích nâng cao về công ty...")
        
        if not self.load_data():
            return
        
        self.clean_company_data()
        self.classify_companies()
        self.analyze_banking_sector()
        self.analyze_work_duration()
        self.analyze_position_duration()
        self.create_visualizations()
        self.save_analysis()
        
        print("\n" + "="*60)
        print("PHÂN TÍCH NÂNG CAO HOÀN THÀNH!")
        print("="*60)

def main():
    # Tìm file CSV có sẵn
    csv_files = [
        'cv_extracted_data_improved.csv',
        'cv_extracted_data_simple.csv', 
        'cv_extracted_data.csv',
        'cv_extracted_data_advanced.csv'
    ]
    
    csv_file = None
    for file in csv_files:
        if Path(file).exists():
            csv_file = file
            break
    
    if not csv_file:
        print("❌ Không tìm thấy file CSV kết quả!")
        print("Vui lòng chạy cv_extractor trước")
        return
    
    print(f"📁 Sử dụng file: {csv_file}")
    
    analyzer = AdvancedCompanyAnalyzer(csv_file)
    analyzer.run_analysis()

if __name__ == "__main__":
    main() 