# Star Schema & ER Diagram

## 1. Star Schema Design Overview

The Oracle database and Power BI semantic model share a unified **Star Schema** centered on `FACT_EXPENSES`, surrounded by three dimension tables (`DIM_CATEGORY`, `DIM_DATE`, `DIM_BUDGET`) and one PL/SQL audit table (`BUDGET_BREACH_LOG`).

```mermaid
erDiagram
    DIM_CATEGORY ||--o{ FACT_EXPENSES : "categorises (category_id)"
    DIM_DATE ||--o{ FACT_EXPENSES : "dated on (date_key)"
    DIM_CATEGORY ||--o{ DIM_BUDGET : "budgets for (category_id)"
    DIM_CATEGORY ||--o{ BUDGET_BREACH_LOG : "flags (category_id)"

    DIM_CATEGORY {
        NUMBER category_id PK
        VARCHAR2 category_name
        VARCHAR2 category_type
        VARCHAR2 description
    }

    DIM_DATE {
        NUMBER date_key PK
        DATE full_date
        NUMBER day_num
        NUMBER month_num
        VARCHAR2 month_name
        NUMBER year_num
        CHAR year_month
        VARCHAR2 quarter_label
        NUMBER is_weekend
        NUMBER is_month_end
    }

    DIM_BUDGET {
        NUMBER budget_id PK
        CHAR year_month
        NUMBER category_id FK
        NUMBER monthly_budget_limit
        NUMBER warning_threshold_pct
        TIMESTAMP created_at
    }

    FACT_EXPENSES {
        VARCHAR2 txn_id PK
        NUMBER date_key FK
        DATE txn_date
        CHAR year_month
        NUMBER category_id FK
        VARCHAR2 merchant
        VARCHAR2 description
        VARCHAR2 payment_mode
        VARCHAR2 txn_type
        NUMBER amount
        NUMBER is_refund
        NUMBER is_uncategorised
        NUMBER is_month_end_txn
        VARCHAR2 source_file
    }

    BUDGET_BREACH_LOG {
        NUMBER log_id PK
        TIMESTAMP run_timestamp
        CHAR year_month
        NUMBER category_id FK
        NUMBER budget_limit
        NUMBER gross_spend
        NUMBER refund_amount
        NUMBER net_spend
        NUMBER variance_amount
        NUMBER utilization_pct
        VARCHAR2 breach_status
        NUMBER is_breached
        VARCHAR2 alert_message
    }
```

---

## 2. Cardinality & Key Relationships

| Parent Table | Child Table | Join Key | Cardinality | Purpose |
|---|---|---|---|---|
| `DIM_CATEGORY` | `FACT_EXPENSES` | `category_id` | `1 : Many` | Roll up transactions by category & category type (`Fixed`, `Essential`, `Discretionary`, `Review Needed`) |
| `DIM_DATE` | `FACT_EXPENSES` | `date_key` | `1 : Many` | Accurate monthly slicing and `is_month_end` boundary filtering |
| `DIM_CATEGORY` | `DIM_BUDGET` | `category_id` | `1 : Many` | Store monthly budget targets per category (`2026-01` to `2026-04`) |
| `DIM_CATEGORY` | `BUDGET_BREACH_LOG` | `category_id` | `1 : Many` | Store PL/SQL `PRC_CHECK_MONTHLY_BUDGETS` breach audit records |
