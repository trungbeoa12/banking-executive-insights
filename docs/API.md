# API Documentation

## CV Extractor API

### Basic Usage

```python
from src.cv_extractor import CVExtractor

# Initialize extractor
extractor = CVExtractor(data_dir="data/cv_files")

# Extract from single file
result = extractor.extract_single_cv("path/to/cv.pdf")

# Extract from all files
results = extractor.extract_all_cvs()
```

### Advanced Usage

```python
from src.cv_extractor_advanced import AdvancedCVExtractor

# Initialize with free language model
extractor = AdvancedCVExtractor(
    data_dir="data/cv_files",
    output_file="results/extracted_data.csv"
)

# Run extraction
df = extractor.run()
```

## LinkedIn Crawler API

### Basic Usage

```python
from src.crawl_linkeind import LinkedInCrawler

# Initialize crawler
crawler = LinkedInCrawler()

# Manual login
crawler.manual_login()

# Crawl profile
profile_data = crawler.crawl_profile("https://linkedin.com/in/username")
```

## Analysis API

### Company Analysis

```python
from src.improved_company_analysis import ImprovedCompanyAnalyzer

# Initialize analyzer
analyzer = ImprovedCompanyAnalyzer("results/extracted_data.csv")

# Run analysis
analyzer.run_analysis()
```

### Skills Analysis

```python
from src.analyze_results import SkillsAnalyzer

# Initialize analyzer
analyzer = SkillsAnalyzer("results/extracted_data.csv")

# Analyze skills
skills_data = analyzer.analyze_skills()
```
