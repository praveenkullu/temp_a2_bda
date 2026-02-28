"""
Visualization Generator for Data Lake vs Data Warehouse Comparison Study

Generates 5 charts:
1. Bar Chart: Query execution time comparison
2. Line Chart: Cost scaling by query volume
3. Radar Chart: Multi-dimensional comparison
4. Stacked Bar Chart: Cost breakdown (storage vs compute)
5. Pie Charts: Use case suitability

Usage:
    pip install matplotlib numpy
    python generate_charts.py
"""

import os

import matplotlib.pyplot as plt
import numpy as np

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Common styling
plt.rcParams.update(
    {
        "figure.figsize": (10, 6),
        "font.size": 12,
        "axes.titlesize": 14,
        "axes.labelsize": 12,
    }
)

LAKE_COLOR = "#2196F3"  # Blue
WAREHOUSE_COLOR = "#FF9800"  # Orange
LAKE_COLORS = ["#2196F3", "#64B5F6"]
WAREHOUSE_COLORS = ["#FF9800", "#FFB74D"]


# ─── Chart 1: Query Execution Time Comparison ────────────────────


def chart_query_performance():
    """Bar chart comparing query execution times."""
    queries = ["Q1\nSimple\nAggregation", "Q2\nTime-Based\nAnalysis",
               "Q3\nComplex\nJoin", "Q4\nWindow\nFunction"]

    # Sample benchmark results (replace with actual measured values)
    athena_times = [4.2, 5.8, 8.1, 6.5]     # seconds
    redshift_times = [1.1, 1.5, 2.3, 1.8]    # seconds

    x = np.arange(len(queries))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    bars1 = ax.bar(x - width / 2, athena_times, width,
                   label="Data Lake (Athena)", color=LAKE_COLOR, edgecolor="white")
    bars2 = ax.bar(x + width / 2, redshift_times, width,
                   label="Data Warehouse (Redshift)", color=WAREHOUSE_COLOR, edgecolor="white")

    ax.set_ylabel("Execution Time (seconds)")
    ax.set_title("Query Execution Time: Data Lake vs Data Warehouse")
    ax.set_xticks(x)
    ax.set_xticklabels(queries, fontsize=10)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    # Add value labels on bars
    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.15,
                f"{bar.get_height():.1f}s", ha="center", va="bottom", fontsize=10)
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.15,
                f"{bar.get_height():.1f}s", ha="center", va="bottom", fontsize=10)

    plt.tight_layout()
    filepath = os.path.join(OUTPUT_DIR, "01_query_performance.png")
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {filepath}")


# ─── Chart 2: Cost Scaling by Query Volume ───────────────────────


def chart_cost_scaling():
    """Line chart showing how costs scale with query volume."""
    queries_per_month = [10, 50, 100, 250, 500, 750, 1000, 1500, 2000]

    # Data Lake costs (1 TB, Parquet)
    storage_cost = 1000 * 0.023  # $23/month
    cost_per_query = (1000 * 0.20 / 1024) * 5.00  # ~$0.977 per query
    lake_costs = [storage_cost + (q * cost_per_query) for q in queries_per_month]

    # Redshift costs (flat rate)
    redshift_on_demand = [0.25 * 2 * 730] * len(queries_per_month)  # $365/month
    redshift_reserved = [0.16 * 2 * 730] * len(queries_per_month)   # $233.60/month

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(queries_per_month, lake_costs, "o-",
            color=LAKE_COLOR, linewidth=2, markersize=6,
            label="Data Lake (S3 + Athena)")
    ax.plot(queries_per_month, redshift_on_demand, "s--",
            color=WAREHOUSE_COLOR, linewidth=2, markersize=6,
            label="Redshift On-Demand")
    ax.plot(queries_per_month, redshift_reserved, "^:",
            color="#E65100", linewidth=2, markersize=6,
            label="Redshift Reserved")

    # Mark break-even point
    break_even = (365 - storage_cost) / cost_per_query
    ax.axvline(x=break_even, color="gray", linestyle="--", alpha=0.5)
    ax.annotate(f"Break-even\n~{break_even:.0f} queries",
                xy=(break_even, 365), xytext=(break_even + 200, 500),
                arrowprops=dict(arrowstyle="->", color="gray"),
                fontsize=10, color="gray")

    ax.set_xlabel("Queries per Month")
    ax.set_ylabel("Monthly Cost ($)")
    ax.set_title("Monthly Cost Scaling: Data Lake vs Data Warehouse (1 TB Dataset)")
    ax.legend()
    ax.grid(alpha=0.3)

    # Shade regions
    ax.fill_between(queries_per_month, lake_costs, redshift_on_demand,
                    where=[l < r for l, r in zip(lake_costs, redshift_on_demand)],
                    alpha=0.1, color=LAKE_COLOR, label="_Lake cheaper")
    ax.fill_between(queries_per_month, lake_costs, redshift_on_demand,
                    where=[l >= r for l, r in zip(lake_costs, redshift_on_demand)],
                    alpha=0.1, color=WAREHOUSE_COLOR, label="_Redshift cheaper")

    plt.tight_layout()
    filepath = os.path.join(OUTPUT_DIR, "02_cost_scaling.png")
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {filepath}")


# ─── Chart 3: Radar Chart — Multi-Dimensional Comparison ─────────


def chart_radar():
    """Radar chart comparing platforms across multiple dimensions."""
    categories = [
        "Query\nPerformance", "Cost\nEfficiency", "Flexibility",
        "Scalability", "Ease of\nUse", "Unstructured\nData Support",
        "Data\nGovernance", "Real-time\nCapability"
    ]

    # Scores out of 10
    lake_scores = [6, 8, 9, 10, 7, 10, 6, 7]
    warehouse_scores = [9, 6, 5, 7, 8, 3, 9, 8]

    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]
    lake_scores += lake_scores[:1]
    warehouse_scores += warehouse_scores[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

    ax.fill(angles, lake_scores, alpha=0.15, color=LAKE_COLOR)
    ax.plot(angles, lake_scores, "o-", color=LAKE_COLOR, linewidth=2,
            label="Data Lake (S3 + Athena)")

    ax.fill(angles, warehouse_scores, alpha=0.15, color=WAREHOUSE_COLOR)
    ax.plot(angles, warehouse_scores, "s-", color=WAREHOUSE_COLOR, linewidth=2,
            label="Data Warehouse (Redshift)")

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=10)
    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=8)
    ax.set_title("Multi-Dimensional Comparison\nData Lake vs Data Warehouse",
                 pad=20, fontsize=14)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))

    plt.tight_layout()
    filepath = os.path.join(OUTPUT_DIR, "03_radar_comparison.png")
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {filepath}")


# ─── Chart 4: Stacked Bar — Cost Breakdown ───────────────────────


def chart_cost_breakdown():
    """Stacked bar chart showing storage vs compute cost breakdown."""
    scenarios = ["Low\n(100GB, 50q)", "Medium\n(1TB, 100q)",
                 "High\n(5TB, 500q)", "Enterprise\n(10TB, 1000q)"]

    # Data Lake breakdown
    lake_storage = [
        100 * 0.023,    # $2.30
        1000 * 0.023,   # $23
        5000 * 0.023,   # $115
        10000 * 0.023,  # $230
    ]
    lake_compute = [
        50 * (100 * 0.2 / 1024) * 5,      # $0.49
        100 * (1000 * 0.2 / 1024) * 5,     # $97.66
        500 * (5000 * 0.2 / 1024) * 5,     # $2441
        1000 * (10000 * 0.2 / 1024) * 5,   # $9766
    ]

    # Redshift breakdown (storage included in cluster cost)
    rshift_nodes = [2, 2, 10, 20]
    rshift_cost = [n * 0.25 * 730 for n in rshift_nodes]
    rshift_storage_pct = [0.3, 0.3, 0.3, 0.3]  # ~30% of cost is storage
    rshift_storage = [c * p for c, p in zip(rshift_cost, rshift_storage_pct)]
    rshift_compute = [c * (1 - p) for c, p in zip(rshift_cost, rshift_storage_pct)]

    x = np.arange(len(scenarios))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    # Data Lake bars
    ax.bar(x - width / 2, lake_storage, width,
           label="Lake: Storage", color=LAKE_COLORS[0], edgecolor="white")
    ax.bar(x - width / 2, lake_compute, width, bottom=lake_storage,
           label="Lake: Compute (Athena)", color=LAKE_COLORS[1], edgecolor="white")

    # Redshift bars
    ax.bar(x + width / 2, rshift_storage, width,
           label="Redshift: Storage", color=WAREHOUSE_COLORS[0], edgecolor="white")
    ax.bar(x + width / 2, rshift_compute, width, bottom=rshift_storage,
           label="Redshift: Compute", color=WAREHOUSE_COLORS[1], edgecolor="white")

    # Add total labels
    for i in range(len(scenarios)):
        lake_total = lake_storage[i] + lake_compute[i]
        rshift_total = rshift_storage[i] + rshift_compute[i]
        ax.text(x[i] - width / 2, lake_total + 50, f"${lake_total:,.0f}",
                ha="center", fontsize=9, fontweight="bold")
        ax.text(x[i] + width / 2, rshift_total + 50, f"${rshift_total:,.0f}",
                ha="center", fontsize=9, fontweight="bold")

    ax.set_ylabel("Monthly Cost ($)")
    ax.set_title("Cost Breakdown: Storage vs Compute")
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, fontsize=10)
    ax.legend(loc="upper left")
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    filepath = os.path.join(OUTPUT_DIR, "04_cost_breakdown.png")
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {filepath}")


# ─── Chart 5: Pie Charts — Use Case Suitability ─────────────────


def chart_use_cases():
    """Side-by-side pie charts showing ideal use cases for each platform."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Data Lake use cases
    lake_labels = ["ML / AI Training", "Log Analytics",
                   "Data Exploration", "IoT Data", "Media Storage"]
    lake_sizes = [30, 25, 20, 15, 10]
    lake_colors = ["#1565C0", "#1976D2", "#2196F3", "#42A5F5", "#90CAF9"]

    ax1.pie(lake_sizes, labels=lake_labels, colors=lake_colors,
            autopct="%1.0f%%", startangle=90, textprops={"fontsize": 10})
    ax1.set_title("Data Lake\nIdeal Use Cases", fontsize=14, fontweight="bold")

    # Data Warehouse use cases
    wh_labels = ["BI Dashboards", "KPI Reporting",
                 "Financial Analytics", "CRM Analytics", "Compliance"]
    wh_sizes = [30, 25, 20, 15, 10]
    wh_colors = ["#E65100", "#EF6C00", "#FF9800", "#FFB74D", "#FFE0B2"]

    ax2.pie(wh_sizes, labels=wh_labels, colors=wh_colors,
            autopct="%1.0f%%", startangle=90, textprops={"fontsize": 10})
    ax2.set_title("Data Warehouse\nIdeal Use Cases", fontsize=14, fontweight="bold")

    plt.suptitle("Use Case Distribution by Platform", fontsize=16, y=1.02)
    plt.tight_layout()

    filepath = os.path.join(OUTPUT_DIR, "05_use_cases.png")
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {filepath}")


# ─── Main ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("Generating Comparison Charts")
    print("=" * 60)
    print()

    chart_query_performance()
    chart_cost_scaling()
    chart_radar()
    chart_cost_breakdown()
    chart_use_cases()

    print()
    print(f"All charts saved to: {OUTPUT_DIR}")
    print()
    print("Charts generated:")
    print("  01_query_performance.png  - Bar chart: Query execution times")
    print("  02_cost_scaling.png       - Line chart: Cost scaling by volume")
    print("  03_radar_comparison.png   - Radar chart: Multi-dimensional comparison")
    print("  04_cost_breakdown.png     - Stacked bar: Storage vs compute costs")
    print("  05_use_cases.png          - Pie charts: Use case distribution")
    print()
    print("NOTE: Replace sample benchmark values with actual measured data")
    print("      from your Athena and Redshift query results.")
