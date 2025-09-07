# Banking Leadership Analysis - Makefile

.PHONY: help install test clean run-extract run-analysis run-full setup

help: ## Show this help message
	@echo "Banking Leadership Analysis - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt
	python -m spacy download xx_ent_wiki_sm

setup: ## Setup development environment
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt
	. venv/bin/activate && python -m spacy download xx_ent_wiki_sm

test: ## Run tests
	python -m pytest tests/ -v

test-single: ## Test with single CV file
	python src/test_single_cv.py

run-extract: ## Run CV extraction
	python src/cv_extractor_advanced.py

run-analysis: ## Run company analysis
	python src/improved_company_analysis.py

run-full: ## Run full pipeline
	python src/run_full_pipeline.py

run-linkedin: ## Run LinkedIn crawler
	python src/crawl_linkeind.py

clean: ## Clean temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.log" -delete
	find . -type f -name "temp_*" -delete
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/

format: ## Format code with black
	black src/ tests/

lint: ## Lint code with flake8
	flake8 src/ tests/

docs: ## Generate documentation
	@echo "Documentation is in docs/ directory"

docker-build: ## Build Docker image
	docker build -t banking-analysis .

docker-run: ## Run in Docker container
	docker run -v $(PWD)/data:/app/data -v $(PWD)/results:/app/results banking-analysis
