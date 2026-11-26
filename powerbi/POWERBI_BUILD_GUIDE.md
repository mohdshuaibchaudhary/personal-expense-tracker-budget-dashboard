# Power BI Desktop Build Guide (Beginner-Friendly)

> **Status Note:** Power BI Desktop (`PBIDesktop.exe`) is **not installed** in the current environment, so a genuine `.pbix` binary file could not be generated automatically. Do **not** rename or fake a `.pbix` file. Follow the exact steps below on your Windows PC after installing Power BI Desktop to create `powerbi/Personal_Expense_Tracker_Dashboard.pbix`.

---

## Step 1: Install Power BI Desktop (Free)
1. Open **Microsoft Store** on Windows, search for **Power BI Desktop**, and click **Install** (or download from `https://powerbi.microsoft.com/desktop/`).
2. Open **Power BI Desktop**.

---

## Step 2: Load the Cleaned CSV Tables
1. Click **Home → Get Data → Text/CSV**.
2. Load these 4 files from `d:\HCL+NASSCOM\personal-expense-tracker-budget-dashboard\data\processed\`:
   - `fact_expenses_clean.csv`
   - `dim_category.csv`
   - `dim_date.csv`
   - `dim_budget.csv`
3. Verify in **Transform Data (Power Query)** that the first row is used as headers and `amount`, `monthly_budget_limit`, `date_key`, `category_id` have numeric/decimal types and `txn_date` / `full_date` have Date type. Click **Close & Apply**.

*(Alternative: Once your local Oracle XE database is running, connect via **Get Data → Oracle database** and import `FACT_EXPENSES`, `DIM_CATEGORY`, `DIM_DATE`, `DIM_BUDGET`, and `BUDGET_BREACH_LOG`.)*

---

## Step 3: Configure Star Schema Relationships (Model View)
Click the **Model** icon on the left sidebar and verify/create these single-direction (`1` to `*`) relationships:
1. `dim_category[category_id]` (`1`) → `fact_expenses_clean[category_id]` (`*`)
2. `dim_date[date_key]` (`1`) → `fact_expenses_clean[date_key]` (`*`)
3. `dim_category[category_id]` (`1`) → `dim_budget[category_id]` (`*`)

*(Do NOT link `dim_date` directly to `dim_budget`—the `[Monthly Budget]` DAX measure already uses `TREATAS` on `year_month` to avoid ambiguous paths.)*

---

## Step 4: Create the DAX Measures
1. Right-click `fact_expenses_clean` in the **Data** pane → **New measure**.
2. Copy and paste each measure from `powerbi/dax_measures.dax`:
   - `Net Spend`, `Gross Spend`, `Total Refunds`, `Transaction Count`
   - `Uncategorised Spend`, `Uncategorised Txn Count`, `Month-End Spend`
   - `Monthly Budget`, `Budget Variance`, `Budget Utilization %`
   - `Budget Breach Status`, `Is Budget Breached`, `Budget Breach Count`
3. Format `Net Spend`, `Gross Spend`, `Total Refunds`, `Monthly Budget`, and `Budget Variance` as **Currency (₹)**, and `Budget Utilization %` as **Percentage**.

---

## Step 5: Build the Required Dashboard Pages

### Page 1: Executive Expense & Budget Overview
1. **Top Row — 5 KPI Cards:**
   - `Net Spend` (Expected overall: `₹1,29,357`)
   - `Monthly Budget` (Expected overall: `₹1,48,000`)
   - `Budget Variance` (Expected overall: `-₹18,643`)
   - `Total Refunds` (Expected overall: `₹3,020`)
   - `Budget Breach Count` (Expected overall: `8`)
2. **Left Slicers Panel:**
   - Slicer 1: `dim_date[year_month]` (Dropdown or Tile)
   - Slicer 2: `dim_category[category_name]`
   - Slicer 3: `fact_expenses_clean[payment_mode]`
   - Slicer 4: `fact_expenses_clean[txn_type]`
3. **Visual 1 (Required): Category Pie Chart**
   - Visual type: **Pie chart**
   - Legend: `dim_category[category_name]`
   - Values: `[Net Spend]`
   - Title: `Net Spend by Category`
4. **Visual 2 (Required): Monthly Spending Trend Line**
   - Visual type: **Line chart**
   - X-axis: `dim_date[year_month]`
   - Y-axis: `[Net Spend]` and `[Monthly Budget]`
   - Turn **Data labels** ON
   - Title: `Monthly Net Spend vs Budget Trend`
5. **Visual 3: Budget Breach Status Matrix**
   - Visual type: **Matrix**
   - Rows: `dim_date[year_month]`, `dim_category[category_name]`
   - Values: `[Monthly Budget]`, `[Net Spend]`, `[Budget Variance]`, `[Budget Utilization %]`, `[Budget Breach Status]`
   - Apply conditional formatting on `[Budget Breach Status]` (`EXCEEDED` = Red, `WARNING` = Amber, `WITHIN_BUDGET` = Green).

### Page 2: Category & Transaction Drill-Down
1. **Bar Chart with Drill-Down:**
   - Axis hierarchy: `dim_category[category_type]` → `dim_category[category_name]` → `fact_expenses_clean[merchant]`
   - Values: `[Net Spend]`
   - Click the **forked drill-down icon** in the visual header to drill from Category Type → Category → Merchant.
2. **Payment Mode Donut Chart:**
   - Legend: `fact_expenses_clean[payment_mode]`, Values: `[Net Spend]`
3. **Transaction Audit Table:**
   - Columns: `txn_id`, `txn_date`, `merchant`, `category_name`, `payment_mode`, `txn_type`, `amount`, `is_refund`, `is_uncategorised`, `is_month_end_txn`

---

## Step 6: Verify Numbers & Save
Cross-check your KPI cards (with no slicers selected) against Python & Oracle:
- **2026-01 Net Spend:** `₹32,576`
- **2026-02 Net Spend:** `₹30,958`
- **2026-03 Net Spend:** `₹32,606`
- **2026-04 Net Spend:** `₹33,217`
- **Total Net Spend:** `₹1,29,357`

Save the file as:
`d:\HCL+NASSCOM\personal-expense-tracker-budget-dashboard\powerbi\Personal_Expense_Tracker_Dashboard.pbix`
