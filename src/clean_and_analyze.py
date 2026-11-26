"""
Personal Expense Tracker and Budget Dashboard - Python ETL, Cleaning & Analysis Pipeline
=======================================================================================
Reads synthetic raw expense transactions and monthly budgets, cleans and validates records,
handles refunds, uncategorised items, duplicates, missing values, and month-end boundaries,
reconciles monthly totals against valid source data, and exports Oracle/Power BI ready CSVs
along with analytical charts and summary reports.
"""

from __future__ import annotations

import calendar
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd

# Optional plotting support (used when matplotlib is installed)
try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:  # pragma: no cover
    HAS_MATPLOTLIB = False


# Canonical Category Dimension mapping (must stay 100% identical to Oracle DIM_CATEGORY)
CATEGORY_MASTER: List[Dict[str, object]] = [
    {"category_id": 1, "category_name": "Rent & Housing", "category_type": "Fixed", "description": "Monthly PG/apartment rent and housing charges"},
    {"category_id": 2, "category_name": "Groceries", "category_type": "Essential", "description": "Supermarket, kirana, fruits, vegetables, and daily essentials"},
    {"category_id": 3, "category_name": "Food & Dining", "category_type": "Discretionary", "description": "Restaurants, food delivery, cafes, and snacks"},
    {"category_id": 4, "category_name": "Transport & Fuel", "category_type": "Essential", "description": "Fuel, metro card, cabs, and local commute"},
    {"category_id": 5, "category_name": "Utilities & Bills", "category_type": "Fixed", "description": "Electricity, broadband internet, and mobile recharge"},
    {"category_id": 6, "category_name": "Shopping", "category_type": "Discretionary", "description": "Electronics, apparel, stationery, and online retail"},
    {"category_id": 7, "category_name": "Entertainment", "category_type": "Discretionary", "description": "Movies, concerts, and OTT/music subscriptions"},
    {"category_id": 8, "category_name": "Healthcare", "category_type": "Essential", "description": "Pharmacy, doctor consultations, and diagnostics"},
    {"category_id": 99, "category_name": "Uncategorised", "category_type": "Review Needed", "description": "Unlabelled or ambiguous expenses needing manual review"},
]

CATEGORY_NAME_TO_ID: Dict[str, int] = {
    str(row["category_name"]): int(row["category_id"]) for row in CATEGORY_MASTER
}

# Keyword rules for auto-categorising expenses when raw category is missing or non-standard
KEYWORD_CATEGORY_RULES: List[Tuple[str, List[str]]] = [
    ("Rent & Housing", ["rent", "pg", "hostel", "residency"]),
    ("Groceries", ["bigbasket", "dmart", "blinkit", "zepto", "kirana", "grocery", "groceries", "milk"]),
    ("Food & Dining", ["swiggy", "zomato", "chai", "coffee", "kfc", "dominos", "pizza", "lunch", "dinner", "biryani"]),
    ("Transport & Fuel", ["petrol", "indianoil", "uber", "rapido", "metro", "cab", "fuel", "railway"]),
    ("Utilities & Bills", ["bescom", "electricity", "airtel", "fibernet", "broadband", "recharge", "bill"]),
    ("Shopping", ["amazon", "flipkart", "myntra", "headphones", "keyboard", "backpack", "shoes", "shirts"]),
    ("Entertainment", ["bookmyshow", "netflix", "spotify", "movie", "concert", "ott"]),
    ("Healthcare", ["apollo", "medplus", "pharmacy", "medicine", "dental", "blood test", "doctor"]),
]

INVALID_CATEGORY_TOKENS = {"", "nan", "none", "null", "unknown", "n/a", "na", "misc?", "misc"}


def parse_mixed_date(raw_value: object) -> Optional[pd.Timestamp]:
    """Parse supported raw date/timestamp strings strictly into a normalized Timestamp."""
    if pd.isna(raw_value):
        return None
    text = str(raw_value).strip()
    if not text or text.lower() in {"nan", "none", "null", "invalid_date"}:
        return None

    supported_formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
    ]
    for fmt in supported_formats:
        try:
            parsed = datetime.strptime(text, fmt)
            return pd.Timestamp(parsed.date())
        except ValueError:
            continue
    return None


def assign_category(category_raw: object, merchant: str, description: str) -> Tuple[int, str, int]:
    """
    Map a transaction to a canonical category.
    Returns (category_id, category_name, is_uncategorised).
    """
    raw_clean = "" if pd.isna(category_raw) else str(category_raw).strip()

    # 1. Exact match with canonical category (excluding Uncategorised itself)
    if raw_clean in CATEGORY_NAME_TO_ID and raw_clean != "Uncategorised":
        return CATEGORY_NAME_TO_ID[raw_clean], raw_clean, 0

    # 2. If raw category is missing/ambiguous, apply deterministic keyword lookup
    if raw_clean.lower() in INVALID_CATEGORY_TOKENS:
        combined_text = f"{merchant} {description}".lower()
        # Do not auto-guess generic ambiguous hardware/cash strings unless clearly matched
        for cat_name, keywords in KEYWORD_CATEGORY_RULES:
            if any(kw in combined_text for kw in keywords):
                return CATEGORY_NAME_TO_ID[cat_name], cat_name, 0
        return 99, "Uncategorised", 1

    # 3. Unknown non-empty category label falls back to Uncategorised
    return 99, "Uncategorised", 1


def is_month_end_date(dt: pd.Timestamp) -> int:
    """Return 1 if dt is the last calendar day of its month, else 0."""
    last_day = calendar.monthrange(dt.year, dt.month)[1]
    return 1 if dt.day == last_day else 0


def build_dim_date(cleaned_dates: pd.Series) -> pd.DataFrame:
    """Build a complete daily Date Dimension spanning min to max month of cleaned data."""
    min_month_start = cleaned_dates.min().replace(day=1)
    max_dt = cleaned_dates.max()
    max_month_end = pd.Timestamp(
        year=max_dt.year,
        month=max_dt.month,
        day=calendar.monthrange(max_dt.year, max_dt.month)[1],
    )
    all_days = pd.date_range(start=min_month_start, end=max_month_end, freq="D")
    rows = []
    for dt in all_days:
        rows.append(
            {
                "date_key": int(dt.strftime("%Y%m%d")),
                "full_date": dt.strftime("%Y-%m-%d"),
                "day_num": dt.day,
                "month_num": dt.month,
                "month_name": dt.strftime("%b"),
                "year_num": dt.year,
                "year_month": dt.strftime("%Y-%m"),
                "quarter_label": f"Q{((dt.month - 1) // 3) + 1}-{dt.year}",
                "is_weekend": 1 if dt.weekday() >= 5 else 0,
                "is_month_end": is_month_end_date(dt),
            }
        )
    return pd.DataFrame(rows)


def clean_and_validate_expenses(
    raw_expenses_path: Path,
    raw_budgets_path: Path,
    processed_dir: Path,
    figures_dir: Optional[Path] = None,
) -> Dict[str, object]:
    """
    Execute the complete cleaning, validation, categorisation, reconciliation, and summary pipeline.
    Returns a dictionary with DataFrames and reconciliation/quality metrics.
    """
    processed_dir.mkdir(parents=True, exist_ok=True)
    if figures_dir is not None:
        figures_dir.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(raw_expenses_path, dtype=str, keep_default_na=False)
    budgets_df = pd.read_csv(raw_budgets_path)
    total_raw_rows = len(raw_df)

    issues: List[Dict[str, object]] = []

    # Step 1: Detect and remove exact duplicate rows (keep first)
    duplicate_mask = raw_df.duplicated(keep="first")
    for idx, row in raw_df[duplicate_mask].iterrows():
        issues.append(
            {
                "source_row": int(idx) + 2,
                "txn_id": row["txn_id"],
                "issue_type": "DUPLICATE_RECORD",
                "action_taken": "REMOVED_DUPLICATE",
                "details": f"Exact duplicate of transaction {row['txn_id']} on {row['txn_date_raw']}",
            }
        )
    dedup_df = raw_df[~duplicate_mask].copy()

    # Step 2: Validate dates, amounts, merchants, refunds, and categories row by row
    cleaned_rows: List[Dict[str, object]] = []
    valid_source_rows: List[Dict[str, object]] = []

    for idx, row in dedup_df.iterrows():
        csv_line = int(idx) + 2
        txn_id = row["txn_id"].strip()
        parsed_date = parse_mixed_date(row["txn_date_raw"])

        if parsed_date is None:
            issues.append(
                {
                    "source_row": csv_line,
                    "txn_id": txn_id,
                    "issue_type": "INVALID_DATE",
                    "action_taken": "QUARANTINED",
                    "details": f"Unparseable calendar date '{row['txn_date_raw']}'",
                }
            )
            continue

        amount_str = row["amount_raw"].strip()
        try:
            raw_amount = float(amount_str)
            if pd.isna(raw_amount):
                raise ValueError("NaN amount")
        except ValueError:
            issues.append(
                {
                    "source_row": csv_line,
                    "txn_id": txn_id,
                    "issue_type": "MISSING_OR_INVALID_AMOUNT",
                    "action_taken": "QUARANTINED",
                    "details": f"Missing or non-numeric amount '{row['amount_raw']}'",
                }
            )
            continue

        merchant = row["merchant"].strip()
        if not merchant:
            merchant = "Unknown Merchant"
            issues.append(
                {
                    "source_row": csv_line,
                    "txn_id": txn_id,
                    "issue_type": "MISSING_MERCHANT",
                    "action_taken": "IMPUTED_UNKNOWN_MERCHANT",
                    "details": "Blank merchant filled with 'Unknown Merchant' and retained",
                }
            )

        description = row["description"].strip() or "No description"
        payment_mode = row["payment_mode"].strip() or "Unknown"
        txn_type_raw = row["txn_type_raw"].strip().upper()

        # Refund standardization rule:
        # Either explicit txn_type_raw == 'REFUND' OR negative raw_amount is treated as a REFUND.
        if txn_type_raw == "REFUND" or raw_amount < 0:
            txn_type = "REFUND"
            signed_amount = -abs(round(raw_amount, 2))
            is_refund = 1
        else:
            txn_type = "EXPENSE"
            signed_amount = abs(round(raw_amount, 2))
            is_refund = 0

        cat_id, cat_name, is_uncat = assign_category(row["category_raw"], merchant, description)
        if is_uncat == 1:
            issues.append(
                {
                    "source_row": csv_line,
                    "txn_id": txn_id,
                    "issue_type": "UNCATEGORISED_EXPENSE",
                    "action_taken": "ASSIGNED_UNCATEGORISED",
                    "details": f"Raw category '{row['category_raw']}' mapped to Uncategorised (ID 99)",
                }
            )

        year_month = parsed_date.strftime("%Y-%m")
        date_key = int(parsed_date.strftime("%Y%m%d"))
        month_end_flag = is_month_end_date(parsed_date)

        valid_source_rows.append(
            {
                "txn_id": txn_id,
                "year_month": year_month,
                "source_signed_amount": signed_amount,
            }
        )

        cleaned_rows.append(
            {
                "txn_id": txn_id,
                "date_key": date_key,
                "txn_date": parsed_date.strftime("%Y-%m-%d"),
                "year_month": year_month,
                "category_id": cat_id,
                "category_name": cat_name,
                "merchant": merchant,
                "description": description,
                "payment_mode": payment_mode,
                "txn_type": txn_type,
                "amount": signed_amount,
                "is_refund": is_refund,
                "is_uncategorised": is_uncat,
                "is_month_end_txn": month_end_flag,
                "source_file": raw_expenses_path.name,
            }
        )

    clean_df = pd.DataFrame(cleaned_rows).sort_values(["txn_date", "txn_id"]).reset_index(drop=True)
    valid_src_df = pd.DataFrame(valid_source_rows)
    issues_df = pd.DataFrame(issues)

    # Step 3: Build dimension tables
    dim_category_df = pd.DataFrame(CATEGORY_MASTER)
    dim_date_df = build_dim_date(pd.to_datetime(clean_df["txn_date"]))
    dim_budget_df = budgets_df.copy()

    # Step 4: Monthly Spend Summary & Source Reconciliation
    monthly_summary_df = (
        clean_df.groupby("year_month", as_index=False)
        .agg(
            transaction_count=("txn_id", "count"),
            gross_spend=("amount", lambda s: round(s[s > 0].sum(), 2)),
            refund_amount=("amount", lambda s: round(abs(s[s < 0].sum()), 2)),
            net_spend=("amount", lambda s: round(s.sum(), 2)),
            uncategorised_spend=("amount", lambda s: round(clean_df.loc[s.index, :].query("is_uncategorised == 1")["amount"].sum(), 2)),
            month_end_txns=("is_month_end_txn", "sum"),
        )
        .sort_values("year_month")
    )

    monthly_budget_totals = (
        dim_budget_df.groupby("year_month", as_index=False)["monthly_budget_limit"]
        .sum()
        .rename(columns={"monthly_budget_limit": "total_monthly_budget"})
    )
    monthly_summary_df = monthly_summary_df.merge(monthly_budget_totals, on="year_month", how="left")
    monthly_summary_df["budget_variance"] = (
        monthly_summary_df["net_spend"] - monthly_summary_df["total_monthly_budget"]
    ).round(2)
    monthly_summary_df["utilization_pct"] = (
        (monthly_summary_df["net_spend"] / monthly_summary_df["total_monthly_budget"]) * 100
    ).round(2)

    # Reconciliation against valid deduplicated source rows
    src_monthly = (
        valid_src_df.groupby("year_month", as_index=False)["source_signed_amount"]
        .sum()
        .rename(columns={"source_signed_amount": "source_valid_net_spend"})
    )
    reconciliation_df = monthly_summary_df[["year_month", "net_spend"]].merge(
        src_monthly, on="year_month", how="outer"
    )
    reconciliation_df["difference"] = (
        reconciliation_df["net_spend"] - reconciliation_df["source_valid_net_spend"]
    ).round(2)
    reconciliation_df["reconciled_match"] = reconciliation_df["difference"].abs() < 0.01

    if not reconciliation_df["reconciled_match"].all():
        raise AssertionError("Monthly reconciliation failed between source data and cleaned output!")

    # Step 5: Category Spend Summary & Budget vs Actual Summary (matching PL/SQL logic)
    category_summary_df = (
        clean_df.groupby(["category_id", "category_name"], as_index=False)
        .agg(
            transaction_count=("txn_id", "count"),
            gross_spend=("amount", lambda s: round(s[s > 0].sum(), 2)),
            refund_amount=("amount", lambda s: round(abs(s[s < 0].sum()), 2)),
            net_spend=("amount", lambda s: round(s.sum(), 2)),
        )
        .sort_values("net_spend", ascending=False)
    )

    actual_by_month_cat = (
        clean_df.groupby(["year_month", "category_id"], as_index=False)
        .agg(
            gross_spend=("amount", lambda s: round(s[s > 0].sum(), 2)),
            refund_amount=("amount", lambda s: round(abs(s[s < 0].sum()), 2)),
            net_spend=("amount", lambda s: round(s.sum(), 2)),
        )
    )

    budget_vs_actual_df = dim_budget_df.merge(
        actual_by_month_cat, on=["year_month", "category_id"], how="left"
    ).fillna({"gross_spend": 0.0, "refund_amount": 0.0, "net_spend": 0.0})

    budget_vs_actual_df["variance_amount"] = (
        budget_vs_actual_df["net_spend"] - budget_vs_actual_df["monthly_budget_limit"]
    ).round(2)
    budget_vs_actual_df["utilization_pct"] = (
        (budget_vs_actual_df["net_spend"] / budget_vs_actual_df["monthly_budget_limit"]) * 100
    ).round(2)

    def classify_breach(row: pd.Series) -> Tuple[str, int]:
        if row["net_spend"] > row["monthly_budget_limit"]:
            return "EXCEEDED", 1
        if row["utilization_pct"] >= row["warning_threshold_pct"]:
            return "WARNING", 0
        return "WITHIN_BUDGET", 0

    statuses = budget_vs_actual_df.apply(classify_breach, axis=1)
    budget_vs_actual_df["breach_status"] = [s[0] for s in statuses]
    budget_vs_actual_df["is_breached"] = [s[1] for s in statuses]

    # Step 6: Export all processed CSVs
    dim_category_df.to_csv(processed_dir / "dim_category.csv", index=False)
    dim_date_df.to_csv(processed_dir / "dim_date.csv", index=False)
    dim_budget_df.to_csv(processed_dir / "dim_budget.csv", index=False)
    clean_df.to_csv(processed_dir / "fact_expenses_clean.csv", index=False)
    monthly_summary_df.to_csv(processed_dir / "monthly_spend_summary.csv", index=False)
    category_summary_df.to_csv(processed_dir / "category_spend_summary.csv", index=False)
    budget_vs_actual_df.to_csv(processed_dir / "budget_vs_actual_summary.csv", index=False)
    reconciliation_df.to_csv(processed_dir / "reconciliation_report.csv", index=False)
    issues_df.to_csv(processed_dir / "data_quality_issues.csv", index=False)

    # Save summary metrics JSON for reporting and automated checks
    metrics = {
        "total_raw_rows": total_raw_rows,
        "duplicates_removed": int((issues_df["issue_type"] == "DUPLICATE_RECORD").sum()),
        "quarantined_rows": int(issues_df["action_taken"].eq("QUARANTINED").sum()),
        "valid_cleaned_rows": len(clean_df),
        "refund_count": int(clean_df["is_refund"].sum()),
        "uncategorised_count": int(clean_df["is_uncategorised"].sum()),
        "month_end_txn_count": int(clean_df["is_month_end_txn"].sum()),
        "total_gross_spend": round(float(clean_df.loc[clean_df["amount"] > 0, "amount"].sum()), 2),
        "total_refunds": round(float(abs(clean_df.loc[clean_df["amount"] < 0, "amount"].sum())), 2),
        "total_net_spend": round(float(clean_df["amount"].sum()), 2),
        "budget_breach_count": int(budget_vs_actual_df["is_breached"].sum()),
        "reconciled_all_months": bool(reconciliation_df["reconciled_match"].all()),
    }
    (processed_dir / "pipeline_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # Step 7: Generate visual verification charts if matplotlib is available
    if figures_dir is not None and HAS_MATPLOTLIB:
        generate_charts(monthly_summary_df, category_summary_df, budget_vs_actual_df, figures_dir)

    return {
        "clean_df": clean_df,
        "dim_category": dim_category_df,
        "dim_date": dim_date_df,
        "dim_budget": dim_budget_df,
        "monthly_summary": monthly_summary_df,
        "category_summary": category_summary_df,
        "budget_vs_actual": budget_vs_actual_df,
        "reconciliation": reconciliation_df,
        "issues": issues_df,
        "metrics": metrics,
    }


def generate_charts(
    monthly_summary_df: pd.DataFrame,
    category_summary_df: pd.DataFrame,
    budget_vs_actual_df: pd.DataFrame,
    figures_dir: Path,
) -> None:
    """Create PNG charts matching the Power BI visual requirements."""
    # 1. Monthly Spending Trend Line
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(monthly_summary_df["year_month"], monthly_summary_df["net_spend"], marker="o", linewidth=2.5, color="#1f77b4", label="Actual Net Spend")
    ax.plot(monthly_summary_df["year_month"], monthly_summary_df["total_monthly_budget"], linestyle="--", marker="s", linewidth=2, color="#d62728", label="Monthly Budget")
    for x, y in zip(monthly_summary_df["year_month"], monthly_summary_df["net_spend"]):
        ax.annotate(f"Rs.{y:,.0f}", (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
    ax.set_title("Monthly Net Spend vs. Monthly Budget (2026-01 to 2026-04)")
    ax.set_xlabel("Year-Month")
    ax.set_ylabel("Amount (INR)")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()
    plt.tight_layout()
    fig.savefig(figures_dir / "monthly_spending_trend.png", dpi=150)
    plt.close(fig)

    # 2. Category Pie Chart (Net Spend share)
    pie_df = category_summary_df[category_summary_df["net_spend"] > 0].copy()
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.pie(
        pie_df["net_spend"],
        labels=pie_df["category_name"],
        autopct="%1.1f%%",
        startangle=140,
        pctdistance=0.8,
    )
    ax.set_title("Net Spend Distribution by Category (All Months)")
    plt.tight_layout()
    fig.savefig(figures_dir / "category_spend_pie.png", dpi=150)
    plt.close(fig)

    # 3. Budget Breaches by Category & Month
    breached = budget_vs_actual_df[budget_vs_actual_df["is_breached"] == 1].copy()
    if not breached.empty:
        breached["label"] = breached["year_month"] + " | " + breached["category_name"]
        fig, ax = plt.subplots(figsize=(8.5, 4.5))
        y_pos = range(len(breached))
        ax.barh(y_pos, breached["monthly_budget_limit"], color="#aec7e8", label="Budget Limit")
        ax.barh(y_pos, breached["net_spend"], height=0.45, color="#d62728", label="Actual Net Spend (Breached)")
        ax.set_yticks(list(y_pos))
        ax.set_yticklabels(breached["label"])
        ax.set_xlabel("Amount (INR)")
        ax.set_title("Flagged Budget Breaches (Actual Net Spend > Budget Limit)")
        ax.legend()
        plt.tight_layout()
        fig.savefig(figures_dir / "budget_breaches.png", dpi=150)
        plt.close(fig)


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    raw_expenses = project_root / "data" / "raw" / "expenses_raw.csv"
    raw_budgets = project_root / "data" / "raw" / "monthly_budgets.csv"
    processed_dir = project_root / "data" / "processed"
    figures_dir = project_root / "reports" / "figures"

    result = clean_and_validate_expenses(raw_expenses, raw_budgets, processed_dir, figures_dir)

    print("=== PIPELINE METRICS ===")
    for k, v in result["metrics"].items():
        print(f"{k}: {v}")

    print("\n=== MONTHLY RECONCILIATION ===")
    print(result["reconciliation"].to_string(index=False))

    print("\n=== BUDGET BREACHES (EXCEEDED) ===")
    breaches = result["budget_vs_actual"][result["budget_vs_actual"]["is_breached"] == 1]
    print(breaches[["year_month", "category_name", "monthly_budget_limit", "net_spend", "variance_amount", "utilization_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
