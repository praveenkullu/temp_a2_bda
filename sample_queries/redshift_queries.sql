-- ============================================================
-- Data Warehouse Queries (AWS Redshift)
-- Platform: Amazon Redshift (Managed columnar data warehouse)
-- ============================================================

-- =======================
-- SETUP: Create Schema and Tables
-- =======================

CREATE SCHEMA IF NOT EXISTS comparison_study;

-- Create table with distribution and sort keys for optimal performance
CREATE TABLE IF NOT EXISTS comparison_study.taxi_trips (
    vendor_id           INTEGER         NOT NULL ENCODE az64,
    pickup_datetime     TIMESTAMP       NOT NULL ENCODE az64,
    dropoff_datetime    TIMESTAMP       NOT NULL ENCODE az64,
    passenger_count     INTEGER         ENCODE az64,
    trip_distance       DECIMAL(10,2)   ENCODE az64,
    pickup_longitude    DECIMAL(12,6)   ENCODE az64,
    pickup_latitude     DECIMAL(12,6)   ENCODE az64,
    dropoff_longitude   DECIMAL(12,6)   ENCODE az64,
    dropoff_latitude    DECIMAL(12,6)   ENCODE az64,
    fare_amount         DECIMAL(10,2)   ENCODE az64,
    tip_amount          DECIMAL(10,2)   ENCODE az64,
    total_amount        DECIMAL(10,2)   ENCODE az64,
    payment_type        INTEGER         ENCODE az64,
    pickup_zone_id      INTEGER         ENCODE az64,
    dropoff_zone_id     INTEGER         ENCODE az64
)
DISTSTYLE KEY
DISTKEY (pickup_zone_id)
COMPOUND SORTKEY (pickup_datetime, vendor_id);

-- Zone lookup dimension table (distributed to ALL nodes for fast joins)
CREATE TABLE IF NOT EXISTS comparison_study.zone_lookup (
    zone_id         INTEGER     PRIMARY KEY ENCODE az64,
    borough         VARCHAR(50) ENCODE lzo,
    zone_name       VARCHAR(100) ENCODE lzo,
    service_zone    VARCHAR(50) ENCODE lzo
)
DISTSTYLE ALL
SORTKEY (zone_id);

-- Load data from S3 using COPY command
COPY comparison_study.taxi_trips
FROM 's3://YOUR-BUCKET/structured/taxi/'
IAM_ROLE 'arn:aws:iam::YOUR-ACCOUNT-ID:role/RedshiftS3ReadRole'
FORMAT AS PARQUET;

COPY comparison_study.zone_lookup
FROM 's3://YOUR-BUCKET/structured/zones/zones.csv'
IAM_ROLE 'arn:aws:iam::YOUR-ACCOUNT-ID:role/RedshiftS3ReadRole'
CSV
IGNOREHEADER 1;

-- Analyze tables for query optimizer
ANALYZE comparison_study.taxi_trips;
ANALYZE comparison_study.zone_lookup;


-- =======================
-- QUERY 1: Simple Aggregation
-- =======================
-- Purpose: Total trips and average fare per vendor
-- Metric: Execution time (compare with Athena Q1)

SELECT
    vendor_id,
    COUNT(*)            AS total_trips,
    AVG(fare_amount)    AS avg_fare,
    AVG(tip_amount)     AS avg_tip,
    SUM(total_amount)   AS total_revenue,
    AVG(trip_distance)  AS avg_distance
FROM comparison_study.taxi_trips
GROUP BY vendor_id
ORDER BY total_revenue DESC;


-- =======================
-- QUERY 2: Time-Based Analysis
-- =======================
-- Purpose: Hourly distribution of trips and revenue

SELECT
    EXTRACT(HOUR FROM pickup_datetime)  AS pickup_hour,
    COUNT(*)                            AS trip_count,
    AVG(trip_distance)                  AS avg_distance,
    AVG(total_amount)                   AS avg_amount,
    SUM(total_amount)                   AS hourly_revenue
FROM comparison_study.taxi_trips
GROUP BY EXTRACT(HOUR FROM pickup_datetime)
ORDER BY pickup_hour;


-- =======================
-- QUERY 3: Complex Join
-- =======================
-- Purpose: Revenue analysis by pickup zone (leverages DISTKEY + DISTSTYLE ALL)

SELECT
    z.borough,
    z.zone_name,
    COUNT(*)                AS total_trips,
    SUM(t.total_amount)     AS total_revenue,
    AVG(t.fare_amount)      AS avg_fare,
    AVG(t.tip_amount)       AS avg_tip,
    AVG(t.trip_distance)    AS avg_distance
FROM comparison_study.taxi_trips t
JOIN comparison_study.zone_lookup z
    ON t.pickup_zone_id = z.zone_id
GROUP BY z.borough, z.zone_name
ORDER BY total_revenue DESC
LIMIT 20;


-- =======================
-- QUERY 4: Window Function
-- =======================
-- Purpose: Running total of daily revenue

SELECT
    DATE(pickup_datetime)       AS trip_date,
    COUNT(*)                    AS daily_trips,
    SUM(total_amount)           AS daily_revenue,
    SUM(SUM(total_amount)) OVER (
        ORDER BY DATE(pickup_datetime)
    )                           AS running_total_revenue,
    AVG(SUM(total_amount)) OVER (
        ORDER BY DATE(pickup_datetime)
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    )                           AS seven_day_moving_avg
FROM comparison_study.taxi_trips
GROUP BY DATE(pickup_datetime)
ORDER BY trip_date;


-- =======================
-- QUERY 5: Redshift-Specific Optimization — EXPLAIN Plan
-- =======================
-- Purpose: Show how Redshift uses distribution keys and sort keys

EXPLAIN
SELECT
    z.zone_name,
    COUNT(*)            AS total_trips,
    SUM(t.total_amount) AS total_revenue
FROM comparison_study.taxi_trips t
JOIN comparison_study.zone_lookup z
    ON t.pickup_zone_id = z.zone_id
WHERE t.pickup_datetime >= '2023-01-01'
  AND t.pickup_datetime <  '2023-02-01'
GROUP BY z.zone_name
ORDER BY total_revenue DESC;


-- =======================
-- QUERY 6: Materialized View (Warehouse advantage)
-- =======================
-- Purpose: Pre-computed summary for fast dashboard queries

CREATE MATERIALIZED VIEW comparison_study.daily_revenue_summary AS
SELECT
    DATE(pickup_datetime)   AS trip_date,
    vendor_id,
    COUNT(*)                AS trip_count,
    SUM(fare_amount)        AS total_fares,
    SUM(tip_amount)         AS total_tips,
    SUM(total_amount)       AS total_revenue,
    AVG(trip_distance)      AS avg_distance
FROM comparison_study.taxi_trips
GROUP BY DATE(pickup_datetime), vendor_id;

-- Query the materialized view (near-instant)
SELECT * FROM comparison_study.daily_revenue_summary
WHERE trip_date = '2023-01-15'
ORDER BY total_revenue DESC;

-- Refresh when new data arrives
REFRESH MATERIALIZED VIEW comparison_study.daily_revenue_summary;


-- =======================
-- NOTE ON UNSTRUCTURED DATA
-- =======================
-- Redshift CANNOT natively query raw JSON files in S3 the way Athena can.
-- To analyze unstructured data in Redshift, you must first:
--   1. Run an ETL pipeline (e.g., AWS Glue) to parse and flatten JSON
--   2. Load the transformed data into a Redshift table
--   3. Then query it as structured data
--
-- This is a key disadvantage compared to the Data Lake approach,
-- where Athena can query raw JSON directly using SerDe libraries.
--
-- Redshift Spectrum (add-on) can query S3 data but adds complexity
-- and cost, essentially turning Redshift into a hybrid solution.
