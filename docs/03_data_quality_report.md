# Data Quality Report

**Source File:** `data/raw/expenses_raw.csv` (100% synthetic sample dataset)  
**Cleaned Output:** `data/processed/fact_expenses_clean.csv`  
**Audit Log:** `data/processed/data_quality_issues.csv`  
**Pipeline Script:** `src/clean_and_analyze.py`

---

## 1. Executive Data Quality Summary

| Metric | Count / Value | Notes |
|---|---:|---|
| Raw input rows | `92` | Includes intentional quality & boundary test cases |
| Exact duplicate rows removed | `3` | `TXN0012`, `TXN0034`, `TXN0058` (first occurrence retained) |
| Invalid rows quarantined | `3` | `TXN0045` (invalid date), `TXN0046` & `TXN0067` (missing amount) |
| Valid cleaned transactions | `86` | Loaded into `fact_expenses_clean.csv` & Oracle `FACT_EXPENSES` |
| Missing merchant values imputed | `2` | `TXN0036`, `TXN0083` imputed as `'Unknown Merchant'` (kept in totals) |
| Uncategorised expenses flagged | `6` | Mapped to `category_id = 99` (`Uncategorised`) |
| Refund entries standardized | `5` | Converted to negative `amount` (`is_refund = 1`) |
| Month-end boundary transactions | `9` | Verified on `2026-01-31`, `2026-02-28`, `2026-03-31`, `2026-04-30` |
| Monthly Reconciliation Status | `PASS (4/4 months)` | `0.00` variance across all 4 months |

---

## 2. Detailed Issue Breakdown

### A. Duplicate Records Removed (`3` rows)
- **Row 14 (`TXN0012`)**: Exact duplicate of `2026-01-20` BookMyShow (`₹720.00`) — removed.
- **Row 37 (`TXN0034`)**: Exact duplicate of `2026-02-18` DMart (`₹1,950.00`) — removed.
- **Row 62 (`TXN0058`)**: Exact duplicate of `2026-03-20` Flipkart (`₹1,799.00`) — removed.

### B. Quarantined Invalid Records (`3` rows)
- **Row 48 (`TXN0045`)**: Date `'2026-02-30'` is an impossible calendar date — quarantined (`INVALID_DATE`).
- **Row 49 (`TXN0046`)**: Blank `amount_raw` — quarantined (`MISSING_OR_INVALID_AMOUNT`).
- **Row 71 (`TXN0067`)**: Blank `amount_raw` — quarantined (`MISSING_OR_INVALID_AMOUNT`).

### C. Imputed Missing Merchants (`2` rows retained)
- **Row 39 (`TXN0036`)** (`₹780.00`) and **Row 87 (`TXN0083`)** (`₹620.00`) had blank `merchant` fields. Both were imputed to `'Unknown Merchant'` so valid spend amounts are never lost.

### D. Uncategorised Expenses (`6` rows — `₹4,040.00` total)
- `TXN0016` (`Local Cash Vendor`, blank category, `₹450.00`)
- `TXN0020` (`XYZ Corner Shop`, `'Unknown'`, `₹520.00`)
- `TXN0036` (`Unknown Merchant`, `'N/A'`, `₹780.00`)
- `TXN0061` (`Local Hardware`, `'Misc?'`, `₹950.00`)
- `TXN0062` (`Unknown Merchant`, blank category, `₹720.00`)
- `TXN0083` (`Unknown Merchant`, blank category, `₹620.00`)

All 6 are preserved under `Uncategorised` (`category_id = 99`, `is_uncategorised = 1`) and monitored against a `₹1,500/month` budget limit.

### E. Refund Entries (`5` rows — `₹3,020.00` total credited)
- `TXN0013` (`2026-01-21`, Amazon India): `-₹600.00`
- `TXN0027` (`2026-02-05`, Swiggy): raw `+320.00` with `txn_type_raw = REFUND` → standardized to `-₹320.00`
- `TXN0054` (`2026-03-14`, BookMyShow): `-₹650.00`
- `TXN0075` (`2026-04-13`, Myntra): `-₹1,200.00`
- `TXN0089` (`2026-04-26`, Zomato): blank `txn_type_raw` with `-250.00` → standardized to `REFUND`, `-₹250.00`

### F. Month-End Boundary Date Verification (`9` rows)
Mixed raw formats (`31/01/2026`, `2026-01-31 23:55:00`, `2026-02-28 23:59:00`, `28/02/2026`, `31-03-2026`, `2026-04-30 23:58:00`, `30/04/2026`) all parsed strictly to their exact calendar `year_month` without spilling into the next month.

---

## 3. Source-to-Target Monthly Reconciliation

| Year-Month | Valid Source Net Spend (₹) | Cleaned Net Spend (₹) | Difference (₹) | Status |
|---|---:|---:|---:|---|
| `2026-01` | `32,576.00` | `32,576.00` | `0.00` | PASS |
| `2026-02` | `30,958.00` | `30,958.00` | `0.00` | PASS |
| `2026-03` | `32,606.00` | `32,606.00` | `0.00` | PASS |
| `2026-04` | `33,217.00` | `33,217.00` | `0.00` | PASS |
| **Total** | **`1,29,357.00`** | **`1,29,357.00`** | **`0.00`** | **PASS** |
