"""Step 2: run the 13 SQL queries, make charts and save results.

Run: python analysis.py        (after python prepare_data.py)
"""
import json
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import pandas as pd

CLEAN = Path("data/processed/churn_clean.csv")
SQL_FILE = Path("sql/churn_queries.sql")
CHARTS = Path("charts")
CHARTS.mkdir(exist_ok=True)

BLUE, ORANGE, GREY, DARK = "#1F5FA8", "#E8743B", "#B8C2CC", "#22303C"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": GREY,
                     "axes.titleweight": "bold", "axes.titlesize": 13})


def load_queries(path: Path) -> dict:
    """Split the .sql file into {name: query} using the '-- name:' marker lines."""
    queries, name, buf = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"--\s*name:\s*(\S+)", line)
        if m:
            if name:
                queries[name] = "\n".join(buf).strip().rstrip(";")
            name, buf = m.group(1), []
        elif name:
            buf.append(line)
    if name:
        queries[name] = "\n".join(buf).strip().rstrip(";")
    return queries


def bar_chart(ax, labels, values, overall, title, fmt="{:.1f}%", rotate=0):
    colors = [ORANGE if v > overall else BLUE for v in values]
    bars = ax.bar(labels, values, color=colors, width=0.6)
    ax.axhline(overall, color=DARK, linestyle="--", linewidth=1)
    ax.text(len(labels) - 0.5, overall + 0.8, f"Overall {overall:.1f}%", ha="right", fontsize=9, color=DARK)
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.8, fmt.format(v), ha="center", fontsize=10)
    ax.set_title(title)
    ax.set_ylabel("Churn rate (%)")
    ax.set_ylim(0, max(values) * 1.2)
    plt.setp(ax.get_xticklabels(), rotation=rotate, ha="right" if rotate else "center")


def main() -> None:
    df = pd.read_csv(CLEAN)
    print(f"rows: {len(df)} | customers: {df['Customer_ID'].nunique()} | "
          f"nulls: {int(df.isna().sum().sum())} | duplicates: {int(df.duplicated().sum())}")

    con = sqlite3.connect(":memory:")
    df.to_sql("customers", con, index=False)
    res = {name: pd.read_sql_query(q, con) for name, q in load_queries(SQL_FILE).items()}
    con.close()

    for name, table in res.items():
        print(f"\n== {name} ==")
        print(table.to_string(index=False))

    overall = float(res["01_kpis"].loc[0, "churn_rate_pct"])
    k = res["01_kpis"].iloc[0]

    # 1. Overview donut
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.pie([k.churned_customers, k.total_customers - k.churned_customers], colors=[ORANGE, BLUE],
           startangle=90, counterclock=False, wedgeprops={"width": 0.38, "edgecolor": "white"},
           labels=["Churned", "Retained"], textprops={"fontsize": 11})
    ax.text(0, 0, f"{overall:.1f}%\nchurn rate", ha="center", va="center", fontsize=16, fontweight="bold")
    ax.set_title("Customers who left vs stayed")
    fig.tight_layout(); fig.savefig(CHARTS / "churn_overview.png", dpi=170); plt.close(fig)

    # 2. Contract
    t = res["02_churn_by_contract"]
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    bar_chart(ax, t["Contract"], t["churn_rate_pct"], overall, "Churn rate by contract type")
    fig.tight_layout(); fig.savefig(CHARTS / "churn_by_contract.png", dpi=170); plt.close(fig)

    # 3. Tenure
    t = res["05_churn_by_tenure_group"]
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    bar_chart(ax, t["Tenure_Group"], t["churn_rate_pct"], overall, "Churn rate by customer tenure")
    fig.tight_layout(); fig.savefig(CHARTS / "churn_by_tenure.png", dpi=170); plt.close(fig)

    # 4. Internet service + payment method
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    t = res["03_churn_by_internet_service"]
    bar_chart(axes[0], t["Internet_Service"], t["churn_rate_pct"], overall, "Churn rate by internet service")
    t = res["04_churn_by_payment_method"]
    bar_chart(axes[1], t["Payment_Method"], t["churn_rate_pct"], overall, "Churn rate by payment method", rotate=20)
    fig.tight_layout(); fig.savefig(CHARTS / "churn_by_internet_payment.png", dpi=170); plt.close(fig)

    # 5. Monthly charge band
    t = res["07_churn_by_charge_band"]
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    labels = t["Charge_Band"].str[2:] + t["Charge_Band"].map(
        {"1-Low": "\n(up to $35)", "2-Medium": "\n($35-70)", "3-High": "\n(above $70)"})
    bar_chart(ax, labels, t["churn_rate_pct"], overall, "Churn rate by monthly charge")
    fig.tight_layout(); fig.savefig(CHARTS / "churn_by_charge_band.png", dpi=170); plt.close(fig)

    # 6. Add-on services (with vs without), internet customers only
    t = res["08_addon_service_impact"].pivot(index="service", columns="has_service", values="churn_rate_pct")
    t = t.sort_values("No", ascending=True)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    pos = range(len(t))
    ax.barh([p + 0.2 for p in pos], t["No"], height=0.38, color=ORANGE, label="Without the service")
    ax.barh([p - 0.2 for p in pos], t["Yes"], height=0.38, color=BLUE, label="With the service")
    ax.set_yticks(list(pos)); ax.set_yticklabels(t.index)
    for p, (no, yes) in enumerate(zip(t["No"], t["Yes"])):
        ax.text(no + 0.6, p + 0.2, f"{no:.1f}%", va="center", fontsize=9)
        ax.text(yes + 0.6, p - 0.2, f"{yes:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("Churn rate (%)"); ax.set_title("Churn rate with vs without add-on services (internet customers)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)
    fig.tight_layout(); fig.savefig(CHARTS / "addon_services.png", dpi=170); plt.close(fig)

    # 7. Revenue lost by contract
    t = res["10_revenue_lost_by_contract"]
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    bars = ax.bar(t["Contract"], t["monthly_revenue_lost"], color=[ORANGE, BLUE, BLUE], width=0.6)
    for bar, v, s in zip(bars, t["monthly_revenue_lost"], t["share_of_lost_revenue_pct"]):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 800, f"${v:,.0f}\n({s:.0f}%)", ha="center", fontsize=10)
    ax.set_title("Monthly revenue lost to churn, by contract"); ax.set_ylabel("Monthly charges of churned customers ($)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax.set_ylim(0, t["monthly_revenue_lost"].max() * 1.25)
    fig.tight_layout(); fig.savefig(CHARTS / "revenue_lost_by_contract.png", dpi=170); plt.close(fig)

    # 8. Highest-risk segments
    t = res["11_highest_risk_segments"].head(8).iloc[::-1]
    short = {"Month-to-month": "Month-to-month", "One year": "1-year", "Two year": "2-year",
             "Electronic check": "E-check", "Mailed check": "Mailed check",
             "Bank transfer (automatic)": "Bank auto", "Credit card (automatic)": "Card auto"}
    labels = [f"{short.get(c, c)} | {i} | {short.get(p, p)}  (n={n})" for c, i, p, n in
              zip(t["Contract"], t["Internet_Service"], t["Payment_Method"], t["customers"])]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.barh(labels, t["churn_rate_pct"], color=ORANGE)
    for y, v in enumerate(t["churn_rate_pct"]):
        ax.text(v + 0.6, y, f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("Churn rate (%)")
    ax.set_xlim(0, t["churn_rate_pct"].max() * 1.15)
    fig.suptitle("Highest-risk segments (contract | internet | payment)", fontweight="bold", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.95]); fig.savefig(CHARTS / "high_risk_segments.png", dpi=170); plt.close(fig)

    out = {name: table.to_dict(orient="records") for name, table in res.items()}
    Path("results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("\ncharts saved in charts/, results saved in results.json")


if __name__ == "__main__":
    main()
