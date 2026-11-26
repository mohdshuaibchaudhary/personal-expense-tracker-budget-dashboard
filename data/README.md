# Dataset Documentation & Provenance

## Source Declaration
- **Origin:** 100% synthetic dataset self-generated specifically for this B.Tech 2nd-Year HCL Data Analytics project (`Personal Expense Tracker and Budget Dashboard`).
- **Privacy & Compliance:** Contains **zero** real customer, bank, card, UPI, or personal financial data. All transaction IDs, merchants, amounts, and budgets are fictional sample records.

## Raw Files (`data/raw/`)

### 1. `expenses_raw.csv`
Raw bank/wallet transaction export containing intentional data-quality test cases:
- Mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`, `YYYY-MM-DD HH:MM:SS`)
- Month-end boundary dates (`2026-01-31`, `2026-02-28`, `2026-03-31`, `2026-04-30`)
- Uncategorised entries (blank category, `'Unknown'`, `'N/A'`, `'Misc?'`)
- Refund entries (both negative amounts and `REFUND` transaction types)
- Exact duplicate rows (3 intentional duplicates)
- Missing values (missing merchant names, missing/invalid amounts, 1 invalid calendar date `2026-02-30`)

Columns:
- `txn_id`: Transaction identifier
- `txn_date_raw`: Raw date or timestamp string
- `merchant`: Merchant or payee name (may be blank)
- `description`: Transaction narration
- `category_raw`: Raw category label from source export (may be blank/unknown)
- `payment_mode`: `UPI`, `Debit Card`, `Credit Card`, `NetBanking`, `Cash`
- `txn_type_raw`: `EXPENSE`, `REFUND`, or blank
- `amount_raw`: Raw transaction amount in INR (`₹`)

### 2. `monthly_budgets.csv`
Monthly category budget targets (`2026-01` to `2026-04`) used by Python analysis, Oracle `DIM_BUDGET`, PL/SQL `PRC_CHECK_MONTHLY_BUDGETS`, and Power BI.

Columns:
- `budget_id`: Unique budget row ID
- `year_month`: Month in `YYYY-MM` format
- `category_id`: Foreign key matching `DIM_CATEGORY`
- `category_name`: Human-readable category name
- `monthly_budget_limit`: Monthly spending limit in INR (`₹`)
- `warning_threshold_pct`: Warning threshold percentage (default `85`)
