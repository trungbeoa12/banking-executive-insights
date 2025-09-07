"""
Banking Leadership Analysis - Source Package

This package contains all the core modules for analyzing banking leadership skills
and experience from CV and LinkedIn data.

Modules:
- cv_extractor: Basic CV information extraction
- cv_extractor_advanced: Advanced CV extraction with AI models
- crawl_linkeind: LinkedIn profile crawling
- improved_company_analysis: Company and industry analysis
- analyze_results: Skills and experience analysis
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

# Import main classes for easy access
from .cv_extractor import CVExtractor
from .cv_extractor_advanced import AdvancedCVExtractor
from .improved_company_analysis import ImprovedCompanyAnalyzer

__all__ = [
    'CVExtractor',
    'AdvancedCVExtractor', 
    'ImprovedCompanyAnalyzer'
]
