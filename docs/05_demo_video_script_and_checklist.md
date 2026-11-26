# Demo Video Script & Recording Checklist (3-Minute Walkthrough)

## Recording Checklist (Before You Hit Record)
- [ ] Close personal notifications, messaging apps, and unrelated browser tabs.
- [ ] Open **VS Code** on `d:\HCL+NASSCOM\personal-expense-tracker-budget-dashboard\`.
- [ ] Open a **PowerShell / Anaconda Prompt** ready to run `clean_and_analyze.py` and `pytest`.
- [ ] Open **Oracle Live SQL** (`https://livesql.oracle.com`) with `BUDGET_BREACH_LOG` query result visible (or `sql/04_plsql_budget_check.sql`).
- [ ] Open **Power BI Desktop** (`Personal_Expense_Tracker_Dashboard.pbix`) showing Page 1 (Category Pie + Monthly Trend Line + Slicers) and Page 2 (Drill-down).
- [ ] Record at **1080p (1920x1080)** using OBS Studio or Windows Game Bar (`Win + Alt + R`).

---

## 3-Minute Spoken Script

### 0:00 – 0:25 | Introduction & Problem Statement
> "Hello everyone. I am a 2nd-year B.Tech CSE student presenting my HCL Data Analytics project: **Personal Expense Tracker and Budget Dashboard** in the Banking & Finance domain.
> Raw expense exports often contain inconsistent date formats, duplicate entries, uncategorised transactions, refunds, and month-end boundary dates. My solution builds a unified pipeline across **Python**, **Oracle SQL & PL/SQL**, and **Power BI** using a 100% synthetic dataset."

### 0:25 – 1:10 | Python Cleaning, Validation & Reconciliation
> "First, in `data/raw/expenses_raw.csv`, we have 92 synthetic transactions spanning January to April 2026, including intentional edge cases like duplicates, missing amounts, an invalid `2026-02-30` date, refunds, uncategorised rows, and month-end timestamps like `2026-01-31 23:55:00`.
> Running `src/clean_and_analyze.py` removes 3 exact duplicates, quarantines 3 invalid rows, imputes missing merchants, standardizes 5 refunds as negative amounts (`₹3,020`), tags 6 uncategorised items, and exports Star Schema CSVs.
> Most importantly, our automated reconciliation confirms `0.00` difference between valid source Net Spend and cleaned Net Spend across all 4 months (`₹1,29,357` total), and all 6 `pytest` unit tests pass."

### 1:10 – 1:55 | Oracle Star Schema & PL/SQL Budget Breach Flagging
> "Next, in Oracle (`sql/01_ddl_tables.sql` through `04_plsql_budget_check.sql`), we load the data into a Star Schema: `DIM_CATEGORY`, `DIM_DATE`, `DIM_BUDGET`, and `FACT_EXPENSES`.
> Our PL/SQL stored procedure `PRC_CHECK_MONTHLY_BUDGETS` compares each category's monthly net spend against its budget limit, classifies `EXCEEDED`, `WARNING`, or `WITHIN_BUDGET`, and logs alerts into `BUDGET_BREACH_LOG`. Across 36 category-months, it flags 8 breaches—such as Shopping in January and April, and Food & Dining in February."

### 1:55 – 2:45 | Power BI Dashboard & Insights
> "Finally, in Power BI, we connect the Star Schema tables and create DAX measures matching Python and Oracle.
> Here on Page 1, we see our 5 KPI cards, the **Category Pie Chart** showing Rent (37.1%), Groceries (14.8%), and Shopping (12.3%), and the **Monthly Spending Trend Line** tracking Net Spend vs Budget across Jan–Apr 2026. Using the Month, Category, and Payment Mode slicers, everything updates dynamically.
> On Page 2, we can drill down from Category Type to Category to Merchant and audit individual refunds and month-end transactions."

### 2:45 – 3:00 | Conclusion
> "In summary, all acceptance criteria—reconciled monthly totals, PL/SQL breach flagging, refund netting, uncategorised tracking, month-end boundary handling, and interactive Power BI visuals—are verified end-to-end. Thank you!"
