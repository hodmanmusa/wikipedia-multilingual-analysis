# Multilingual Wikipedia Technology Knowledge Analysis

![Python](https://img.shields.io/badge/Python-Data%20Engineering-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Exploratory%20Analysis-F37626?logo=jupyter&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)

An end-to-end data engineering and exploratory data analysis project investigating the representation of technology-related knowledge across six Wikipedia language editions, with a particular focus on Pashto as a low-resource language.

## Overview

Access to technical knowledge is not equally distributed across languages. This project explores differences in technology-related Wikipedia article coverage by collecting, transforming, storing, cleaning and analyzing multilingual article and category metadata.

The project combines Python-based data collection, relational database design, SQL and exploratory data analysis to investigate knowledge gaps and establish a foundation for future low-resource NLP research.

## Objectives

- Collect technology-related article and category metadata from six Wikipedia editions.
- Build an ETL pipeline for multilingual data collection and preparation.
- Organize article, category and article–category relationship data in PostgreSQL and CSV datasets.
- Remove irrelevant maintenance and disambiguation entries to improve dataset quality.
- Compare technology-related article coverage across languages and identify opportunities for expanding Pashto content.

## Data engineering workflow

```mermaid
flowchart LR
    A[Wikipedia API] --> B[Extract article and category metadata]
    B --> C[Transform and structure records]
    C --> D[PostgreSQL and CSV]
    D --> E[Data cleaning and filtering]
    E --> F[Exploratory data analysis]
    F --> G[Cross-language comparisons and visualizations]
```

| Stage | Description |
| --- | --- |
| Extract | Retrieve Wikipedia article and category metadata. |
| Transform | Structure multilingual records and article–category relationships. |
| Load | Store structured data in PostgreSQL and CSV files. |
| Clean | Filter maintenance and disambiguation entries. |
| Analyze | Use Python notebooks to compare article coverage and visualize patterns. |

## Dataset and results

The final cleaned dataset contains **33,058 articles across six language editions**.

| Language | Code | Cleaned articles |
| --- | --- | ---: |
| English | `en` | 15,741 |
| German | `de` | 8,068 |
| Arabic | `ar` | 5,423 |
| Turkish | `tr` | 2,025 |
| Persian | `fa` | 1,651 |
| Pashto | `ps` | 150 |
| **Total** | | **33,058** |

```mermaid
xychart-beta
    title "Technology-related articles in the cleaned dataset"
    x-axis [English, German, Arabic, Turkish, Persian, Pashto]
    y-axis "Articles" 0 --> 16000
    bar [15741, 8068, 5423, 2025, 1651, 150]
```

### Key findings

- English has the largest article count in the collected dataset, followed by German and Arabic.
- Pashto has the smallest representation, with 150 articles, illustrating a substantial coverage gap within the selected sample.
- The collected metadata and category relationships provide a starting point for identifying underrepresented technical topics and supporting future Pashto content development.

These results describe the project's collected and cleaned dataset, not the complete contents of Wikipedia or a direct measure of article quality.

## Technologies

| Area | Tools |
| --- | --- |
| Programming and collection | Python, Wikipedia API |
| Storage and querying | PostgreSQL, SQL, CSV |
| Data preparation and analysis | pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Interactive analysis | Jupyter Notebook |

## Repository structure

```text
wikipedia-multilingual-analysis/
├── data/             # Project datasets
├── notebooks/        # Exploratory analysis and visualizations
├── scripts/          # Data pipeline scripts
├── sql/              # Database-related SQL files
├── requirements.txt  # Dependency manifest
└── README.md         # Project documentation
```

## Getting started

Clone the repository:

```bash
git clone https://github.com/hodmanmusa/wikipedia-multilingual-analysis.git
cd wikipedia-multilingual-analysis
```

Create an isolated Python environment:

```bash
python -m venv .venv
```

Activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

Or on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the core analysis packages (the current `requirements.txt` is empty):

```bash
python -m pip install pandas numpy matplotlib seaborn jupyter requests psycopg2-binary
```

The package list is a suggested starting environment rather than a tested, pinned dependency set. Inspect the imports in the scripts and notebooks for any additional dependencies.

### Explore the analysis

```bash
jupyter notebook
```

Open the notebooks in `notebooks/` to explore the analysis. To rerun the collection pipeline, inspect the scripts in `scripts/` and SQL files in `sql/`, configure a local PostgreSQL database as required, and use your own database credentials. Exact script execution order and configuration depend on the implementation.

## Limitations

- Wikipedia category structures and naming conventions differ between language editions.
- The collected data represent a snapshot and may change as Wikipedia evolves.
- Article counts alone do not measure article quality, depth or completeness.
- Cleaning and category selection influence the scope of the final dataset.
- The analysis focuses on technology-related knowledge rather than all Wikipedia content.

## Future work

- Improve cross-language topic alignment using Wikidata identifiers.
- Extend the analysis to article length, quality indicators and topic-level coverage.
- Automate periodic collection and dataset updates.
- Identify high-priority missing topics to support Pashto Wikipedia contributors.
- Explore the dataset's potential for low-resource NLP and multilingual knowledge analysis.

## Academic presentation

This project was presented at the **İki Doğu İki Batı Uluslararası Öğrenci Sempozyumu** (International Student Symposium) in May 2026.

## Data source and attribution

The source data are derived from [Wikipedia](https://www.wikipedia.org/) through the [MediaWiki API](https://www.mediawiki.org/wiki/API:Main_page). Consult the applicable Wikimedia attribution and licensing requirements before redistributing source content. This repository does not declare an explicit software license at present.

## Author

**Hazrat Musa Hodman**  
MSc Artificial Intelligence student, Konya Technical University  
Research interests: low-resource NLP, multilingual data engineering and applied AI.

[GitHub](https://github.com/hodmanmusa) · [LinkedIn](https://www.linkedin.com/in/musa-hodman/)
