"""
Cost Projection Model: Data Lake (S3 + Athena) vs Data Warehouse (Redshift)

Computes monthly costs for both platforms across varying data sizes
and query volumes, then outputs comparison tables and CSV for charting.

Usage:
    pip install tabulate
    python cost_projection.py
"""

import csv
import os

try:
    from tabulate import tabulate

    HAS_TABULATE = True
except ImportError:
    HAS_TABULATE = False


# ─── Pricing Constants (AWS us-east-1, as of 2024) ───────────────

# S3 Storage
S3_STANDARD_PER_GB_MONTH = 0.023  # $/GB/month
S3_IA_PER_GB_MONTH = 0.0125  # $/GB/month (Infrequent Access)

# Athena
ATHENA_PER_TB_SCANNED = 5.00  # $/TB scanned
PARQUET_COMPRESSION_RATIO = 0.20  # Parquet scans ~20% of raw CSV size

# Redshift On-Demand
REDSHIFT_DC2_LARGE_PER_HOUR = 0.25  # $/node/hour
REDSHIFT_HOURS_PER_MONTH = 730  # ~24 * 30.4

# Redshift Reserved (1-year, no upfront)
REDSHIFT_RESERVED_PER_HOUR = 0.16  # $/node/hour

# Redshift Serverless
REDSHIFT_SERVERLESS_RPU_PER_HOUR = 0.375  # $/RPU-hour
REDSHIFT_SERVERLESS_BASE_RPUS = 8


# ─── Cost Calculation Functions ──────────────────────────────────


def data_lake_monthly_cost(
    data_size_gb,
    queries_per_month,
    avg_data_scanned_per_query_gb=None,
    use_parquet=True,
    storage_class="standard",
):
    """
    Calculate monthly cost for AWS S3 + Athena.

    Args:
        data_size_gb: Total data stored in S3 (GB)
        queries_per_month: Number of Athena queries per month
        avg_data_scanned_per_query_gb: Average GB scanned per query
            (if None, defaults to full table scan with compression)
        use_parquet: Whether data is stored as Parquet (reduces scan)
        storage_class: 's3_standard' or 's3_ia'
    """
    # Storage cost
    if storage_class == "ia":
        storage_cost = data_size_gb * S3_IA_PER_GB_MONTH
    else:
        storage_cost = data_size_gb * S3_STANDARD_PER_GB_MONTH

    # Query cost
    if avg_data_scanned_per_query_gb is None:
        if use_parquet:
            avg_data_scanned_per_query_gb = data_size_gb * PARQUET_COMPRESSION_RATIO
        else:
            avg_data_scanned_per_query_gb = data_size_gb

    total_scanned_tb = (avg_data_scanned_per_query_gb * queries_per_month) / 1024
    query_cost = total_scanned_tb * ATHENA_PER_TB_SCANNED

    return {
        "storage_cost": round(storage_cost, 2),
        "query_cost": round(query_cost, 2),
        "total_cost": round(storage_cost + query_cost, 2),
    }


def redshift_monthly_cost(
    num_nodes=2,
    pricing="on_demand",
    hours_per_month=None,
):
    """
    Calculate monthly cost for AWS Redshift.

    Args:
        num_nodes: Number of dc2.large nodes
        pricing: 'on_demand', 'reserved', or 'serverless'
        hours_per_month: Active hours (for serverless only; None = 24/7)
    """
    if hours_per_month is None:
        hours_per_month = REDSHIFT_HOURS_PER_MONTH

    if pricing == "on_demand":
        hourly = REDSHIFT_DC2_LARGE_PER_HOUR * num_nodes
        total = hourly * hours_per_month
    elif pricing == "reserved":
        hourly = REDSHIFT_RESERVED_PER_HOUR * num_nodes
        total = hourly * hours_per_month
    elif pricing == "serverless":
        hourly = REDSHIFT_SERVERLESS_RPU_PER_HOUR * REDSHIFT_SERVERLESS_BASE_RPUS
        total = hourly * hours_per_month
    else:
        raise ValueError(f"Unknown pricing model: {pricing}")

    return {
        "hourly_cost": round(hourly, 2),
        "total_cost": round(total, 2),
        "pricing_model": pricing,
    }


# ─── Scenario Comparison ─────────────────────────────────────────


def run_comparison():
    """Run cost comparisons across multiple scenarios."""

    print("=" * 70)
    print("COST PROJECTION: Data Lake (S3+Athena) vs Data Warehouse (Redshift)")
    print("=" * 70)

    # Scenario 1: Varying query volumes with 1 TB data
    print("\n--- Scenario 1: 1 TB Dataset, Varying Query Volume ---\n")

    data_size_gb = 1000  # 1 TB
    query_volumes = [10, 50, 100, 250, 500, 1000, 2000]

    rows = []
    csv_rows = []
    redshift_od = redshift_monthly_cost(num_nodes=2, pricing="on_demand")
    redshift_ri = redshift_monthly_cost(num_nodes=2, pricing="reserved")

    for q in query_volumes:
        lake = data_lake_monthly_cost(data_size_gb, q, use_parquet=True)
        winner = (
            "Data Lake"
            if lake["total_cost"] < redshift_od["total_cost"]
            else "Redshift"
        )
        rows.append(
            [
                q,
                f"${lake['storage_cost']:,.2f}",
                f"${lake['query_cost']:,.2f}",
                f"${lake['total_cost']:,.2f}",
                f"${redshift_od['total_cost']:,.2f}",
                f"${redshift_ri['total_cost']:,.2f}",
                winner,
            ]
        )
        csv_rows.append(
            {
                "queries_per_month": q,
                "data_size_gb": data_size_gb,
                "lake_storage": lake["storage_cost"],
                "lake_query": lake["query_cost"],
                "lake_total": lake["total_cost"],
                "redshift_on_demand": redshift_od["total_cost"],
                "redshift_reserved": redshift_ri["total_cost"],
                "winner": winner,
            }
        )

    headers = [
        "Queries/Mo",
        "Lake Storage",
        "Lake Query",
        "Lake Total",
        "Redshift OD",
        "Redshift RI",
        "Winner",
    ]

    if HAS_TABULATE:
        print(tabulate(rows, headers=headers, tablefmt="grid"))
    else:
        print(f"{'  '.join(f'{h:<14}' for h in headers)}")
        print("-" * (14 * len(headers)))
        for row in rows:
            print(f"{'  '.join(f'{str(v):<14}' for v in row)}")

    # Scenario 2: Varying data sizes with 100 queries/month
    print("\n\n--- Scenario 2: 100 Queries/Month, Varying Data Size ---\n")

    data_sizes = [100, 500, 1000, 5000, 10000]
    queries = 100

    rows2 = []
    for size in data_sizes:
        lake = data_lake_monthly_cost(size, queries, use_parquet=True)
        # Scale Redshift nodes with data size
        nodes = max(2, size // 1000 * 2)
        rshift = redshift_monthly_cost(num_nodes=nodes, pricing="on_demand")
        winner = (
            "Data Lake" if lake["total_cost"] < rshift["total_cost"] else "Redshift"
        )
        rows2.append(
            [
                f"{size:,} GB",
                f"{nodes} nodes",
                f"${lake['total_cost']:,.2f}",
                f"${rshift['total_cost']:,.2f}",
                winner,
            ]
        )
        csv_rows.append(
            {
                "queries_per_month": queries,
                "data_size_gb": size,
                "lake_storage": lake["storage_cost"],
                "lake_query": lake["query_cost"],
                "lake_total": lake["total_cost"],
                "redshift_on_demand": rshift["total_cost"],
                "redshift_reserved": "-",
                "winner": winner,
            }
        )

    headers2 = ["Data Size", "RS Nodes", "Lake Total", "Redshift Total", "Winner"]

    if HAS_TABULATE:
        print(tabulate(rows2, headers=headers2, tablefmt="grid"))
    else:
        print(f"{'  '.join(f'{h:<16}' for h in headers2)}")
        print("-" * (16 * len(headers2)))
        for row in rows2:
            print(f"{'  '.join(f'{str(v):<16}' for v in row)}")

    # Scenario 3: Break-even analysis
    print("\n\n--- Scenario 3: Break-Even Analysis (1 TB, Parquet) ---\n")

    redshift_cost = redshift_od["total_cost"]
    lake_storage = data_size_gb * S3_STANDARD_PER_GB_MONTH
    cost_per_query = (
        data_size_gb * PARQUET_COMPRESSION_RATIO / 1024 * ATHENA_PER_TB_SCANNED
    )
    break_even_queries = (redshift_cost - lake_storage) / cost_per_query

    print(f"  Redshift On-Demand monthly cost:  ${redshift_cost:,.2f}")
    print(f"  Data Lake storage cost:           ${lake_storage:,.2f}")
    print(f"  Athena cost per query:            ${cost_per_query:,.4f}")
    print(f"  Break-even point:                 {break_even_queries:,.0f} queries/month")
    print(f"\n  If you run FEWER than {break_even_queries:,.0f} queries/month -> Data Lake wins")
    print(f"  If you run MORE than {break_even_queries:,.0f} queries/month -> Redshift wins")

    # Write CSV output for visualization
    output_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(output_dir, "cost_comparison_results.csv")

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_rows[0].keys())
        writer.writeheader()
        writer.writerows(csv_rows)

    print(f"\n\nCSV results saved to: {csv_path}")


# ─── Main ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    run_comparison()
