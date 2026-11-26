-- ============================================================================
-- 04_plsql_budget_check.sql
-- Project: Personal Expense Tracker and Budget Dashboard
-- Purpose: PL/SQL Function & Stored Procedure to evaluate monthly budgets
--          and flag budget breaches into BUDGET_BREACH_LOG.
-- ============================================================================

SET SERVEROUTPUT ON SIZE UNLIMITED;

-- Helper Function: Classify breach status based on net spend vs budget limit
CREATE OR REPLACE FUNCTION FN_GET_BUDGET_STATUS (
    p_net_spend       IN NUMBER,
    p_budget_limit    IN NUMBER,
    p_warning_pct     IN NUMBER DEFAULT 85
) RETURN VARCHAR2
IS
    v_util_pct NUMBER;
BEGIN
    IF p_budget_limit IS NULL OR p_budget_limit <= 0 THEN
        RETURN 'WITHIN_BUDGET';
    END IF;

    v_util_pct := (p_net_spend / p_budget_limit) * 100;

    IF p_net_spend > p_budget_limit THEN
        RETURN 'EXCEEDED';
    ELSIF v_util_pct >= p_warning_pct THEN
        RETURN 'WARNING';
    ELSE
        RETURN 'WITHIN_BUDGET';
    END IF;
END FN_GET_BUDGET_STATUS;
/

-- Main Procedure: Evaluates monthly spending per category and logs breaches
CREATE OR REPLACE PROCEDURE PRC_CHECK_MONTHLY_BUDGETS (
    p_year_month IN VARCHAR2 DEFAULT NULL
)
IS
    v_status         VARCHAR2(20);
    v_is_breached    NUMBER(1);
    v_variance       NUMBER(12, 2);
    v_util_pct       NUMBER(7, 2);
    v_alert_msg      VARCHAR2(400);
    v_breach_count   NUMBER := 0;
    v_checked_count  NUMBER := 0;

    CURSOR cur_budget_eval IS
        SELECT
            b.year_month,
            b.category_id,
            c.category_name,
            b.monthly_budget_limit,
            b.warning_threshold_pct,
            NVL(SUM(CASE WHEN f.is_refund = 0 THEN f.amount ELSE 0 END), 0)      AS gross_spend,
            NVL(SUM(CASE WHEN f.is_refund = 1 THEN ABS(f.amount) ELSE 0 END), 0) AS refund_amount,
            NVL(SUM(f.amount), 0)                                                AS net_spend
        FROM DIM_BUDGET b
        JOIN DIM_CATEGORY c ON b.category_id = c.category_id
        LEFT JOIN FACT_EXPENSES f
            ON b.year_month = f.year_month
           AND b.category_id = f.category_id
        WHERE (p_year_month IS NULL OR b.year_month = p_year_month)
        GROUP BY
            b.year_month,
            b.category_id,
            c.category_name,
            b.monthly_budget_limit,
            b.warning_threshold_pct
        ORDER BY b.year_month, b.category_id;
BEGIN
    -- Clear prior log rows for the requested month(s) so re-runs stay idempotent
    IF p_year_month IS NULL THEN
        DELETE FROM BUDGET_BREACH_LOG;
    ELSE
        DELETE FROM BUDGET_BREACH_LOG WHERE year_month = p_year_month;
    END IF;

    DBMS_OUTPUT.PUT_LINE('============================================================');
    DBMS_OUTPUT.PUT_LINE('PL/SQL MONTHLY BUDGET BREACH CHECK REPORT');
    DBMS_OUTPUT.PUT_LINE('============================================================');

    FOR rec IN cur_budget_eval LOOP
        v_checked_count := v_checked_count + 1;
        v_variance := ROUND(rec.net_spend - rec.monthly_budget_limit, 2);
        v_util_pct := ROUND((rec.net_spend / rec.monthly_budget_limit) * 100, 2);
        v_status   := FN_GET_BUDGET_STATUS(rec.net_spend, rec.monthly_budget_limit, rec.warning_threshold_pct);

        IF v_status = 'EXCEEDED' THEN
            v_is_breached  := 1;
            v_breach_count := v_breach_count + 1;
            v_alert_msg := 'ALERT: ' || rec.category_name || ' exceeded budget in ' || rec.year_month ||
                           ' by Rs.' || TO_CHAR(v_variance, 'FM999,990.00') ||
                           ' (' || TO_CHAR(v_util_pct, 'FM990.00') || '% used).';
            DBMS_OUTPUT.PUT_LINE('[BREACH] ' || v_alert_msg);
        ELSIF v_status = 'WARNING' THEN
            v_is_breached := 0;
            v_alert_msg := 'WARNING: ' || rec.category_name || ' reached ' ||
                           TO_CHAR(v_util_pct, 'FM990.00') || '% of budget in ' || rec.year_month || '.';
        ELSE
            v_is_breached := 0;
            v_alert_msg := 'OK: ' || rec.category_name || ' within budget (' ||
                           TO_CHAR(v_util_pct, 'FM990.00') || '% used) in ' || rec.year_month || '.';
        END IF;

        INSERT INTO BUDGET_BREACH_LOG (
            year_month,
            category_id,
            budget_limit,
            gross_spend,
            refund_amount,
            net_spend,
            variance_amount,
            utilization_pct,
            breach_status,
            is_breached,
            alert_message
        ) VALUES (
            rec.year_month,
            rec.category_id,
            rec.monthly_budget_limit,
            rec.gross_spend,
            rec.refund_amount,
            rec.net_spend,
            v_variance,
            v_util_pct,
            v_status,
            v_is_breached,
            v_alert_msg
        );
    END LOOP;

    COMMIT;

    DBMS_OUTPUT.PUT_LINE('------------------------------------------------------------');
    DBMS_OUTPUT.PUT_LINE('Total Budget Rows Checked : ' || v_checked_count);
    DBMS_OUTPUT.PUT_LINE('Total Breaches Flagged    : ' || v_breach_count);
    DBMS_OUTPUT.PUT_LINE('============================================================');
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('ERROR in PRC_CHECK_MONTHLY_BUDGETS: ' || SQLERRM);
        RAISE;
END PRC_CHECK_MONTHLY_BUDGETS;
/

-- Execute budget check across all months (2026-01 to 2026-04)
BEGIN
    PRC_CHECK_MONTHLY_BUDGETS(NULL);
END;
/

-- Inspect flagged breaches stored in BUDGET_BREACH_LOG
SELECT
    year_month,
    c.category_name,
    l.budget_limit,
    l.gross_spend,
    l.refund_amount,
    l.net_spend,
    l.variance_amount,
    l.utilization_pct,
    l.breach_status,
    l.alert_message
FROM BUDGET_BREACH_LOG l
JOIN DIM_CATEGORY c ON l.category_id = c.category_id
WHERE l.is_breached = 1
ORDER BY l.year_month, l.variance_amount DESC;
