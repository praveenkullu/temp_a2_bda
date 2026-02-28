"""
Sample Data Generator for Data Lake vs Data Warehouse Comparison Study

Generates:
1. Structured data: Simulated taxi trip records (CSV/Parquet)
2. Unstructured data: Simulated server log entries (JSON)
3. Zone lookup reference data (CSV)

Usage:
    pip install pandas pyarrow faker
    python generate_sample_data.py
"""

import csv
import json
import os
import random
from datetime import datetime, timedelta

try:
    import pandas as pd

    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False
    print("Warning: pandas not installed. CSV output only (no Parquet).")
    print("Install with: pip install pandas pyarrow")


# ─── Configuration ───────────────────────────────────────────────

NUM_TAXI_RECORDS = 100_000  # Number of taxi trip records
NUM_LOG_RECORDS = 50_000  # Number of server log entries
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
SEED = 42

random.seed(SEED)


# ─── Zone Lookup Data ────────────────────────────────────────────

ZONES = [
    (1, "Manhattan", "Upper East Side", "Yellow Zone"),
    (2, "Manhattan", "Midtown Center", "Yellow Zone"),
    (3, "Manhattan", "Financial District", "Yellow Zone"),
    (4, "Manhattan", "Chelsea", "Yellow Zone"),
    (5, "Manhattan", "East Village", "Yellow Zone"),
    (6, "Brooklyn", "Williamsburg", "Boro Zone"),
    (7, "Brooklyn", "Downtown Brooklyn", "Boro Zone"),
    (8, "Brooklyn", "Park Slope", "Boro Zone"),
    (9, "Queens", "Astoria", "Boro Zone"),
    (10, "Queens", "Long Island City", "Boro Zone"),
    (11, "Queens", "JFK Airport", "Airports"),
    (12, "Queens", "LaGuardia Airport", "Airports"),
    (13, "Bronx", "South Bronx", "Boro Zone"),
    (14, "Bronx", "Fordham", "Boro Zone"),
    (15, "Staten Island", "St. George", "Boro Zone"),
]


def generate_zone_lookup():
    """Generate zone lookup CSV file."""
    os.makedirs(os.path.join(OUTPUT_DIR, "structured", "zones"), exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, "structured", "zones", "zones.csv")

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["zone_id", "borough", "zone_name", "service_zone"])
        for zone in ZONES:
            writer.writerow(zone)

    print(f"Generated zone lookup: {filepath} ({len(ZONES)} zones)")
    return filepath


# ─── Taxi Trip Data (Structured) ─────────────────────────────────


def generate_taxi_trips():
    """Generate simulated taxi trip records."""
    os.makedirs(os.path.join(OUTPUT_DIR, "structured", "taxi"), exist_ok=True)

    records = []
    base_date = datetime(2023, 1, 1, 0, 0, 0)

    for i in range(NUM_TAXI_RECORDS):
        # Random pickup time within January 2023
        pickup = base_date + timedelta(
            days=random.randint(0, 30),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59),
        )

        # Trip duration 5-60 minutes
        duration_minutes = random.uniform(5, 60)
        dropoff = pickup + timedelta(minutes=duration_minutes)

        distance = round(random.uniform(0.5, 25.0), 2)
        base_fare = round(2.50 + (distance * random.uniform(1.5, 3.0)), 2)
        tip = round(base_fare * random.uniform(0, 0.30), 2)
        total = round(base_fare + tip + random.uniform(0.5, 3.0), 2)

        pickup_zone = random.choice(ZONES)
        dropoff_zone = random.choice(ZONES)

        record = {
            "vendor_id": random.choice([1, 2]),
            "pickup_datetime": pickup.strftime("%Y-%m-%d %H:%M:%S"),
            "dropoff_datetime": dropoff.strftime("%Y-%m-%d %H:%M:%S"),
            "passenger_count": random.randint(1, 6),
            "trip_distance": distance,
            "pickup_longitude": round(-73.9 + random.uniform(-0.2, 0.2), 6),
            "pickup_latitude": round(40.7 + random.uniform(-0.1, 0.2), 6),
            "dropoff_longitude": round(-73.9 + random.uniform(-0.2, 0.2), 6),
            "dropoff_latitude": round(40.7 + random.uniform(-0.1, 0.2), 6),
            "fare_amount": base_fare,
            "tip_amount": tip,
            "total_amount": total,
            "payment_type": random.choice([1, 2, 3, 4]),
            "pickup_zone_id": pickup_zone[0],
            "dropoff_zone_id": dropoff_zone[0],
        }
        records.append(record)

    # Write CSV
    csv_path = os.path.join(OUTPUT_DIR, "structured", "taxi", "taxi_trips.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    print(f"Generated taxi trips CSV: {csv_path} ({NUM_TAXI_RECORDS:,} records)")

    # Write Parquet if pandas is available
    if HAS_PANDAS:
        parquet_path = os.path.join(
            OUTPUT_DIR, "structured", "taxi", "taxi_trips.parquet"
        )
        df = pd.DataFrame(records)
        df["pickup_datetime"] = pd.to_datetime(df["pickup_datetime"])
        df["dropoff_datetime"] = pd.to_datetime(df["dropoff_datetime"])
        df.to_parquet(parquet_path, engine="pyarrow", index=False)
        print(f"Generated taxi trips Parquet: {parquet_path}")

    return records


# ─── Server Logs (Unstructured / Semi-Structured) ────────────────

LOG_LEVELS = ["INFO", "DEBUG", "WARN", "ERROR"]
LOG_LEVEL_WEIGHTS = [0.60, 0.15, 0.15, 0.10]

ENDPOINTS = [
    "/api/v1/products",
    "/api/v1/orders",
    "/api/v1/users",
    "/api/v1/cart",
    "/api/v1/checkout",
    "/api/v1/search",
    "/api/v1/recommendations",
    "/api/v1/inventory",
    "/health",
    "/metrics",
]

HTTP_METHODS = ["GET", "POST", "PUT", "DELETE"]
HTTP_METHOD_WEIGHTS = [0.55, 0.25, 0.10, 0.10]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/605.1",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0) Mobile/15E148",
    "ShopStream-Android/3.2.1",
    "ShopStream-iOS/3.2.0",
    "python-requests/2.31.0",
    "curl/8.4.0",
]

ERROR_MESSAGES = [
    "Connection timeout to database",
    "Rate limit exceeded for user",
    "Invalid authentication token",
    "Resource not found",
    "Internal server error: null pointer",
    "Payment gateway timeout",
    "Cache miss: redis connection refused",
    "Request payload too large",
]

INFO_MESSAGES = [
    "Request processed successfully",
    "Cache hit",
    "User authenticated",
    "Order created",
    "Search query executed",
    "Inventory updated",
    "Session started",
    "Recommendation served",
]


def generate_server_logs():
    """Generate simulated server log entries as JSON lines."""
    os.makedirs(os.path.join(OUTPUT_DIR, "unstructured", "logs"), exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, "unstructured", "logs", "server_logs.jsonl")

    base_date = datetime(2023, 1, 1, 0, 0, 0)

    with open(filepath, "w") as f:
        for i in range(NUM_LOG_RECORDS):
            timestamp = base_date + timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59),
                seconds=random.randint(0, 59),
                milliseconds=random.randint(0, 999),
            )

            level = random.choices(LOG_LEVELS, weights=LOG_LEVEL_WEIGHTS, k=1)[0]
            method = random.choices(
                HTTP_METHODS, weights=HTTP_METHOD_WEIGHTS, k=1
            )[0]
            endpoint = random.choice(ENDPOINTS)

            # Response codes based on log level
            if level == "ERROR":
                response_code = random.choice([500, 502, 503, 504])
                message = random.choice(ERROR_MESSAGES)
                response_time = round(random.uniform(1000, 30000), 2)
            elif level == "WARN":
                response_code = random.choice([400, 401, 403, 404, 429])
                message = random.choice(ERROR_MESSAGES[:4])
                response_time = round(random.uniform(500, 5000), 2)
            else:
                response_code = 200
                message = random.choice(INFO_MESSAGES)
                response_time = round(random.uniform(5, 500), 2)

            log_entry = {
                "log_timestamp": timestamp.isoformat() + "Z",
                "level": level,
                "message": message,
                "request_id": f"req-{random.randint(100000, 999999)}",
                "user_agent": random.choice(USER_AGENTS),
                "ip_address": f"{random.randint(10,200)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}",
                "endpoint": endpoint,
                "http_method": method,
                "response_code": response_code,
                "response_time": response_time,
                "payload_size": random.randint(100, 50000),
            }

            f.write(json.dumps(log_entry) + "\n")

    print(f"Generated server logs: {filepath} ({NUM_LOG_RECORDS:,} entries)")
    return filepath


# ─── Main ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("Data Lake vs Data Warehouse — Sample Data Generator")
    print("=" * 60)
    print()

    generate_zone_lookup()
    generate_taxi_trips()
    generate_server_logs()

    print()
    print("Done! Data generated in:", os.path.abspath(OUTPUT_DIR))
    print()
    print("Directory structure:")
    print("  data/")
    print("  ├── structured/")
    print("  │   ├── taxi/")
    print("  │   │   ├── taxi_trips.csv")
    print("  │   │   └── taxi_trips.parquet  (if pandas installed)")
    print("  │   └── zones/")
    print("  │       └── zones.csv")
    print("  └── unstructured/")
    print("      └── logs/")
    print("          └── server_logs.jsonl")
