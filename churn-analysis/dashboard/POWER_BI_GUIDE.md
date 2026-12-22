# Power BI Dashboard Guide (Telco Customer Churn)

Build this in **Power BI Desktop** (free, Windows). Data file: `data/processed/churn_clean.csv` (7,043 customers, 26 columns).
Save your finished file as `dashboard/churn_dashboard.pbix`, then take screenshots as `images/dashboard.png` and `images/insights.png`.

## 1. Load the data
1. Home > Get Data > Text/CSV > `churn_clean.csv` > **Transform Data**.
2. Check data types: `Tenure_Months`, `Add_On_Count`, `Churn_Flag` = Whole number; `Monthly_Charges`, `Total_Charges` = Fixed decimal number; everything else = Text.
3. Close & Apply. The table is called `churn_clean`.

`Tenure_Group` and `Charge_Band` already sort correctly (the band names start with 1-, 2-, 3-), so no extra sorting is needed.

## 2. DAX measures (Modeling > New measure)
```
Total Customers        = DISTINCTCOUNT(churn_clean[Customer_ID])
Churned Customers      = CALCULATE([Total Customers], churn_clean[Churn] = "Yes")
Churn Rate %           = DIVIDE([Churned Customers], [Total Customers])
Avg Monthly Charges    = AVERAGE(churn_clean[Monthly_Charges])
Avg Tenure (Months)    = AVERAGE(churn_clean[Tenure_Months])
Monthly Revenue at Risk = CALCULATE(SUM(churn_clean[Monthly_Charges]), churn_clean[Churn] = "Yes")
Annual Revenue at Risk = [Monthly Revenue at Risk] * 12
Overall Churn Rate     = CALCULATE([Churn Rate %], ALL(churn_clean))
```
Format `Churn Rate %` and `Overall Churn Rate` as percentage (1 decimal), the revenue measures as currency.

## 3. Page layout (one page, 16:9)
| Area | Visual | Fields |
|---|---|---|
| Top banner | Text box or shape with title "Telco Customer Churn Analysis" and a short tagline | - |
| Below banner | 5 slicers (dropdown style) | Contract, Internet_Service, Payment_Method, Tenure_Group, Senior_Citizen |
| KPI row | 6 Cards | Total Customers, Churned Customers, Churn Rate %, Avg Monthly Charges, Monthly Revenue at Risk, Avg Tenure (Months) |
| Row 1, chart 1 | Clustered column | Axis: Contract, Values: Churn Rate % |
| Row 1, chart 2 | Clustered column | Axis: Tenure_Group, Values: Churn Rate % |
| Row 1, chart 3 | Donut | Legend: Churn, Values: Total Customers |
| Row 2, chart 4 | Clustered column | Axis: Internet_Service, Values: Churn Rate % |
| Row 2, chart 5 | Clustered bar | Axis: Payment_Method, Values: Churn Rate % |
| Row 2, chart 6 | Clustered bar | Axis: Contract, Values: Monthly Revenue at Risk |
| Right side | Text box "Key Business Insights" | see section 5 |

## 4. Polish (what recruiters notice)
- **One colour palette:** dark blue for normal bars, orange for bars above the overall churn rate. For each churn-rate chart: Format > Columns/Bars > Colors > fx > Format style **Rules** > Based on field `Churn Rate %`: if value >= 0.27 then orange, else blue.
- Turn **Data labels** on for every chart (format as 0.0%), and give each chart a clear title.
- Name the cards clearly (right-click the field > Rename for this visual).
- Align everything on a grid (Format > Arrange > Align), keep the same card size and the same font.
- Edit interactions: slicers should filter every visual.
- Take the screenshot with the mouse **outside the page**, so no hover menu (...) appears, and crop to the page only.

## 5. Key Business Insights text box (copy-paste)
```
Key Business Insights
1. 26.5% of customers churned (1,869 of 7,043), about $139K of monthly revenue.
2. Month-to-month contracts churn at 42.7% vs 2.8% on 2-year contracts.
3. Customers in their first 12 months churn at 47.4%.
4. Fiber optic churns at 41.9% vs 19.0% for DSL.
5. Electronic check payers churn at 45.3%; auto-pay customers at about 16%.
6. No Online Security or Tech Support: about 42% churn vs about 15% with them.
```
