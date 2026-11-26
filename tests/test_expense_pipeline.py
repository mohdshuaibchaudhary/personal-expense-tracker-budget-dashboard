"""
Automated pytest suite for Personal Expense Tracker and Budget Dashboard.
Verifies all official acceptance criteria and edge cases:
- Normal expenses
- Uncategorised expenses
- Refund handling (negative and positive raw refund entries)
- Duplicate removal
- Missing values and invalid date quarantine
- Month-end boundary dates (Jan 31, Feb 28, Mar 31, Apr 30)
- Budget exceeded vs. within budget classification
- Monthly total reconciliation against source data
"""

from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from clean_and_analyze import clean_and_validate_expenses  # noqa: E402


def run_pipeline(tmp_path: Path):
    return clean_and_validate_expenses(
        raw_expenses_path=PROJECT_ROOT / "data" / "raw" / "expenses_raw.csv",
        raw_budgets_path=PROJECT_ROOT / "data" / "raw" / "monthly_budgets.csv",
        processed_dir=tmp_path,
        figures_dir=None,
    )


def test_reconciliation_matches_source(tmp_path: Path):
    res = run_pipeline(tmp_path)
    recon = res["reconciliation"]
    assert len(recon) == 4
    assert recon["reconciled_match"].all()
    assert (recon["difference"].abs() < 0.01).all()


def test_duplicates_and_invalid_rows_handled(tmp_path: Path):
    res = run_pipeline(tmp_path)
    metrics = res["metrics"]
    issues = res["issues"]
    clean_df = res["clean_df"]

    assert metrics["duplicates_removed"] == 3
    assert metrics["quarantined_rows"] == 3  # 1 invalid date (TXN0045) + 2 missing amounts (TXN0046, TXN0067)
    assert clean_df["txn_id"].is_unique
    assert "TXN0045" not in set(clean_df["txn_id"])
    assert "TXN0046" not in set(clean_df["txn_id"])
    assert "TXN0067" not in set(clean_df["txn_id"])
    assert set(issues["issue_type"]) >= {
        "DUPLICATE_RECORD",
        "INVALID_DATE",
        "MISSING_OR_INVALID_AMOUNT",
        "MISSING_MERCHANT",
        "UNCATEGORISED_EXPENSE",
    }


def test_refunds_reduce_net_spend(tmp_path: Path):
    res = run_pipeline(tmp_path)
    clean_df = res["clean_df"]
    refunds = clean_df[clean_df["is_refund"] == 1]

    # TXN0013 (-600), TXN0027 (raw +320 with REFUND type -> -320), TXN0054 (-650), TXN0075 (-1200), TXN0089 (-250)
    assert len(refunds) == 5
    assert (refunds["amount"] < 0).all()
    assert (refunds["txn_type"] == "REFUND").all()
    txn27 = refunds.loc[refunds["txn_id"] == "TXN0027", "amount"].iloc[0]
    assert txn27 == -320.0


def test_uncategorised_expenses_preserved(tmp_path: Path):
    res = run_pipeline(tmp_path)
    clean_df = res["clean_df"]
    uncat = clean_df[clean_df["is_uncategorised"] == 1]

    assert len(uncat) == 6
    assert (uncat["category_id"] == 99).all()
    assert (uncat["category_name"] == "Uncategorised").all()


def test_month_end_boundary_dates(tmp_path: Path):
    res = run_pipeline(tmp_path)
    clean_df = res["clean_df"].set_index("txn_id")

    assert clean_df.loc["TXN0021", "year_month"] == "2026-01"
    assert clean_df.loc["TXN0022", "year_month"] == "2026-01"
    assert clean_df.loc["TXN0022", "is_month_end_txn"] == 1

    assert clean_df.loc["TXN0024", "year_month"] == "2026-02"
    assert clean_df.loc["TXN0043", "year_month"] == "2026-02"
    assert clean_df.loc["TXN0043", "is_month_end_txn"] == 1
    assert clean_df.loc["TXN0044", "year_month"] == "2026-02"

    assert clean_df.loc["TXN0065", "year_month"] == "2026-03"
    assert clean_df.loc["TXN0066", "is_month_end_txn"] == 1

    assert clean_df.loc["TXN0087", "year_month"] == "2026-04"
    assert clean_df.loc["TXN0088", "year_month"] == "2026-04"
    assert clean_df.loc["TXN0088", "is_month_end_txn"] == 1


def test_budget_exceeded_and_within_budget_cases(tmp_path: Path):
    res = run_pipeline(tmp_path)
    bva = res["budget_vs_actual"]

    breached = bva[bva["is_breached"] == 1]
    within = bva[bva["breach_status"] == "WITHIN_BUDGET"]

    assert len(breached) > 0
    assert len(within) > 0
    # Verify Shopping in 2026-01 breached (5789 > 4500)
    jan_shop = bva[(bva["year_month"] == "2026-01") & (bva["category_name"] == "Shopping")].iloc[0]
    assert jan_shop["is_breached"] == 1
    assert jan_shop["breach_status"] == "EXCEEDED"
