"""
Generates sql/02_load_seed_data.sql directly from data/processed/*.csv
so Oracle SQL Developer and Oracle Live SQL users can load the exact cleaned dataset
with a single script (no external file path configuration needed).
"""

from pathlib import Path
import pandas as pd


def sql_str(val: object) -> str:
    text = str(val).replace("'", "''")
    return f"'{text}'"


def generate_seed_sql(project_root: Path) -> Path:
    processed = project_root / "data" / "processed"
    out_path = project_root / "sql" / "02_load_seed_data.sql"

    dim_cat = pd.read_csv(processed / "dim_category.csv")
    dim_date = pd.read_csv(processed / "dim_date.csv")
    dim_budget = pd.read_csv(processed / "dim_budget.csv")
    fact_exp = pd.read_csv(processed / "fact_expenses_clean.csv")

    lines = [
        "-- ============================================================================",
        "-- 02_load_seed_data.sql (Auto-generated from data/processed/*.csv)",
        "-- Project: Personal Expense Tracker and Budget Dashboard",
        "-- Compatible with: Oracle XE / SQL Developer / Oracle Live SQL",
        "-- ============================================================================",
        "",
        "SET DEFINE OFF;",
        "",
        "-- 1. Load DIM_CATEGORY",
    ]

    for _, r in dim_cat.iterrows():
        lines.append(
            f"INSERT INTO DIM_CATEGORY (category_id, category_name, category_type, description) "
            f"VALUES ({int(r['category_id'])}, {sql_str(r['category_name'])}, {sql_str(r['category_type'])}, {sql_str(r['description'])});"
        )

    lines.append("\n-- 2. Load DIM_DATE")
    for _, r in dim_date.iterrows():
        lines.append(
            f"INSERT INTO DIM_DATE (date_key, full_date, day_num, month_num, month_name, year_num, year_month, quarter_label, is_weekend, is_month_end) "
            f"VALUES ({int(r['date_key'])}, DATE '{r['full_date']}', {int(r['day_num'])}, {int(r['month_num'])}, "
            f"{sql_str(r['month_name'])}, {int(r['year_num'])}, {sql_str(r['year_month'])}, {sql_str(r['quarter_label'])}, "
            f"{int(r['is_weekend'])}, {int(r['is_month_end'])});"
        )

    lines.append("\n-- 3. Load DIM_BUDGET")
    for _, r in dim_budget.iterrows():
        lines.append(
            f"INSERT INTO DIM_BUDGET (budget_id, year_month, category_id, monthly_budget_limit, warning_threshold_pct) "
            f"VALUES ({int(r['budget_id'])}, {sql_str(r['year_month'])}, {int(r['category_id'])}, "
            f"{float(r['monthly_budget_limit']):.2f}, {float(r['warning_threshold_pct']):.2f});"
        )

    lines.append("\n-- 4. Load FACT_EXPENSES")
    for _, r in fact_exp.iterrows():
        lines.append(
            f"INSERT INTO FACT_EXPENSES (txn_id, date_key, txn_date, year_month, category_id, merchant, description, "
            f"payment_mode, txn_type, amount, is_refund, is_uncategorised, is_month_end_txn, source_file) "
            f"VALUES ({sql_str(r['txn_id'])}, {int(r['date_key'])}, DATE '{r['txn_date']}', {sql_str(r['year_month'])}, "
            f"{int(r['category_id'])}, {sql_str(r['merchant'])}, {sql_str(r['description'])}, "
            f"{sql_str(r['payment_mode'])}, {sql_str(r['txn_type'])}, {float(r['amount']):.2f}, "
            f"{int(r['is_refund'])}, {int(r['is_uncategorised'])}, {int(r['is_month_end_txn'])}, {sql_str(r['source_file'])});"
        )

    lines.append("\nCOMMIT;\n")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    generated = generate_seed_sql(root)
    print(f"Generated {generated}")
