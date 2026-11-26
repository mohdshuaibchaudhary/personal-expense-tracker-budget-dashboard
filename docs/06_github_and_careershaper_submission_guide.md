# GitHub & Career Shaper Submission Guide (Beginner-Friendly)

---

## Part 1: Push Your Project to GitHub

Your local Git repository inside `d:\HCL+NASSCOM\personal-expense-tracker-budget-dashboard\` is already initialized with `.gitignore` and an initial commit.

### Step 1: Create the Repository on GitHub
1. Open your browser and go to **https://github.com/new**.
2. Sign in to your GitHub account (do **not** share your password or token with anyone).
3. Under **Repository name**, type **exactly**:
   ```text
   personal-expense-tracker-budget-dashboard
   ```
4. Select **Public**.
5. Leave **Add a README file**, **.gitignore**, and **License** **UNCHECKED** (your project already has them).
6. Click **Create repository**.

### Step 2: Connect & Push from PowerShell
Open **PowerShell** (or VS Code Terminal), replace `<YOUR-GITHUB-USERNAME>` with your actual GitHub username, and run:

```powershell
cd "d:\HCL+NASSCOM\personal-expense-tracker-budget-dashboard"
git remote add origin https://github.com/<YOUR-GITHUB-USERNAME>/personal-expense-tracker-budget-dashboard.git
git branch -M main
git push -u origin main
```

When Windows asks you to sign in to GitHub, click **Sign in with your browser** and authorize Git Credential Manager.

### Step 3: Verify on GitHub
Refresh `https://github.com/<YOUR-GITHUB-USERNAME>/personal-expense-tracker-budget-dashboard` and confirm you see `README.md`, `data/`, `docs/`, `notebooks/`, `powerbi/`, `reports/`, `sql/`, `src/`, and `tests/`.

*(If you later build `powerbi/Personal_Expense_Tracker_Dashboard.pbix` on Power BI Desktop and run Oracle Live SQL, run:)*
```powershell
git add .
git commit -m "Add Power BI dashboard (.pbix) and Oracle execution verification"
git push
```

---

## Part 2: Upload to the Career Shaper Platform

### Files Ready for Upload (Located in `d:\HCL+NASSCOM\submission\`)
1. **Project Code / Full Package ZIP:**  
   `d:\HCL+NASSCOM\submission\personal-expense-tracker-budget-dashboard.zip`
2. **Project Report PDF:**  
   `d:\HCL+NASSCOM\submission\Personal_Expense_Tracker_Project_Report.pdf`

### Portal Submission Steps
1. Open the **Career Shaper** student portal in your browser and log in.
2. Navigate to your **Data Analytics** project selection / submission section.
3. Select Project #9: **Personal Expense Tracker and Budget Dashboard** (Domain: Banking and Finance).
4. Upload `Personal_Expense_Tracker_Project_Report.pdf` and `personal-expense-tracker-budget-dashboard.zip` in the respective file-upload fields (if only one file slot is available, upload `personal-expense-tracker-budget-dashboard.zip`, which also contains the PDF inside `reports/`).
5. Paste your GitHub repository URL (`https://github.com/<YOUR-GITHUB-USERNAME>/personal-expense-tracker-budget-dashboard`) in the project link/remarks field if requested.
6. Review the preview and click **Submit** before tonight's deadline.
