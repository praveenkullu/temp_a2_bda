# Data Lake vs Data Warehouse: Comparative Study

## Step-by-Step Process Guide

---

## Phase 1: Understanding the Fundamentals (Week 1)

### Step 1: Define Data Lake and Data Warehouse

#### Data Lake
- A centralized repository that stores **raw data in its native format** (structured, semi-structured, unstructured)
- Follows a **schema-on-read** approach — data is structured only when read/queried
- Stores everything: JSON, CSV, Parquet, images, logs, videos
- Ideal for data scientists and advanced analytics

#### Data Warehouse
- A centralized repository that stores **processed, structured data** optimized for analytics
- Follows a **schema-on-write** approach — data is cleaned and structured before loading
- Stores structured relational data in tables with predefined schemas
- Ideal for business analysts and reporting

### Step 2: Create a Differentiation Matrix

| Feature               | Data Lake                        | Data Warehouse                  |
|------------------------|----------------------------------|---------------------------------|
| **Data Type**          | Raw (structured + unstructured)  | Processed (structured only)     |
| **Schema**             | Schema-on-read                   | Schema-on-write                 |
| **Users**              | Data scientists, engineers       | Business analysts, managers     |
| **Processing**         | ELT (Extract, Load, Transform)   | ETL (Extract, Transform, Load)  |
| **Cost**               | Lower storage, variable compute  | Higher storage + compute        |
| **Agility**            | Highly agile, flexible           | Less agile, rigid schema        |
| **Data Quality**       | Raw, may have duplicates         | Curated, high quality           |
| **Scalability**        | Highly scalable (petabyte+)      | Scalable but more expensive     |
| **Query Performance**  | Varies (depends on optimization) | Optimized for fast queries      |
| **Use Case**           | ML, exploration, log analytics   | BI dashboards, KPI reports      |

---

## Phase 2: Cloud Platform Selection and Setup (Week 2)

### Step 3: Choose Cloud Platforms for Comparison

#### Option A — Data Lake Stack (AWS S3 + Athena)
- **AWS S3**: Object storage for raw data files
- **AWS Athena**: Serverless interactive query service (queries data directly in S3)
- **AWS Glue**: Data catalog and ETL service (optional)

#### Option B — Data Warehouse Stack (AWS Redshift)
- **AWS Redshift**: Fully managed petabyte-scale data warehouse
- Uses columnar storage and massively parallel processing (MPP)
- Optimized for complex SQL queries on structured data

#### Alternative Platforms (pick based on preference)
| Role            | AWS                  | Azure                        | GCP                     |
|-----------------|----------------------|------------------------------|-------------------------|
| Data Lake       | S3 + Athena          | ADLS Gen2 + Synapse Serverless | GCS + BigQuery (ext.)  |
| Data Warehouse  | Redshift             | Synapse Dedicated Pool       | BigQuery                |

### Step 4: Set Up AWS Accounts and Services

```bash
# 1. Install AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# 2. Configure credentials
aws configure
# Enter: Access Key ID, Secret Access Key, Region (us-east-1), Output (json)

# 3. Create S3 bucket for Data Lake
aws s3 mb s3://datalake-comparison-study-<your-id> --region us-east-1

# 4. Create Redshift cluster for Data Warehouse
aws redshift create-cluster \
  --cluster-identifier comparison-study-cluster \
  --node-type dc2.large \
  --master-username admin \
  --master-user-password YourSecurePassword123! \
  --number-of-nodes 2
```

### Step 5: Prepare Sample Datasets

#### Structured Data (for both platforms)
- **Source**: Use publicly available datasets
  - NYC Taxi Trip Data (~2GB CSV)
  - TPC-H Benchmark Data (standard for warehouse testing)
  - Kaggle datasets (e.g., e-commerce transactions)

#### Unstructured Data (for Data Lake only)
- Server log files (Apache/Nginx logs)
- JSON API responses (e.g., Twitter/GitHub API data)
- IoT sensor data in nested JSON format

```bash
# Download sample structured data
wget https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2023-01.parquet

# Upload to S3 (Data Lake)
aws s3 cp yellow_tripdata_2023-01.parquet s3://datalake-comparison-study-<your-id>/structured/

# Generate sample unstructured data (server logs)
# See: sample_queries/generate_sample_data.py
```

---

## Phase 3: Data Loading and Schema Design (Week 3)

### Step 6: Load Data into Data Lake (S3 + Athena)

```bash
# Upload structured data to S3
aws s3 cp ./data/structured/ s3://datalake-comparison-study-<your-id>/structured/ --recursive

# Upload unstructured data to S3
aws s3 cp ./data/unstructured/ s3://datalake-comparison-study-<your-id>/unstructured/ --recursive
```

```sql
-- Create Athena database and external table (schema-on-read)
CREATE DATABASE IF NOT EXISTS comparison_study;

CREATE EXTERNAL TABLE comparison_study.taxi_trips (
    vendor_id           INT,
    pickup_datetime     TIMESTAMP,
    dropoff_datetime    TIMESTAMP,
    passenger_count     INT,
    trip_distance       DOUBLE,
    pickup_longitude    DOUBLE,
    pickup_latitude     DOUBLE,
    dropoff_longitude   DOUBLE,
    dropoff_latitude    DOUBLE,
    fare_amount         DOUBLE,
    tip_amount          DOUBLE,
    total_amount        DOUBLE
)
STORED AS PARQUET
LOCATION 's3://datalake-comparison-study-<your-id>/structured/';
```

### Step 7: Load Data into Data Warehouse (Redshift)

```sql
-- Create Redshift table (schema-on-write — define schema BEFORE loading)
CREATE TABLE taxi_trips (
    vendor_id           INTEGER        NOT NULL,
    pickup_datetime     TIMESTAMP      NOT NULL,
    dropoff_datetime    TIMESTAMP      NOT NULL,
    passenger_count     INTEGER,
    trip_distance       DECIMAL(10,2),
    pickup_longitude    DECIMAL(12,6),
    pickup_latitude     DECIMAL(12,6),
    dropoff_longitude   DECIMAL(12,6),
    dropoff_latitude    DECIMAL(12,6),
    fare_amount         DECIMAL(10,2),
    tip_amount          DECIMAL(10,2),
    total_amount        DECIMAL(10,2)
)
DISTSTYLE KEY
DISTKEY (pickup_datetime)
SORTKEY (pickup_datetime);

-- Load data from S3 into Redshift using COPY command
COPY taxi_trips
FROM 's3://datalake-comparison-study-<your-id>/structured/'
IAM_ROLE 'arn:aws:iam::<account-id>:role/RedshiftS3ReadRole'
FORMAT AS PARQUET;
```

---

## Phase 4: Run Sample Queries and Benchmark (Week 4)

### Step 8: Run Queries on Structured Data

Run identical queries on **both** platforms and record execution time, data scanned, and cost.

#### Query 1 — Simple Aggregation
```sql
-- Total trips and average fare per vendor
SELECT
    vendor_id,
    COUNT(*)          AS total_trips,
    AVG(fare_amount)  AS avg_fare,
    SUM(total_amount) AS total_revenue
FROM taxi_trips
GROUP BY vendor_id;
```

#### Query 2 — Time-Based Analysis
```sql
-- Hourly trip distribution
SELECT
    EXTRACT(HOUR FROM pickup_datetime)  AS pickup_hour,
    COUNT(*)                            AS trip_count,
    AVG(trip_distance)                  AS avg_distance,
    AVG(total_amount)                   AS avg_amount
FROM taxi_trips
GROUP BY EXTRACT(HOUR FROM pickup_datetime)
ORDER BY pickup_hour;
```

#### Query 3 — Complex Join (requires a second table)
```sql
-- Revenue analysis with zone lookup
SELECT
    z.zone_name,
    COUNT(t.vendor_id)   AS total_trips,
    SUM(t.total_amount)  AS total_revenue,
    AVG(t.tip_amount)    AS avg_tip
FROM taxi_trips t
JOIN zone_lookup z ON t.pickup_zone_id = z.zone_id
GROUP BY z.zone_name
ORDER BY total_revenue DESC
LIMIT 20;
```

#### Query 4 — Window Function
```sql
-- Running total of revenue per day
SELECT
    DATE(pickup_datetime) AS trip_date,
    SUM(total_amount)     AS daily_revenue,
    SUM(SUM(total_amount)) OVER (ORDER BY DATE(pickup_datetime)) AS running_total
FROM taxi_trips
GROUP BY DATE(pickup_datetime)
ORDER BY trip_date;
```

### Step 9: Run Queries on Unstructured Data (Data Lake Only)

```sql
-- Query JSON server logs stored in S3 via Athena
CREATE EXTERNAL TABLE comparison_study.server_logs (
    timestamp       STRING,
    level           STRING,
    message         STRING,
    request_id      STRING,
    user_agent      STRING,
    response_code   INT,
    response_time   DOUBLE
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://datalake-comparison-study-<your-id>/unstructured/logs/';

-- Analyze error rates
SELECT
    level,
    COUNT(*)                       AS event_count,
    AVG(response_time)             AS avg_response_time,
    APPROX_PERCENTILE(response_time, 0.95) AS p95_response_time
FROM comparison_study.server_logs
WHERE level IN ('ERROR', 'WARN')
GROUP BY level;

-- This query CANNOT easily run on Redshift without first
-- transforming the JSON into a relational schema (ETL overhead).
```

### Step 10: Record Benchmark Results

Create a benchmarking table:

| Query   | Platform       | Execution Time | Data Scanned | Cost        | Notes                  |
|---------|---------------|----------------|--------------|-------------|------------------------|
| Q1      | Athena (Lake) | _____ sec      | _____ GB     | $_____ /run | Serverless, pay-per-query |
| Q1      | Redshift (WH) | _____ sec      | N/A          | $_____ /hr  | Cluster always running |
| Q2      | Athena (Lake) | _____ sec      | _____ GB     | $_____ /run |                        |
| Q2      | Redshift (WH) | _____ sec      | N/A          | $_____ /hr  |                        |
| Q3      | Athena (Lake) | _____ sec      | _____ GB     | $_____ /run |                        |
| Q3      | Redshift (WH) | _____ sec      | N/A          | $_____ /hr  |                        |
| Q4      | Athena (Lake) | _____ sec      | _____ GB     | $_____ /run |                        |
| Q4      | Redshift (WH) | _____ sec      | N/A          | $_____ /hr  |                        |
| Logs    | Athena (Lake) | _____ sec      | _____ GB     | $_____ /run | Unstructured — Lake only |

---

## Phase 5: Cost Analysis (Week 5)

### Step 11: Calculate and Compare Costs

#### AWS S3 + Athena (Data Lake) Pricing Model
```
Storage:
  S3 Standard            = $0.023 / GB / month
  S3 Infrequent Access   = $0.0125 / GB / month

Compute:
  Athena                 = $5.00 / TB scanned per query
  (Parquet format reduces data scanned by ~80%)

Example (1 TB dataset, 100 queries/month):
  Storage:  1,000 GB x $0.023        = $23.00 / month
  Queries:  100 x 0.2 TB x $5.00     = $100.00 / month (with Parquet)
  ─────────────────────────────────────
  Total:                              = $123.00 / month
```

#### AWS Redshift (Data Warehouse) Pricing Model
```
On-Demand:
  dc2.large (2 nodes)   = $0.25 / node / hour x 2 = $0.50 / hour
  Monthly (24/7):         $0.50 x 730 hours        = $365.00 / month

Reserved Instance (1-year):
  dc2.large (2 nodes)   = ~$0.16 / node / hour x 2 = $0.32 / hour
  Monthly:                $0.32 x 730 hours        = $233.60 / month

Redshift Serverless:
  RPU pricing            = $0.375 / RPU-hour
  (8 RPU base):           $3.00 / hour when active

Example (1 TB dataset, 100 queries/month):
  On-Demand cluster:                  = $365.00 / month
  Reserved:                           = $233.60 / month
  ─────────────────────────────────────
  Includes unlimited queries while cluster runs
```

#### Cost Comparison Summary

| Scenario                | Data Lake (S3+Athena) | Warehouse (Redshift) | Winner     |
|-------------------------|-----------------------|----------------------|------------|
| Low query volume (<50)  | ~$73                  | ~$365                | Data Lake  |
| Medium volume (100-500) | $123 - $523           | ~$365                | Depends    |
| High volume (1000+)     | $1,023+               | ~$365                | Warehouse  |
| Unstructured data       | Supported natively    | Requires ETL         | Data Lake  |
| Ad-hoc exploration      | Pay per query         | Always-on cost       | Data Lake  |
| Predictable BI reports  | Variable cost         | Fixed cost           | Warehouse  |

### Step 12: Build Cost Projection Model

Use the provided Python script (`cost_analysis/cost_projection.py`) to generate projections.

---

## Phase 6: Visualization and Reporting (Week 6)

### Step 13: Create Visual Charts

Generate the following charts (use `visualizations/generate_charts.py`):

1. **Bar Chart**: Query execution time comparison (Athena vs Redshift)
2. **Line Chart**: Cost scaling by query volume (monthly cost vs queries/month)
3. **Radar Chart**: Multi-dimensional comparison (cost, speed, flexibility, scalability, ease of use)
4. **Stacked Bar Chart**: Cost breakdown (storage vs compute for each platform)
5. **Pie Charts**: Use case suitability distribution

### Step 14: Write the Comparative Report

#### Report Structure

```
1. Executive Summary
   - Purpose of study
   - Key findings (3-4 bullet points)
   - Recommendation

2. Introduction
   - Background on big data storage
   - Why this comparison matters
   - Scope and methodology

3. Conceptual Comparison
   - Data Lake definition and architecture
   - Data Warehouse definition and architecture
   - Key differences (table from Step 2)

4. Platform Setup and Configuration
   - AWS S3 + Athena setup
   - AWS Redshift setup
   - Dataset description

5. Performance Benchmarks
   - Query results and execution times
   - Charts and graphs
   - Analysis of performance differences

6. Cost Analysis
   - Pricing models for each platform
   - Cost projections at different scales
   - Break-even analysis

7. Real-World Application Scenario
   - Scenario: E-commerce analytics platform
   - When to use a Data Lake
   - When to use a Data Warehouse
   - Hybrid approach (Lakehouse architecture)

8. Conclusion and Recommendations
   - Summary of findings
   - Decision framework
   - Future trends (Lakehouse, serverless)

9. References
```

### Step 15: Design a Real-World Application Scenario

#### Scenario: E-Commerce Analytics Platform

```
Company: "ShopStream" — an online retail platform

Data Sources:
├── Structured Data (Warehouse candidates)
│   ├── Order transactions      (10M rows/month)
│   ├── Customer profiles        (5M records)
│   ├── Product catalog          (500K products)
│   └── Inventory levels         (real-time)
│
├── Semi-Structured Data (Lake candidates)
│   ├── Clickstream JSON logs    (50GB/day)
│   ├── API response logs        (20GB/day)
│   └── Shopping cart events     (JSON, 10GB/day)
│
└── Unstructured Data (Lake only)
    ├── Product images           (2TB total)
    ├── Customer reviews (text)  (5GB/month)
    └── Support chat transcripts (3GB/month)

Recommendation:
┌─────────────────────────────────────────────────────┐
│  HYBRID ARCHITECTURE (Modern Lakehouse)             │
│                                                     │
│  S3 Data Lake ──► AWS Glue ETL ──► Redshift DW     │
│  (raw storage)    (transform)      (BI reporting)   │
│       │                                   │         │
│       ▼                                   ▼         │
│  Athena (ad-hoc)               Dashboards (Tableau) │
│  ML/AI (SageMaker)            KPI Reports (weekly)  │
└─────────────────────────────────────────────────────┘
```

---

## Phase 7: Final Assembly and Review (Week 7)

### Step 16: Compile Deliverables Checklist

- [ ] Comparative report (15-20 pages)
- [ ] Performance benchmark results table
- [ ] Cost analysis with projections
- [ ] Visual charts (minimum 5)
- [ ] SQL query scripts for both platforms
- [ ] Sample data generation scripts
- [ ] Real-world scenario write-up
- [ ] Architecture diagrams
- [ ] Slide deck / presentation (optional)

### Step 17: Review and Finalize

1. Proofread the report for accuracy and consistency
2. Verify all numbers in cost analysis
3. Ensure charts match the data tables
4. Get peer review if possible
5. Format according to submission guidelines

---

## Quick Reference: Key Takeaways

| When to choose...     | Data Lake                          | Data Warehouse                    |
|----------------------|------------------------------------|-----------------------------------|
| **Data format**      | Mixed / unknown formats            | Known, structured formats         |
| **Users**            | Data scientists, ML engineers      | Business analysts, BI teams       |
| **Query pattern**    | Exploratory, ad-hoc                | Repetitive, dashboard-driven      |
| **Budget**           | Variable, pay-per-use              | Predictable, always-on            |
| **Scale**            | Petabyte+ raw storage              | Terabyte-scale curated data       |
| **Speed priority**   | Flexibility over speed             | Speed over flexibility            |
| **Modern approach**  | Use **Lakehouse** for the best of both worlds                  |
