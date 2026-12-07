-- ============================================================================
-- 03_queries_and_views.sql
-- Project: Personal Expense Tracker and Budget Dashboard
-- Purpose: Analytical views and verification queries matching Python & Power BI
-- ============================================================================

-- 1. Monthly Spend Summary View (Net Spend = Gross Spend - Refunds)
CREATE OR REPLACE VIEW VW_MONTHLY_SPEND_SUMMARY AS
SELECT
    f.year_month,
    COUNT(f.txn_id)                                                  AS transaction_count,
    ROUND(SUM(CASE WHEN f.is_refund = 0 THEN f.amount ELSE 0 END), 2) AS gross_spend,
    ROUND(SUM(CASE WHEN f.is_refund = 1 THEN ABS(f.amount) ELSE 0 END), 2) AS refund_amount,
    ROUND(SUM(f.amount), 2)                                          AS net_spend,
    ROUND(SUM(CASE WHEN f.is_uncategorised = 1 THEN f.amount ELSE 0 END), 2) AS uncategorised_spend,
    SUM(f.is_month_end_txn)                                          AS month_end_txn_count,
    b.total_monthly_budget,
    ROUND(SUM(f.amount) - b.total_monthly_budget, 2)                 AS budget_variance,
    ROUND((SUM(f.amount) / b.total_monthly_budget) * 100, 2)         AS utilization_pct
FROM FACT_EXPENSES f
JOIN (
    SELECT year_month, SUM(monthly_budget_limit) AS total_monthly_budget
    FROM DIM_BUDGET
    GROUP BY year_month
) b ON f.year_month = b.year_month
GROUP BY f.year_month, b.total_monthly_budget
ORDER BY f.year_month;

-- 2. Category Spend Summary View (Feeds Category Pie Chart & Drill-Down)
CREATE OR REPLACE VIEW VW_CATEGORY_SPEND AS
SELECT
    f.year_month,
    c.category_id,
    c.category_name,
    c.category_type,
    COUNT(f.txn_id)                                                  AS transaction_count,
    ROUND(SUM(CASE WHEN f.is_refund = 0 THEN f.amount ELSE 0 END), 2) AS gross_spend,
    ROUND(SUM(CASE WHEN f.is_refund = 1 THEN ABS(f.amount) ELSE 0 END), 2) AS refund_amount,
    ROUND(SUM(f.amount), 2)                                          AS net_spend
FROM FACT_EXPENSES f
JOIN DIM_CATEGORY c ON f.category_id = c.category_id
GROUP BY f.year_month, c.category_id, c.category_name, c.category_type;

-- 3. Budget vs Actual View (Consistent with PL/SQL Breach Logic)
CREATE OR REPLACE VIEW VW_BUDGET_VS_ACTUAL AS
SELECT
    b.year_month,
    c.category_id,
    c.category_name,
    b.monthly_budget_limit,
    b.warning_threshold_pct,
    NVL(SUM(CASE WHEN f.is_refund = 0 THEN f.amount ELSE 0 END), 0)       AS gross_spend,
    NVL(SUM(CASE WHEN f.is_refund = 1 THEN ABS(f.amount) ELSE 0 END), 0)  AS refund_amount,
    NVL(SUM(f.amount), 0)                                                 AS net_spend,
    ROUND(NVL(SUM(f.amount), 0) - b.monthly_budget_limit, 2)              AS variance_amount,
    ROUND((NVL(SUM(f.amount), 0) / b.monthly_budget_limit) * 100, 2)      AS utilization_pct,
    CASE
        WHEN NVL(SUM(f.amount), 0) > b.monthly_budget_limit THEN 'EXCEEDED'
        WHEN (NVL(SUM(f.amount), 0) / b.monthly_budget_limit) * 100 >= b.warning_threshold_pct THEN 'WARNING'
        ELSE 'WITHIN_BUDGET'
    END AS breach_status,
    CASE
        WHEN NVL(SUM(f.amount), 0) > b.monthly_budget_limit THEN 1
        ELSE 0
    END AS is_breached
FROM DIM_BUDGET b
JOIN DIM_CATEGORY c ON b.category_id = c.category_id
LEFT JOIN FACT_EXPENSES f
    ON b.year_month = f.year_month
   AND b.category_id = f.category_id
GROUP BY b.year_month, c.category_id, c.category_name, b.monthly_budget_limit, b.warning_threshold_pct;

-- 4. Month-End Boundary Audit View
CREATE OR REPLACE VIEW VW_MONTH_END_TRANSACTIONS AS
SELECT
    f.txn_id,
    f.txn_date,
    f.year_month,
    d.is_month_end,
    c.category_name,
    f.merchant,
    f.txn_type,
    f.amount
FROM FACT_EXPENSES f
JOIN DIM_DATE d ON f.date_key = d.date_key
JOIN DIM_CATEGORY c ON f.category_id = c.category_id
WHERE f.is_month_end_txn = 1
ORDER BY f.txn_date, f.txn_id;

-- 5. Uncategorised Expenses Audit View
CREATE OR REPLACE VIEW VW_UNCATEGORISED_AUDIT AS
SELECT
    txn_id,
    txn_date,
    year_month,
    merchant,
    description,
    payment_mode,
    amount
FROM FACT_EXPENSES
WHERE is_uncategorised = 1
ORDER BY txn_date, txn_id;

-- ============================================================================
-- Verification Queries (Run after data load)
-- ============================================================================

-- Q1: Monthly Spend & Budget Summary
SELECT * FROM VW_MONTHLY_SPEND_SUMMARY ORDER BY year_month;

-- Q2: All Budget Breaches (EXCEEDED)
SELECT year_month, category_name, monthly_budget_limit, net_spend, variance_amount, utilization_pct
FROM VW_BUDGET_VS_ACTUAL
WHERE is_breached = 1
ORDER BY year_month, variance_amount DESC;

-- Q3: Payment Mode Breakdown
SELECT
    payment_mode,
    COUNT(*) AS txn_count,
    ROUND(SUM(amount), 2) AS net_spend
FROM FACT_EXPENSES
GROUP BY payment_mode
ORDER BY net_spend DESC;

-- Q4: Refund Verification Check
SELECT txn_id, txn_date, year_month, merchant, amount
FROM FACT_EXPENSES
WHERE is_refund = 1
ORDER BY txn_date;

-- Q5: Month-End Boundary Verification Check
SELECT * FROM VW_MONTH_END_TRANSACTIONS;
