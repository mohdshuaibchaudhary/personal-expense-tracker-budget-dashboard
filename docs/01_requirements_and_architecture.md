# Task 1: Requirements, KPI Definitions, Business Rules & Architecture

**Project Title:** Personal Expense Tracker and Budget Dashboard  
**Domain:** Banking and Finance  
**Repository Name:** `personal-expense-tracker-budget-dashboard`  
**Dataset Provenance:** 100% synthetic (self-generated sample transactions for educational and analytics demonstration; **never** real customer or bank data).

---

## 1. Problem Statement

Individuals and retail banking customers frequently struggle to track day-to-day spending across multiple payment modes (UPI, Debit Card, Credit Card, NetBanking, Cash). Raw transaction exports often suffer from inconsistent date formats, missing merchant names, uncategorised entries, duplicate rows, and refund credits mixed with regular purchases. Without a unified data pipeline, monthly totals can be miscalculated, month-end boundary transactions can land in the wrong billing period, and budget overspending is noticed only after the month ends.

This project builds an end-to-end **Personal Expense Tracker and Budget Dashboard** using **Python**, **Oracle SQL & PL/SQL**, and **Power BI**:
1. **Python** cleans, validates, deduplicates, categorises, handles refunds and month-end boundary dates, reconciles totals against the source CSV, and generates a data-quality report.
2. **Oracle SQL** stores the cleaned data in a Star Schema (`DIM_CATEGORY`, `DIM_DATE`, `DIM_BUDGET`, `FACT_EXPENSES`, `BUDGET_BREACH_LOG`) and exposes analytical views.
3. **Oracle PL/SQL** runs automated monthly budget checks (`PRC_CHECK_MONTHLY_BUDGETS`) and flags budget breaches in `BUDGET_BREACH_LOG`.
4. **Power BI** visualizes monthly spending KPIs, a category pie chart, a monthly spending trend line, budget vs. actual variance, slicers, and drill-down pages.

---

## 2. Consistent Business Rules (Single Source of Truth)

All calculations in **Python**, **Oracle SQL / PL/SQL**, and **Power BI (DAX)** follow these exact rules:

| Rule Area | Standardized Business Rule |
|---|---|
| **Expense vs. Refund** | `txn_type = 'EXPENSE'` has positive `amount > 0` and `is_refund = 0`. `txn_type = 'REFUND'` has negative `amount < 0` and `is_refund = 1`. |
| **Gross Spend** | Sum of `amount` where `txn_type = 'EXPENSE'` (`is_refund = 0`). |
| **Total Refunds** | Sum of `ABS(amount)` where `txn_type = 'REFUND'` (`is_refund = 1`). |
| **Net Spend** | `SUM(amount)` across all valid transactions (`Gross Spend - Total Refunds`). Used for monthly totals and budget checks. |
| **Uncategorised Expenses** | Transactions whose raw category is blank/null/unknown and whose merchant/description does not match a known category keyword are mapped to `category_id = 99` (`Uncategorised`) with `is_uncategorised = 1`. They are **included** in Net Spend so totals always reconcile. |
| **Month-End Boundary Dates** | Raw dates (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`, or `YYYY-MM-DD HH:MM:SS`) are standardized to calendar date `txn_date` (`YYYY-MM-DD`) and `year_month` (`YYYY-MM`). `2026-01-31` belongs strictly to `2026-01`; `2026-02-28` belongs strictly to `2026-02`; `2026-03-31` belongs strictly to `2026-03`; `2026-04-30` belongs strictly to `2026-04`. |
| **Duplicate Records** | Exact duplicates (same `txn_id`, `txn_date`, `merchant`, `amount_raw`, `payment_mode`) are removed (`keep='first'`) and logged to `data/processed/data_quality_issues.csv`. |
| **Missing Values** | Rows with missing/non-numeric `amount_raw` or unparseable `txn_date` are quarantined to `data/processed/data_quality_issues.csv` (cannot be summed). Rows with missing `merchant` are filled with `'Unknown Merchant'` and kept. |
| **Budget Breach Rule** | Evaluated per `(year_month, category_id)`:<br>- `EXCEEDED` (`is_breached = 1`): `net_spend > monthly_budget_limit`<br>- `WARNING` (`is_breached = 0`): `net_spend >= 0.85 * monthly_budget_limit` and `<= monthly_budget_limit`<br>- `WITHIN_BUDGET` (`is_breached = 0`): `net_spend < 0.85 * monthly_budget_limit` |

---

## 3. KPI Definitions

| KPI Name | Formula / Definition | Where Computed |
|---|---|---|
| **Net Spend (₹)** | `SUM(amount)` (`Gross Spend - Total Refunds`) | Python, Oracle, Power BI |
| **Gross Spend (₹)** | `SUM(CASE WHEN is_refund = 0 THEN amount ELSE 0 END)` | Python, Oracle, Power BI |
| **Total Refunds (₹)** | `SUM(CASE WHEN is_refund = 1 THEN ABS(amount) ELSE 0 END)` | Python, Oracle, Power BI |
| **Monthly Budget (₹)** | `SUM(monthly_budget_limit)` for the selected month/categories | Oracle (`DIM_BUDGET`), Power BI |
| **Budget Variance (₹)** | `Net Spend - Monthly Budget` (positive = over budget, negative = saved) | Python, Oracle PL/SQL, Power BI |
| **Budget Utilization (%)** | `(Net Spend / Monthly Budget) * 100` | Python, Oracle PL/SQL, Power BI |
| **Budget Breach Count** | Count of `(year_month, category_id)` pairs where `is_breached = 1` | Oracle PL/SQL (`BUDGET_BREACH_LOG`), Power BI |
| **Uncategorised Spend (₹)** | `SUM(amount)` where `is_uncategorised = 1` | Python, Oracle, Power BI |
| **Transaction Count** | `COUNT(txn_id)` (valid cleaned transactions) | Python, Oracle, Power BI |

---

## 4. End-to-End Architecture

```text
[1. Raw Source CSV]
  data/raw/expenses_raw.csv  (synthetic data + test edge cases)
  data/raw/monthly_budgets.csv
         |
         v
[2. Python ETL & Validation]  (src/clean_and_analyze.py)
  - Parse mixed date formats & validate month-end boundaries
  - Deduplicate exact duplicates & quarantine invalid rows
  - Standardize refunds as negative amounts
  - Rule-based expense categorisation + 'Uncategorised' fallback
  - Reconcile valid source totals vs cleaned totals
  - Export Oracle-ready CSVs + summary JSON/CSVs + Data Quality Report
         |
         v
[3. Oracle Database Star Schema & PL/SQL]  (sql/*.sql)
  - DDL: DIM_CATEGORY, DIM_DATE, DIM_BUDGET, FACT_EXPENSES, BUDGET_BREACH_LOG
  - Data Loading: SQL*Loader control files / INSERT scripts
  - Analytical Views: VW_MONTHLY_SPEND_SUMMARY, VW_CATEGORY_SPEND, VW_BUDGET_VS_ACTUAL
  - PL/SQL Procedure: PRC_CHECK_MONTHLY_BUDGETS (flags EXCEEDED / WARNING / WITHIN_BUDGET)
         |
         v
[4. Power BI Dashboard]  (powerbi/)
  - Connects to Oracle Views or cleaned CSVs (Star Schema model)
  - Visuals: KPI Cards, Category Pie Chart, Monthly Spending Trend Line,
             Budget vs Actual Table with Breach Badges, Payment Mode Breakdown
  - Interactivity: Year-Month, Category, Payment Mode slicers + Drill-down
```

---

## 5. Star Schema & Standardized Naming

| Table Name | Type | Primary Key | Key Columns |
|---|---|---|---|
| `DIM_CATEGORY` | Dimension | `category_id` | `category_id`, `category_name`, `category_type`, `description` |
| `DIM_DATE` | Dimension | `date_key` | `date_key` (`YYYYMMDD`), `full_date`, `day_num`, `month_num`, `month_name`, `year_num`, `year_month` (`YYYY-MM`), `quarter_label`, `is_weekend`, `is_month_end` |
| `DIM_BUDGET` | Dimension | `budget_id` | `budget_id`, `year_month`, `category_id`, `monthly_budget_limit`, `warning_threshold_pct` |
| `FACT_EXPENSES` | Fact | `txn_id` | `txn_id`, `date_key`, `txn_date`, `year_month`, `category_id`, `merchant`, `description`, `payment_mode`, `txn_type`, `amount`, `is_refund`, `is_uncategorised`, `is_month_end_txn` |
| `BUDGET_BREACH_LOG` | Audit/Flag | `log_id` | `log_id`, `run_timestamp`, `year_month`, `category_id`, `budget_limit`, `gross_spend`, `refund_amount`, `net_spend`, `variance_amount`, `utilization_pct`, `breach_status`, `is_breached`, `alert_message` |

---

## 6. Official Acceptance Criteria Traceability

| # | Acceptance Criterion | How Satisfied |
|---|---|---|
| 1 | Monthly totals must match the source data | Automated reconciliation check in `src/clean_and_analyze.py` & `tests/test_expense_pipeline.py` |
| 2 | Budget breaches must be flagged through PL/SQL | `PRC_CHECK_MONTHLY_BUDGETS` in `sql/04_plsql_budget_check.sql` logs breaches to `BUDGET_BREACH_LOG` |
| 3 | Power BI must contain a category pie chart | Visual 1 on Main Dashboard page (`Net Spend by Category`) |
| 4 | Power BI must contain a monthly spending trend line | Visual 2 on Main Dashboard page (`Monthly Net Spend vs Budget Trend`) |
| 5 | Handle uncategorised expenses | Mapped to `Uncategorised` (`category_id = 99`, `is_uncategorised = 1`) and tracked separately |
| 6 | Handle refund entries correctly | Stored as negative `amount` (`is_refund = 1`), reducing `Net Spend` consistently everywhere |
| 7 | Handle month-end boundary dates correctly | `2026-01-31`, `2026-02-28`, `2026-03-31`, `2026-04-30` tested explicitly and assigned to exact calendar `year_month` |
