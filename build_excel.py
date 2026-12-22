"""Step 3: build the Excel dashboard. Every number on the Dashboard sheet is a formula
that points at the Data sheet, so changing the data updates the whole dashboard.

Run: python build_excel.py     (after prepare_data.py and analysis.py)
"""
import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

CLEAN = Path("data/processed/churn_clean.csv")
RESULTS = Path("results.json")
OUT = Path("excel/churn_summary.xlsx")

FONT = "Arial"
BLUE, ORANGE = "1F5FA8", "E8743B"
HEADER_FILL = PatternFill("solid", start_color=BLUE)


def cell(ws, ref, value, bold=False, size=10, color="000000", fmt=None, fill=None, align=None):
    c = ws[ref]
    c.value = value
    c.font = Font(name=FONT, bold=bold, size=size, color=color)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if align:
        c.alignment = Alignment(horizontal=align, vertical="center")
    return c


def main() -> None:
    df = pd.read_csv(CLEAN)
    n = len(df)
    last = n + 1
    letter = {name: get_column_letter(i + 1) for i, name in enumerate(df.columns)}

    def rng(name: str) -> str:
        return f"Data!${letter[name]}$2:${letter[name]}${last}"

    wb = Workbook()
    dash = wb.active
    dash.title = "Dashboard"
    data = wb.create_sheet("Data")
    sql = wb.create_sheet("SQL Results")

    # ------------------------------------------------------------ Data sheet
    data.append(list(df.columns))
    for row in df.itertuples(index=False):
        data.append(list(row))
    for i, name in enumerate(df.columns, start=1):
        head = data.cell(row=1, column=i)
        head.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
        head.fill = HEADER_FILL
        head.alignment = Alignment(horizontal="center")
        data.column_dimensions[get_column_letter(i)].width = max(14, len(name) + 4)
    for r in range(2, last + 1):
        for name in ("Monthly_Charges", "Total_Charges"):
            data[f"{letter[name]}{r}"].number_format = "0.00"
    data.freeze_panes = "B2"
    data.auto_filter.ref = f"A1:{get_column_letter(len(df.columns))}{last}"

    # ------------------------------------------------------------ Dashboard: KPIs
    dash.sheet_view.showGridLines = False
    cell(dash, "A1", "Telco Customer Churn Dashboard", bold=True, size=18, color=BLUE)
    cell(dash, "A2", f"Source: data/churn_clean.csv ({n:,} customers). All numbers below are live formulas on the Data sheet.",
         size=9, color="666666")
    cell(dash, "A4", "Key metrics", bold=True, size=12, color="FFFFFF", fill=HEADER_FILL)
    cell(dash, "B4", "Value", bold=True, size=12, color="FFFFFF", fill=HEADER_FILL, align="right")

    mc, churn = rng("Monthly_Charges"), rng("Churn")
    kpis = [
        ("Total customers", f"=COUNTA({rng('Customer_ID')})", "#,##0"),
        ("Churned customers", f"=SUM({rng('Churn_Flag')})", "#,##0"),
        ("Retained customers", "=B5-B6", "#,##0"),
        ("Churn rate", "=B6/B5", "0.0%"),
        ("Average tenure (months)", f"=AVERAGE({rng('Tenure_Months')})", "0.0"),
        ("Average monthly charges ($)", f"=AVERAGE({mc})", "$#,##0.00"),
        ("Monthly revenue lost to churn ($)", f'=SUMIFS({mc},{churn},"Yes")', "$#,##0"),
        ("Annualised revenue lost ($)", "=B11*12", "$#,##0"),
        ("Share of monthly revenue lost", f"=B11/SUM({mc})", "0.0%"),
        ("Average tenure of churned customers (months)", f'=AVERAGEIFS({rng("Tenure_Months")},{churn},"Yes")', "0.0"),
        ("Average tenure of retained customers (months)", f'=AVERAGEIFS({rng("Tenure_Months")},{churn},"No")', "0.0"),
    ]
    for i, (label, formula, fmt) in enumerate(kpis):
        r = 5 + i
        cell(dash, f"A{r}", label)
        cell(dash, f"B{r}", formula, bold=True, fmt=fmt, align="right")

    # ------------------------------------------------------------ Dashboard: segment tables + charts
    internet_only = f',{rng("Internet_Service")},"<>No"'
    blocks = [
        ("Contract", "Contract", ["Month-to-month", "One year", "Two year"], ""),
        ("Internet service", "Internet_Service", ["Fiber optic", "DSL", "No"], ""),
        ("Payment method", "Payment_Method",
         ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"], ""),
        ("Tenure group", "Tenure_Group", ["0-12 months", "13-24 months", "25-48 months", "49-72 months"], ""),
        ("Monthly charge band (1-Low up to $35, 2-Medium $35-70, 3-High above $70)", "Charge_Band",
         ["1-Low", "2-Medium", "3-High"], ""),
        ("Senior citizen", "Senior_Citizen", ["Yes", "No"], ""),
        ("Add-on services count (internet customers only)", "Add_On_Count", list(range(0, 7)), internet_only),
    ]
    heads = ["Segment", "Customers", "Churned", "Churn rate", "Avg monthly charges", "Monthly revenue lost"]
    start = 18
    for title, field, items, extra in blocks:
        cell(dash, f"A{start}", title, bold=True, size=12, color=BLUE)
        for j, h in enumerate(heads):
            cell(dash, f"{get_column_letter(j + 1)}{start + 1}", h, bold=True, color="FFFFFF",
                 fill=HEADER_FILL, align="center" if j else None)
        first = start + 2
        for i, item in enumerate(items):
            r = first + i
            cell(dash, f"A{r}", item, align="left")
            cell(dash, f"B{r}", f"=COUNTIFS({rng(field)},$A{r}{extra})", fmt="#,##0")
            cell(dash, f"C{r}", f'=COUNTIFS({rng(field)},$A{r},{churn},"Yes"{extra})', fmt="#,##0")
            cell(dash, f"D{r}", f"=IFERROR(C{r}/B{r},0)", bold=True, fmt="0.0%")
            cell(dash, f"E{r}", f"=IFERROR(AVERAGEIFS({mc},{rng(field)},$A{r}{extra}),0)", fmt="$#,##0.00")
            cell(dash, f"F{r}", f'=SUMIFS({mc},{rng(field)},$A{r},{churn},"Yes"{extra})', fmt="$#,##0")
        end = first + len(items) - 1
        dash.conditional_formatting.add(
            f"D{first}:D{end}",
            ColorScaleRule(start_type="min", start_color="FFFFFF", end_type="max", end_color=ORANGE))

        chart = BarChart()
        chart.type = "col"
        chart.title = f"Churn rate by {title.split(' (')[0].lower()}"
        chart.title.overlay = False
        chart.legend = None
        chart.roundedCorners = False
        chart.height, chart.width = 7, 14
        chart.add_data(Reference(dash, min_col=4, min_row=start + 1, max_row=end), titles_from_data=True)
        chart.set_categories(Reference(dash, min_col=1, min_row=first, max_row=end))
        chart.y_axis.number_format = "0%"
        chart.y_axis.scaling.min = 0
        chart.x_axis.delete = False
        chart.y_axis.delete = False
        series = chart.series[0]
        series.graphicalProperties.solidFill = BLUE
        series.dLbls = DataLabelList()
        series.dLbls.showVal = True
        series.dLbls.showSerName = False
        series.dLbls.showCatName = False
        series.dLbls.showLegendKey = False
        series.dLbls.numFmt = "0.0%"
        dash.add_chart(chart, f"H{start}")
        start += 16

    dash.column_dimensions["A"].width = 46
    for col_name in "BCDEF":
        dash.column_dimensions[col_name].width = 19
    dash.column_dimensions["G"].width = 3

    # ------------------------------------------------------------ SQL Results sheet
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    cell(sql, "A1", "SQL query results", bold=True, size=16, color=BLUE)
    cell(sql, "A2", "Static output of sql/analysis_queries.sql (run by analysis.py). These are values, not formulas.",
         size=9, color="666666")
    row = 4
    for name, records in results.items():
        cell(sql, f"A{row}", name, bold=True, size=11, color=BLUE)
        row += 1
        cols = list(records[0].keys())
        for j, h in enumerate(cols, start=1):
            c = sql.cell(row=row, column=j, value=h)
            c.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
            c.fill = HEADER_FILL
        for rec in records:
            row += 1
            for j, h in enumerate(cols, start=1):
                c = sql.cell(row=row, column=j, value=rec[h])
                c.font = Font(name=FONT, size=10)
        row += 3
    for j in range(1, 10):
        sql.column_dimensions[get_column_letter(j)].width = 24

    wb.save(OUT)
    print(f"saved {OUT} ({n:,} data rows)")


if __name__ == "__main__":
    main()
