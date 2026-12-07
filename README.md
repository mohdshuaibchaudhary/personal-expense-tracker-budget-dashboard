# Personal Expense Tracker and Budget Dashboard

**Domain:** Banking and Finance | **Track:** HCL Data Analytics Project (B.Tech CSE 2nd Year)  
**GitHub Repository:** https://github.com/mohdshuaibchaudhary/personal-expense-tracker-budget-dashboard

An end-to-end financial analytics pipeline using **Python**, **Oracle SQL / PL/SQL**, and **Power BI** to clean raw expense exports, handle refunds and month-end boundary dates, reconcile monthly totals, flag budget breaches via PL/SQL, and visualize spending trends.

> **Dataset Provenance:** All datasets in `data/raw/` are **100% synthetic** sample records created strictly for educational and portfolio demonstration. They do **not** represent real customer or bank data.

---

## Project Highlights & Acceptance Criteria

| Criterion | Implementation | Status |
|---|---|---|
| Monthly totals match source data | Automated reconciliation in `src/clean_and_analyze.py` (`0.00` variance across all 4 months) & `pytest` | Verified |
| Budget breaches flagged via PL/SQL | `PRC_CHECK_MONTHLY_BUDGETS` + `FN_GET_BUDGET_STATUS` logging into `BUDGET_BREACH_LOG` (`8` breaches) | Verified (Oracle Live SQL) |
| Category pie chart in Power BI | `pieChart` visual + DAX measures in `powerbi/Personal_Expense_Tracker_Dashboard.pbix` | Verified |
| Monthly spending trend line | `lineChart` visual + generated verification plot in `Personal_Expense_Tracker_Dashboard.pbix` | Verified |
| Handle uncategorised expenses | Mapped to `Uncategorised` (`category_id = 99`, `is_uncategorised = 1`) and tracked in KPIs & views | Verified |
| Handle refund entries correctly | Standardized as negative `amount` (`is_refund = 1`), reducing `Net Spend` everywhere | Verified |
| Handle month-end boundary dates | Mixed formats & `23:55`/`23:59` timestamps on `Jan 31`, `Feb 28`, `Mar 31`, `Apr 30` verified | Verified |

---

## Key Verified Metrics (Jan 2026 – Apr 2026)

- **Raw Input Rows:** `92` → **Duplicates Removed:** `3` → **Invalid Rows Quarantined:** `3` → **Valid Cleaned Rows:** `86`
- **Gross Spend:** `₹1,32,377.00` | **Refunds Credited (`5` txns):** `₹3,020.00` | **Net Spend:** `₹1,29,357.00`
- **Monthly Net Spend:** `2026-01`: `₹32,576.00` | `2026-02`: `₹30,958.00` | `2026-03`: `₹32,606.00` | `2026-04`: `₹33,217.00`
- **Budget Breaches Flagged:** `8` out of `36` category-month budgets (`EXCEEDED`)

---

## Repository Structure

```text
personal-expense-tracker-budget-dashboard/
├── data/
│   ├── raw/
│   │   ├── expenses_raw.csv              # 92 synthetic transactions + edge cases
│   │   └── monthly_budgets.csv           # 36 monthly category budget targets
│   ├── processed/                        # Cleaned Star Schema CSVs & summaries
│   └── README.md
├── docs/
│   ├── 01_requirements_and_architecture.md
│   ├── 02_star_schema_diagram.md
│   ├── 03_data_quality_report.md
│   ├── 04_business_insights_summary.md
│   └── 05_demo_video_script_and_checklist.md
├── notebooks/
│   └── personal_expense_analysis.ipynb
├── powerbi/
│   ├── dax_measures.dax                  # Copy-paste DAX measures
│   ├── Personal_Expense_Tracker_Dashboard.pbix  # Genuine Power BI Desktop file
│   └── POWERBI_BUILD_GUIDE.md            # Step-by-step .pbix build guide
├── reports/
│   ├── figures/                          # Matplotlib verification charts
│   └── Personal_Expense_Tracker_Project_Report.pdf
├── sql/
│   ├── 01_ddl_tables.sql                 # Star schema DDL
│   ├── 02_load_seed_data.sql             # Generated Oracle INSERT script
│   ├── 03_queries_and_views.sql          # 5 analytical views & check queries
│   ├── 04_plsql_budget_check.sql         # PL/SQL budget breach checker
│   ├── sqlldr/fact_expenses.ctl          # SQL*Loader control file
│   ├── run_all_oracle.sql                # Master SQL*Plus runner
│   └── README_ORACLE_EXECUTION.md
├── src/
│   ├── clean_and_analyze.py              # Main Python ETL & analysis pipeline
│   ├── generate_oracle_inserts.py        # Generates Oracle INSERTs from cleaned CSVs
│   └── generate_project_report.py        # Builds PDF project report
├── tests/
│   └── test_expense_pipeline.py          # Automated pytest suite (6 tests)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Quick Start (How to Run)

### 1. Python Pipeline & Automated Tests
```powershell
# Install dependencies (if not using Anaconda base)
pip install -r requirements.txt

# Run cleaning, reconciliation, and chart generation
python src/clean_and_analyze.py

# Run automated pytest verification suite
python -m pytest -v tests/test_expense_pipeline.py
```

### 2. Oracle SQL & PL/SQL
See [`sql/README_ORACLE_EXECUTION.md`](sql/README_ORACLE_EXECUTION.md) to run `01_ddl_tables.sql` → `02_load_seed_data.sql` → `03_queries_and_views.sql` → `04_plsql_budget_check.sql` in **Oracle Live SQL** (`livesql.oracle.com`) or local **Oracle XE / SQL Developer**.

### 3. Power BI Dashboard
Follow [`powerbi/POWERBI_BUILD_GUIDE.md`](powerbi/POWERBI_BUILD_GUIDE.md) and paste [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) into Power BI Desktop to generate `Personal_Expense_Tracker_Dashboard.pbix`.
