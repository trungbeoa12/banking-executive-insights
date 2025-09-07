#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Improved Company Analysis for CV Data
Phiên bản cải tiến với biểu đồ đẹp hơn và dễ đọc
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

# Cấu hình matplotlib cho biểu đồ đẹp hơn
plt.style.use('default')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 16

# Cấu hình font đơn giản
plt.rcParams['font.family'] = ['DejaVu Sans', 'Liberation Sans']

class ImprovedCompanyAnalyzer:
    def __init__(self, csv_file: str):
        self.csv_file = csv_file
        self.df = None
        self.analysis_results = {}
        
        # Định nghĩa các từ khóa cho phân loại công ty
        self.company_keywords = {
            'Ngân hàng': [
                'bank', 'ngân hàng', 'vietcombank', 'bidv', 'agribank', 'techcombank', 
                'mbbank', 'acb', 'vcb', 'tcb', 'vpb', 'shb', 'hdbank', 'sacombank',
                'vib', 'ocb', 'tpb', 'msb', 'seabank', 'kienlongbank', 'namabank',
                'pgbank', 'lienvietpostbank', 'vietinbank', 'bacabank', 'gpbank',
                'baovietbank', 'saigonbank', 'donga', 'eximbank', 'anbinhbank'
            ],
            'Tài chính': [
                'finance', 'tài chính', 'investment', 'đầu tư', 'securities', 'chứng khoán',
                'insurance', 'bảo hiểm', 'fund', 'quỹ', 'asset management', 'quản lý tài sản',
                'credit', 'tín dụng', 'leasing', 'thuê mua', 'factoring', 'chiết khấu'
            ],
            'Công nghệ': [
                'technology', 'công nghệ', 'software', 'phần mềm', 'it', 'information technology',
                'digital', 'số', 'ai', 'artificial intelligence', 'machine learning',
                'data', 'dữ liệu', 'system', 'hệ thống', 'platform', 'nền tảng',
                'app', 'application', 'mobile', 'di động', 'web', 'internet'
            ],
            'Thương mại': [
                'import', 'export', 'xuất khẩu', 'nhập khẩu', 'trading', 'thương mại',
                'trade', 'mậu dịch', 'logistics', 'hậu cần', 'supply chain', 'chuỗi cung ứng'
            ],
            'Sản xuất': [
                'manufacturing', 'sản xuất', 'production', 'factory', 'nhà máy',
                'industrial', 'công nghiệp', 'textile', 'dệt may', 'electronics', 'điện tử',
                'automotive', 'ô tô', 'chemical', 'hóa chất', 'construction', 'xây dựng'
            ],
            'Dịch vụ': [
                'service', 'dịch vụ', 'consulting', 'tư vấn', 'audit', 'kiểm toán',
                'legal', 'luật', 'law', 'education', 'giáo dục', 'healthcare', 'y tế',
                'hospitality', 'khách sạn', 'restaurant', 'nhà hàng', 'retail', 'bán lẻ'
            ],
            'Nhà nước': [
                'state', 'nhà nước', 'government', 'chính phủ', 'ministry', 'bộ',
                'department', 'sở', 'authority', 'cơ quan', 'institute', 'viện',
                'academy', 'học viện', 'university', 'đại học', 'college', 'cao đẳng'
            ],
            'Quốc tế': [
                'international', 'quốc tế', 'global', 'toàn cầu', 'multinational',
                'foreign', 'nước ngoài', 'japan', 'nhật', 'korea', 'hàn', 'singapore',
                'thailand', 'thái', 'malaysia', 'china', 'trung quốc',
                'usa', 'mỹ', 'europe', 'châu âu', 'australia', 'úc'
            ]
        }
        
        # Từ khóa cho ngân hàng cụ thể
        self.bank_keywords = {
            'Ngân hàng Nhà nước': ['state bank', 'ngân hàng nhà nước', 'sbv', 'state bank of vietnam'],
            'Ngân hàng TMCP': [
                'vietcombank', 'bidv', 'agribank', 'techcombank', 'mbbank', 'acb', 'vcb', 'tcb',
                'vpb', 'shb', 'hdbank', 'sacombank', 'vib', 'ocb', 'tpb', 'msb', 'seabank',
                'kienlongbank', 'namabank', 'pgbank', 'lienvietpostbank', 'vietinbank',
                'bacabank', 'gpbank', 'baovietbank', 'saigonbank', 'donga', 'eximbank', 'anbinhbank'
            ],
            'Ngân hàng Quốc tế': [
                'hsbc', 'citibank', 'standard chartered', 'anz', 'deutsche bank',
                'credit suisse', 'uob', 'ocbc', 'dbs', 'maybank', 'cimb', 'public bank'
            ],
            'Công ty Tài chính': [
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
        self.df['company_type'] = 'Khác'
        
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
    
    def create_visualizations(self):
        """Tạo biểu đồ phân tích đẹp hơn"""
        # Tạo figure với 2x2 subplots
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Phân Tích Nâng Cao - Công Ty & Thời Gian Làm Việc', 
                     fontsize=18, fontweight='bold', y=0.95)
        
        # Màu sắc đẹp cho biểu đồ
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F']
        
        # 1. Phân loại công ty (Biểu đồ tròn)
        if 'company_classification' in self.analysis_results:
            company_data = self.analysis_results['company_classification']
            if company_data:
                ax1 = axes[0, 0]
                labels = list(company_data.keys())
                sizes = list(company_data.values())
                
                # Chỉ hiển thị top 6 và gộp phần còn lại
                if len(labels) > 6:
                    top_labels = labels[:6]
                    top_sizes = sizes[:6]
                    other_size = sum(sizes[6:])
                    top_labels.append('Khác')
                    top_sizes.append(other_size)
                    labels = top_labels
                    sizes = top_sizes
                
                wedges, texts, autotexts = ax1.pie(sizes, labels=labels, autopct='%1.1f%%', 
                                                  colors=colors[:len(labels)], startangle=90,
                                                  textprops={'fontsize': 10})
                ax1.set_title('Phân Loại Công Ty', fontweight='bold', fontsize=14)
                
                # Làm đẹp text
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
        
        # 2. Phân tích ngân hàng (Biểu đồ cột)
        if 'banking_analysis' in self.analysis_results:
            bank_data = self.analysis_results['banking_analysis']['bank_stats']
            if bank_data:
                ax2 = axes[0, 1]
                bank_types = list(bank_data.keys())
                bank_counts = list(bank_data.values())
                
                bars = ax2.bar(bank_types, bank_counts, color='#4ECDC4', alpha=0.8, edgecolor='black')
                ax2.set_title('Phân Tích Ngành Ngân Hàng', fontweight='bold', fontsize=14)
                ax2.set_ylabel('Số Lượng Công Ty', fontsize=12)
                ax2.tick_params(axis='x', rotation=45)
                
                # Thêm số liệu trên cột
                for bar, count in zip(bars, bank_counts):
                    height = bar.get_height()
                    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                            f'{count}', ha='center', va='bottom', fontweight='bold')
        
        # 3. Thời gian làm việc (Histogram)
        if 'work_duration' in self.analysis_results:
            durations = self.analysis_results['work_duration']['all_durations']
            if durations:
                ax3 = axes[1, 0]
                # Giới hạn dữ liệu để biểu đồ đẹp hơn
                filtered_durations = [d for d in durations if d <= 120]  # <= 10 năm
                
                ax3.hist(filtered_durations, bins=20, color='#96CEB4', alpha=0.8, 
                        edgecolor='black', linewidth=0.5)
                ax3.set_title('Phân Bố Thời Gian Làm Việc', fontweight='bold', fontsize=14)
                ax3.set_xlabel('Thời Gian (Tháng)', fontsize=12)
                ax3.set_ylabel('Số Lượng', fontsize=12)
                
                # Thêm đường trung bình
                mean_duration = np.mean(filtered_durations)
                ax3.axvline(mean_duration, color='red', linestyle='--', linewidth=2,
                           label=f'Trung bình: {mean_duration:.1f} tháng')
                ax3.legend()
        
        # 4. Top công ty theo số lượng ứng viên
        if 'company_clean' in self.df.columns:
            company_counts = self.df['company_clean'].value_counts().head(8)
            if not company_counts.empty:
                ax4 = axes[1, 1]
                company_names = list(company_counts.index)
                counts = list(company_counts.values)
                
                # Rút gọn tên công ty nếu quá dài
                short_names = []
                for name in company_names:
                    if len(name) > 30:
                        short_names.append(name[:27] + '...')
                    else:
                        short_names.append(name)
                
                bars = ax4.barh(range(len(short_names)), counts, color='#FFEAA7', 
                               alpha=0.8, edgecolor='black')
                ax4.set_yticks(range(len(short_names)))
                ax4.set_yticklabels(short_names)
                ax4.set_title('Top 8 Công Ty (Số Lượng Ứng Viên)', fontweight='bold', fontsize=14)
                ax4.set_xlabel('Số Lượng Ứng Viên', fontsize=12)
                
                # Thêm số liệu
                for i, count in enumerate(counts):
                    ax4.text(count + 0.5, i, str(count), va='center', fontweight='bold')
        
        # Điều chỉnh layout
        plt.tight_layout()
        plt.subplots_adjust(top=0.9)
        
        # Lưu biểu đồ với chất lượng cao
        plt.savefig('improved_company_analysis.png', dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        print(f"\n📊 Biểu đồ cải tiến đã được lưu vào: improved_company_analysis.png")
    
    def save_analysis(self):
        """Lưu kết quả phân tích"""
        output_file = 'improved_company_analysis.json'
        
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
    
    analyzer = ImprovedCompanyAnalyzer(csv_file)
    analyzer.run_analysis()

if __name__ == "__main__":
    main() 