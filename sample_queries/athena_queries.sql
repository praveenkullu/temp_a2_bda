-- ============================================================
-- Data Lake Queries (AWS S3 + Athena)
-- Platform: Amazon Athena (Serverless, queries data in S3)
-- ============================================================

-- =======================
-- SETUP: Create Database and Tables
-- =======================

CREATE DATABASE IF NOT EXISTS comparison_study;

-- External table for structured Parquet data in S3
CREATE EXTERNAL TABLE IF NOT EXISTS comparison_study.taxi_trips (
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
    total_amount        DOUBLE,
    payment_type        INT,
    pickup_zone_id      INT,
    dropoff_zone_id     INT
)
STORED AS PARQUET
LOCATION 's3://YOUR-BUCKET/structured/taxi/';

-- External table for zone lookup
CREATE EXTERNAL TABLE IF NOT EXISTS comparison_study.zone_lookup (
    zone_id     INT,
    borough     STRING,
    zone_name   STRING,
    service_zone STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION 's3://YOUR-BUCKET/structured/zones/';

-- External table for unstructured JSON server logs
CREATE EXTERNAL TABLE IF NOT EXISTS comparison_study.server_logs (
    log_timestamp   STRING,
    level           STRING,
    message         STRING,
    request_id      STRING,
    user_agent      STRING,
    ip_address      STRING,
    endpoint        STRING,
    http_method     STRING,
    response_code   INT,
    response_time   DOUBLE,
    payload_size    INT
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://YOUR-BUCKET/unstructured/logs/';


-- =======================
-- QUERY 1: Simple Aggregation
-- =======================
-- Purpose: Total trips and average fare per vendor
-- Metric: Execution time, data scanned, cost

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
-- Purpose: Revenue analysis by pickup zone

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
-- QUERY 5: Unstructured Data — Server Log Analysis
-- =======================
-- Purpose: Analyze error rates and response times from JSON logs
-- NOTE: This is a Data Lake advantage — directly querying raw JSON in S3

SELECT
    level,
    endpoint,
    COUNT(*)                                    AS event_count,
    AVG(response_time)                          AS avg_response_time_ms,
    APPROX_PERCENTILE(response_time, 0.50)      AS p50_response_time,
    APPROX_PERCENTILE(response_time, 0.95)      AS p95_response_time,
    APPROX_PERCENTILE(response_time, 0.99)      AS p99_response_time,
    SUM(CASE WHEN response_code >= 500 THEN 1 ELSE 0 END) AS server_errors
FROM comparison_study.server_logs
GROUP BY level, endpoint
ORDER BY event_count DESC;


-- =======================
-- QUERY 6: Unstructured Data — Time-Series Error Pattern
-- =======================
-- Purpose: Detect error spikes over time

SELECT
    DATE(CAST(log_timestamp AS TIMESTAMP))  AS log_date,
    EXTRACT(HOUR FROM CAST(log_timestamp AS TIMESTAMP)) AS log_hour,
    level,
    COUNT(*)                                AS event_count,
    AVG(response_time)                      AS avg_response_time
FROM comparison_study.server_logs
WHERE level IN ('ERROR', 'WARN')
GROUP BY
    DATE(CAST(log_timestamp AS TIMESTAMP)),
    EXTRACT(HOUR FROM CAST(log_timestamp AS TIMESTAMP)),
    level
ORDER BY log_date, log_hour;
