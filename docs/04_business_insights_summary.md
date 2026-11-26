# Business Insights Summary

**Analysis Period:** January 2026 – April 2026 (`2026-01` to `2026-04`)  
**Total Transactions Analysed:** `86` valid cleaned transactions (`81` expenses, `5` refunds)  
**Dataset Note:** Results below are computed from our 100% synthetic dataset and verified via Python (`src/clean_and_analyze.py`) and `pytest`.

---

## 1. Headline Financial KPIs

| Metric | 4-Month Total / Average |
|---|---:|
| **Total Gross Spend** | `₹1,32,377.00` |
| **Total Refunds Credited** | `₹3,020.00` (`2.28%` of Gross Spend) |
| **Total Net Spend** | `₹1,29,357.00` |
| **Average Monthly Net Spend** | `₹32,339.25` |
| **Total Combined Budget (4 Months)** | `₹1,48,000.00` (`₹37,000/month`) |
| **Overall Budget Variance** | `-₹18,643.00` (`87.40%` overall utilization) |
| **Category-Month Breaches (`EXCEEDED`)** | `8` out of `36` category-month budgets |

---

## 2. Monthly Spending Trend

| Month | Txns | Gross Spend (₹) | Refunds (₹) | Net Spend (₹) | Monthly Budget (₹) | Utilization (%) |
|---|---:|---:|---:|---:|---:|---:|
| `2026-01` | 23 | 33,176.00 | 600.00 | 32,576.00 | 37,000.00 | 88.04% |
| `2026-02` | 21 | 31,278.00 | 320.00 | 30,958.00 | 37,000.00 | 83.67% |
| `2026-03` | 20 | 33,256.00 | 650.00 | 32,606.00 | 37,000.00 | 88.12% |
| `2026-04` | 22 | 34,667.00 | 1,450.00 | 33,217.00 | 37,000.00 | 89.78% |

- **Observation:** Total monthly net spending remains under the overall `₹37,000/month` ceiling every month, peaking in **April 2026 (`₹33,217.00`, `89.78%`)** and dipping in **February 2026 (`₹30,958.00`, `83.67%`)**.
- **Why Category-Level Tracking Matters:** Even though overall monthly spending looks safe (`83%–90%`), **category-level budgets were breached 8 times**, proving that total-level monitoring hides discretionary overspending.

---

## 3. Category Spend Distribution (4-Month Net Spend)

| Rank | Category | Txns | Gross Spend (₹) | Refunds (₹) | Net Spend (₹) | Share of Net Spend |
|---:|---|---:|---:|---:|---:|---:|
| 1 | `Rent & Housing` | 4 | 48,000.00 | 0.00 | 48,000.00 | 37.11% |
| 2 | `Groceries` | 13 | 19,200.00 | 0.00 | 19,200.00 | 14.84% |
| 3 | `Shopping` | 9 | 17,718.00 | 1,800.00 | 15,918.00 | 12.31% |
| 4 | `Food & Dining` | 17 | 12,620.00 | 570.00 | 12,050.00 | 9.32% |
| 5 | `Utilities & Bills` | 10 | 10,074.00 | 0.00 | 10,074.00 | 7.79% |
| 6 | `Transport & Fuel` | 12 | 8,150.00 | 0.00 | 8,150.00 | 6.30% |
| 7 | `Entertainment` | 10 | 7,645.00 | 650.00 | 6,995.00 | 5.41% |
| 8 | `Healthcare` | 5 | 4,930.00 | 0.00 | 4,930.00 | 3.81% |
| 9 | `Uncategorised` | 6 | 4,040.00 | 0.00 | 4,040.00 | 3.12% |

---

## 4. Key Insights & Actionable Recommendations

1. **Discretionary Shopping & Dining Drive Repeat Breaches:**
   - `Shopping` exceeded its `₹4,500` budget twice (`2026-01`: `₹5,789` / `128.64%`; `2026-04`: `₹5,240` / `116.44%`) even after `₹1,800` in refunds.
   - `Food & Dining` breached in `2026-02` (`₹4,460` vs `₹4,000`, `111.50%`) due to frequent delivery/restaurant orders (`17` transactions across 4 months—highest transaction frequency).
   - **Action:** Set weekly soft-caps (`₹1,000/week`) for Food & Dining and enforce a 48-hour cooling-off rule on online electronics/apparel purchases over `₹1,500`.

2. **March Spike in Healthcare & Entertainment:**
   - In `2026-03`, `Entertainment` hit `₹2,598` (`129.90%` of `₹2,000` budget) due to concert tickets, and `Healthcare` hit `₹2,350` (`117.50%` of `₹2,000` budget) from a hospital consultation + blood test.
   - **Action:** Keep a small quarterly buffer for medical checkups rather than squeezing essential healthcare into a strict `₹2,000` monthly cap.

3. **Uncategorised Cash/Wallet Leakages (`₹4,040.00`):**
   - `Uncategorised` transactions breached their `₹1,500` threshold in `2026-03` (`₹1,670.00`, `111.33%`).
   - **Action:** Tag cash withdrawals and unlabelled UPI transfers weekly so `Uncategorised` stays under `2%` of total spending.

4. **Refund Impact on Budget Accuracy:**
   - Properly netting `₹3,020.00` of refunds prevented false over-reporting (`₹1,450.00` in `2026-04` alone). Without refund netting, `2026-04` Shopping would appear as `₹6,440` instead of `₹5,240`.
