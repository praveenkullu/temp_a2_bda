# Data Lake vs Data Warehouse: Comparative Study

A comprehensive comparison of two major approaches to big data storage and analytics using AWS cloud platforms.

## Project Structure

```
.
├── README.md                              # This file
├── step-by-step-guide.md                  # Complete 7-phase study guide
├── sample_queries/
│   ├── athena_queries.sql                 # Data Lake queries (S3 + Athena)
│   ├── redshift_queries.sql               # Data Warehouse queries (Redshift)
│   └── generate_sample_data.py            # Generate taxi trips + server logs
├── cost_analysis/
│   └── cost_projection.py                 # Cost comparison model + break-even
├── visualizations/
│   └── generate_charts.py                 # Generate 5 comparison charts
└── data/                                  # Generated sample data (after running scripts)
    ├── structured/
    │   ├── taxi/                           # Taxi trip records (CSV + Parquet)
    │   └── zones/                          # Zone lookup reference data
    └── unstructured/
        └── logs/                           # Simulated server logs (JSON)
```

## Quick Start

### 1. Generate Sample Data
```bash
pip install pandas pyarrow
python sample_queries/generate_sample_data.py
```

### 2. Run Cost Analysis
```bash
pip install tabulate
python cost_analysis/cost_projection.py
```

### 3. Generate Visualization Charts
```bash
pip install matplotlib numpy
python visualizations/generate_charts.py
```

## Platforms Compared

| Platform | Role | Service |
|----------|------|---------|
| AWS S3 + Athena | Data Lake | Serverless query on raw data |
| AWS Redshift | Data Warehouse | Managed columnar warehouse |

## Study Phases (7 Weeks)

1. **Fundamentals** — Define and differentiate data lakes and warehouses
2. **Platform Setup** — Configure AWS S3/Athena and Redshift
3. **Data Loading** — Load structured and unstructured sample data
4. **Benchmarking** — Run identical queries, measure performance
5. **Cost Analysis** — Compare pricing models and break-even points
6. **Visualization** — Generate charts and write the comparative report
7. **Final Assembly** — Compile deliverables and review

## Requirements

- Python 3.8+
- AWS Account (Free Tier eligible for initial testing)
- Python packages: `pandas`, `pyarrow`, `matplotlib`, `numpy`, `tabulate`
