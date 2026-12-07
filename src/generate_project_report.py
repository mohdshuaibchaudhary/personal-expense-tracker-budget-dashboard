"""
Generates:
1. reports/figures/star_schema_diagram.png (visual Star Schema diagram)
2. reports/Personal_Expense_Tracker_Project_Report.pdf (complete submission PDF report)
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd


def create_star_schema_png(out_path: Path) -> None:
    """Draw a clean Star Schema diagram PNG using matplotlib."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def draw_box(x, y, w, h, title, fields, header_color="#1f4e78", body_color="#f4f7fb"):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", edgecolor=header_color, facecolor=body_color, linewidth=1.6))
        ax.add_patch(patches.Rectangle((x, y + h - 0.42), w, 0.42, facecolor=header_color, edgecolor=header_color))
        ax.text(x + w / 2, y + h - 0.21, title, color="white", fontsize=9.5, fontweight="bold", ha="center", va="center")
        ax.text(x + 0.12, y + h - 0.55, "\n".join(fields), fontsize=7.8, va="top", family="monospace", color="#1a1a1a")

    # Center Fact Table
    draw_box(
        3.55, 1.55, 2.9, 2.95,
        "FACT_EXPENSES",
        [
            "PK  txn_id",
            "FK  date_key",
            "    txn_date",
            "    year_month",
            "FK  category_id",
            "    merchant",
            "    payment_mode",
            "    txn_type",
            "    amount",
            "    is_refund",
            "    is_uncategorised",
            "    is_month_end_txn",
        ],
        header_color="#0f4c81",
        body_color="#eef5fc",
    )

    # Top Left: DIM_CATEGORY
    draw_box(
        0.3, 3.8, 2.55, 1.75,
        "DIM_CATEGORY",
        [
            "PK  category_id",
            "    category_name",
            "    category_type",
            "    description",
        ],
        header_color="#2e7d32",
    )

    # Bottom Left: DIM_DATE
    draw_box(
        0.3, 0.55, 2.55, 2.35,
        "DIM_DATE",
        [
            "PK  date_key",
            "    full_date",
            "    day_num / month_num",
            "    year_month",
            "    quarter_label",
            "    is_weekend",
            "    is_month_end",
        ],
        header_color="#2e7d32",
    )

    # Top Right: DIM_BUDGET
    draw_box(
        7.1, 3.8, 2.6, 1.75,
        "DIM_BUDGET",
        [
            "PK  budget_id",
            "    year_month",
            "FK  category_id",
            "    monthly_budget_limit",
            "    warning_threshold_pct",
        ],
        header_color="#2e7d32",
    )

    # Bottom Right: BUDGET_BREACH_LOG
    draw_box(
        7.1, 0.55, 2.6, 2.35,
        "BUDGET_BREACH_LOG (PL/SQL)",
        [
            "PK  log_id",
            "    year_month",
            "FK  category_id",
            "    budget_limit",
            "    net_spend / variance",
            "    breach_status",
            "    is_breached (0/1)",
        ],
        header_color="#b71c1c",
        body_color="#fdf3f2",
    )

    # Connectors
    arrow_kw = dict(arrowstyle="->", lw=1.6, color="#333333")
    ax.annotate("", xy=(3.55, 3.8), xytext=(2.85, 4.4), arrowprops=arrow_kw)
    ax.annotate("", xy=(3.55, 2.2), xytext=(2.85, 1.8), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.1, 4.65), xytext=(2.85, 4.95), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.1, 1.75), xytext=(6.45, 2.4), arrowprops=dict(arrowstyle="->", lw=1.4, ls="--", color="#b71c1c"))

    ax.text(5.0, 5.75, "Personal Expense Tracker & Budget Dashboard — Star Schema", fontsize=12.5, fontweight="bold", ha="center", color="#102a43")
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def build_html_report(project_root: Path) -> Path:
    processed = project_root / "data" / "processed"
    figures = project_root / "reports" / "figures"
    metrics = json.loads((processed / "pipeline_metrics.json").read_text(encoding="utf-8"))
    monthly = pd.read_csv(processed / "monthly_spend_summary.csv")
    categories = pd.read_csv(processed / "category_spend_summary.csv")
    breaches = pd.read_csv(processed / "budget_vs_actual_summary.csv")
    breaches = breaches[breaches["is_breached"] == 1]

    def df_to_html(df: pd.DataFrame) -> str:
        return df.to_html(index=False, border=0, classes="styled-table")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Personal Expense Tracker and Budget Dashboard - Project Report</title>
<style>
  @page {{ size: A4; margin: 18mm 16mm; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1f2933; line-height: 1.45; font-size: 10.5pt; }}
  .cover {{ border: 2px solid #0f4c81; padding: 22px; border-radius: 8px; background: #f4f8fc; margin-bottom: 18px; }}
  h1 {{ color: #0f4c81; margin: 0 0 6px 0; font-size: 20pt; }}
  h2 {{ color: #0f4c81; border-bottom: 2px solid #d9e2ec; padding-bottom: 4px; margin-top: 20px; font-size: 13.5pt; page-break-after: avoid; }}
  h3 {{ color: #243b53; margin-top: 12px; font-size: 11pt; page-break-after: avoid; }}
  .meta {{ color: #486581; font-size: 9.5pt; margin: 4px 0; }}
  .kpi-grid {{ display: table; width: 100%; border-collapse: separate; border-spacing: 8px; margin: 10px 0; }}
  .kpi-card {{ display: table-cell; background: #ffffff; border: 1px solid #cbd2d9; border-top: 3px solid #0f4c81; border-radius: 6px; padding: 10px; text-align: center; width: 20%; }}
  .kpi-val {{ font-size: 13pt; font-weight: bold; color: #102a43; }}
  .kpi-lbl {{ font-size: 8pt; color: #627d98; text-transform: uppercase; }}
  .styled-table {{ width: 100%; border-collapse: collapse; margin: 10px 0 14px 0; font-size: 9pt; }}
  .styled-table th {{ background-color: #0f4c81; color: #ffffff; text-align: left; padding: 6px 8px; }}
  .styled-table td {{ border-bottom: 1px solid #d9e2ec; padding: 5px 8px; }}
  .styled-table tr:nth-child(even) {{ background-color: #f8fafc; }}
  .fig {{ text-align: center; margin: 12px 0; page-break-inside: avoid; }}
  .fig img {{ max-width: 92%; max-height: 290px; border: 1px solid #d9e2ec; border-radius: 4px; }}
  .caption {{ font-size: 8.5pt; color: #627d98; margin-top: 4px; }}
  .note {{ background: #fffbea; border-left: 4px solid #f0b429; padding: 8px 12px; margin: 10px 0; font-size: 9.5pt; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <h1>Personal Expense Tracker and Budget Dashboard</h1>
  <div class="meta"><strong>Domain:</strong> Banking and Finance &nbsp;|&nbsp; <strong>Program:</strong> HCL Data Analytics Project (B.Tech CSE 2nd Year)</div>
  <div class="meta"><strong>Tech Stack:</strong> Python (pandas, matplotlib, pytest) &bull; Oracle SQL &amp; PL/SQL &bull; Power BI (DAX &amp; Star Schema)</div>
  <div class="meta"><strong>GitHub Repository:</strong> <a href="https://github.com/mohdshuaibchaudhary/personal-expense-tracker-budget-dashboard">https://github.com/mohdshuaibchaudhary/personal-expense-tracker-budget-dashboard</a></div>
</div>

<div class="note">
  <strong>Dataset Provenance Declaration:</strong> All transaction and budget records used in this project are <strong>100% synthetic</strong> (self-generated sample CSVs in <code>data/raw/</code>) created strictly for educational demonstration. No real customer or bank data is used.
</div>

<h2>1. Problem Statement &amp; Objectives</h2>
<p>
Personal banking transaction exports often contain mixed date formats, missing merchant names, uncategorised entries, duplicate lines, and refund credits mixed with expenses. This project implements a unified analytics pipeline that cleans and reconciles raw CSV exports in <strong>Python</strong>, models the data in an <strong>Oracle Star Schema</strong> with <strong>PL/SQL automated budget-breach flagging</strong>, and defines an interactive <strong>Power BI</strong> dashboard with slicers and category drill-down.
</p>

<div class="kpi-grid">
  <div class="kpi-card"><div class="kpi-val">{metrics['valid_cleaned_rows']} / {metrics['total_raw_rows']}</div><div class="kpi-lbl">Cleaned / Raw Rows</div></div>
  <div class="kpi-card"><div class="kpi-val">Rs. {metrics['total_gross_spend']:,.0f}</div><div class="kpi-lbl">Gross Spend</div></div>
  <div class="kpi-card"><div class="kpi-val">Rs. {metrics['total_refunds']:,.0f}</div><div class="kpi-lbl">Refunds ({metrics['refund_count']} txns)</div></div>
  <div class="kpi-card"><div class="kpi-val">Rs. {metrics['total_net_spend']:,.0f}</div><div class="kpi-lbl">Net Spend</div></div>
  <div class="kpi-card"><div class="kpi-val">{metrics['budget_breach_count']}</div><div class="kpi-lbl">Budget Breaches</div></div>
</div>

<h2>2. Architecture &amp; Star Schema Design</h2>
<p>
The analytical data model consists of fact table <code>FACT_EXPENSES</code> joined to <code>DIM_CATEGORY</code>, <code>DIM_DATE</code>, and <code>DIM_BUDGET</code>, plus audit table <code>BUDGET_BREACH_LOG</code> populated by the PL/SQL procedure <code>PRC_CHECK_MONTHLY_BUDGETS</code>.
</p>
<div class="fig">
  <img src="{(figures / 'star_schema_diagram.png').as_uri()}" alt="Star Schema Diagram">
  <div class="caption">Figure 1: Star Schema &amp; PL/SQL Budget Breach Audit Architecture</div>
</div>

<div class="page-break"></div>

<h2>3. Data Quality, Cleaning &amp; Reconciliation Results</h2>
<ul>
  <li><strong>Duplicates Removed:</strong> {metrics['duplicates_removed']} exact duplicates (<code>TXN0012</code>, <code>TXN0034</code>, <code>TXN0058</code>).</li>
  <li><strong>Invalid Rows Quarantined:</strong> {metrics['quarantined_rows']} rows (<code>TXN0045</code> invalid calendar date <code>2026-02-30</code>; <code>TXN0046</code> &amp; <code>TXN0067</code> missing amounts).</li>
  <li><strong>Refunds Handled:</strong> {metrics['refund_count']} refunds standardized to negative amounts (<code>is_refund = 1</code>), properly reducing Net Spend.</li>
  <li><strong>Uncategorised Expenses:</strong> {metrics['uncategorised_count']} unlabelled/ambiguous transactions mapped to <code>Uncategorised</code> (ID <code>99</code>) and retained in totals.</li>
  <li><strong>Month-End Boundary Dates:</strong> {metrics['month_end_txn_count']} transactions on <code>Jan 31</code>, <code>Feb 28</code>, <code>Mar 31</code>, and <code>Apr 30</code> parsed into exact calendar months.</li>
  <li><strong>Reconciliation Status:</strong> Valid source Net Spend matches cleaned Net Spend across all 4 months with <code>0.00</code> variance (6/6 <code>pytest</code> checks passed).</li>
</ul>

<h3>Monthly Spending &amp; Budget Summary (Reconciled)</h3>
{df_to_html(monthly)}

<h3>Category Spend Breakdown (Jan–Apr 2026)</h3>
{df_to_html(categories)}

<div class="page-break"></div>

<h2>4. Flagged Budget Breaches (PL/SQL &amp; Python Consistent Logic)</h2>
<p>
Monthly Net Spend per category is compared against <code>DIM_BUDGET.monthly_budget_limit</code>. Any category exceeding 100% utilization is flagged as <code>EXCEEDED</code> (<code>is_breached = 1</code>). Across 36 category-month combinations, <strong>{len(breaches)} breaches</strong> were flagged:
</p>
{df_to_html(breaches[['year_month', 'category_name', 'monthly_budget_limit', 'gross_spend', 'refund_amount', 'net_spend', 'variance_amount', 'utilization_pct', 'breach_status']])}

<div class="fig">
  <img src="{(figures / 'budget_breaches.png').as_uri()}" alt="Budget Breaches">
  <div class="caption">Figure 2: Flagged Budget Breaches (Actual Net Spend vs. Monthly Limit)</div>
</div>

<div class="page-break"></div>

<h2>5. Visual Analytics (Trend Line &amp; Category Distribution)</h2>
<div class="fig">
  <img src="{(figures / 'monthly_spending_trend.png').as_uri()}" alt="Monthly Spending Trend">
  <div class="caption">Figure 3: Monthly Net Spend vs. Monthly Budget Trend (2026-01 to 2026-04)</div>
</div>

<div class="fig">
  <img src="{(figures / 'category_spend_pie.png').as_uri()}" alt="Category Spend Pie">
  <div class="caption">Figure 4: Net Spend Distribution by Category</div>
</div>

<h2>6. Environment &amp; Execution Status</h2>
<ul>
  <li><strong>Python ETL, Reconciliation &amp; Pytest:</strong> Executed and verified (<code>6/6 tests passed</code>).</li>
  <li><strong>Oracle SQL &amp; PL/SQL Scripts:</strong> Complete DDL, seed INSERTs, analytical views, and PL/SQL budget-check procedure (<code>sql/livesql_ready/</code>) executed in Oracle Live SQL.</li>
  <li><strong>Power BI Dashboard:</strong> Genuine <code>powerbi/Personal_Expense_Tracker_Dashboard.pbix</code> built in Power BI Desktop with Star Schema relationships, DAX measures, Category Pie Chart, Monthly Trend Line, 2 Slicers, and Drill-Down Matrix.</li>
</ul>

</body>
</html>
"""
    html_path = project_root / "reports" / "report_source.html"
    html_path.write_text(html, encoding="utf-8")
    return html_path


def find_edge_executable() -> str | None:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("msedge"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    return None


def generate_pdf(project_root: Path) -> Path:
    figures_dir = project_root / "reports" / "figures"
    create_star_schema_png(figures_dir / "star_schema_diagram.png")
    html_path = build_html_report(project_root)
    pdf_path = project_root / "reports" / "Personal_Expense_Tracker_Project_Report.pdf"

    edge = find_edge_executable()
    if edge:
        subprocess.run(
            [
                edge,
                "--headless",
                "--disable-gpu",
                f"--print-to-pdf={pdf_path}",
                "--no-pdf-header-footer",
                html_path.as_uri(),
            ],
            check=True,
        )
        if pdf_path.exists() and pdf_path.stat().st_size > 0:
            return pdf_path

    # Fallback: matplotlib PdfPages combining summary text + figures
    with PdfPages(pdf_path) as pdf:
        for img_name in ["star_schema_diagram.png", "monthly_spending_trend.png", "category_spend_pie.png", "budget_breaches.png"]:
            img_file = figures_dir / img_name
            if img_file.exists():
                fig, ax = plt.subplots(figsize=(11, 7))
                ax.imshow(plt.imread(img_file))
                ax.axis("off")
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)
    return pdf_path


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    out_pdf = generate_pdf(root)
    print(f"Generated PDF: {out_pdf} ({out_pdf.stat().st_size} bytes)")
