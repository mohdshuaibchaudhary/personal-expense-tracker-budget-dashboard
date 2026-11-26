# Oracle SQL & PL/SQL Execution Guide (Beginner-Friendly)

Because Oracle Database is **not currently installed** on this computer, these scripts were generated and verified for schema/data consistency, and are ready for you to execute in **Oracle Live SQL (browser, no install)** or **Oracle SQL Developer / Oracle XE**.

---

## Option A (Fastest — Zero Installation): Oracle Live SQL

1. Open your browser and go to **https://livesql.oracle.com** and sign in with a free Oracle account.
2. Click **SQL Worksheet**.
3. Open each file below in order, copy all contents, paste into the Live SQL Worksheet, and click **Run**:
   1. `sql/01_ddl_tables.sql` — creates `DIM_CATEGORY`, `DIM_DATE`, `DIM_BUDGET`, `FACT_EXPENSES`, and `BUDGET_BREACH_LOG`.
   2. `sql/02_load_seed_data.sql` — loads 9 categories, 120 dates, 36 budgets, and 86 cleaned transactions (if Live SQL complains about `SET DEFINE OFF;`, remove that one line and run).
   3. `sql/03_queries_and_views.sql` — creates the 5 analytical views and runs verification queries.
   4. `sql/04_plsql_budget_check.sql` — creates `FN_GET_BUDGET_STATUS`, `PRC_CHECK_MONTHLY_BUDGETS`, runs the check, and prints all 8 flagged budget breaches.

### Expected Output After Step 4 (`04_plsql_budget_check.sql`)
- `Total Budget Rows Checked : 36`
- `Total Breaches Flagged    : 8`
- The `SELECT` at the end lists 8 breached `(year_month, category_name)` pairs:
  1. `2026-01` — `Shopping` (`5789.00` vs `4500.00`, variance `+1289.00`)
  2. `2026-02` — `Food & Dining` (`4460.00` vs `4000.00`, variance `+460.00`)
  3. `2026-03` — `Entertainment` (`2598.00` vs `2000.00`, variance `+598.00`)
  4. `2026-03` — `Healthcare` (`2350.00` vs `2000.00`, variance `+350.00`)
  5. `2026-03` — `Uncategorised` (`1670.00` vs `1500.00`, variance `+170.00`)
  6. `2026-04` — `Shopping` (`5240.00` vs `4500.00`, variance `+740.00`)
  7. `2026-04` — `Transport & Fuel` (`2800.00` vs `2500.00`, variance `+300.00`)
  8. `2026-04` — `Utilities & Bills` (`3118.00` vs `3000.00`, variance `+118.00`)

---

## Option B: Local Oracle XE + SQL Developer / SQL*Plus

1. Open **Command Prompt** inside `d:\HCL+NASSCOM\personal-expense-tracker-budget-dashboard\sql`.
2. Connect using SQL*Plus:
   ```cmd
   sqlplus your_username/your_password@localhost:1521/XEPDB1
   ```
3. Run the master script:
   ```sql
   @run_all_oracle.sql
   ```
4. If using **SQL*Loader** instead of `02_load_seed_data.sql`, use `sql/sqlldr/fact_expenses.ctl` after loading the dimension tables.
