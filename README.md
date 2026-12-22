# Customer Churn Analysis (Python + SQL + Excel + Power BI)

## Dashboard
![Power BI Dashboard](images/dashboard.png)

## Business insights
![Business Insights](images/insights.png)

A data analysis project that finds **why customers leave a telecom company, who is most likely to leave, and how much revenue is at risk**. The data is cleaned in Python, analysed with 13 SQL queries, summarised in a formula-driven Excel dashboard and presented in an interactive Power BI dashboard.

## Business questions
1. What is the overall churn rate and how much revenue does churn cost?
2. Which contract types, services and payment methods are linked to higher churn?
3. How does churn change with customer tenure and monthly charges?
4. Which customer segments are the highest risk?
5. What can the company do to retain more customers?

## Dataset
- **Telco Customer Churn** (IBM sample data, also on Kaggle: https://www.kaggle.com/datasets/blastchar/telco-customer-churn)
- 7,043 customers x 21 columns: demographics, services, contract, billing, charges and the target column `Churn` (Yes/No).
- No location or age column exists in this dataset. `Senior_Citizen` is used as the age indicator.

## Tools used
Python (Pandas, SQLite, Matplotlib, openpyxl), SQL, Excel, Power BI Desktop, VS Code, Git/GitHub.

## Project structure
| Path | What it is |
|---|---|
| `data/raw/telco_churn.csv` | Original CSV, never edited |
| `data/processed/churn_clean.csv` | Cleaned data (7,043 rows x 26 columns) |
| `notebooks/churn_analysis.ipynb` | Cleaning and exploratory analysis |
| `sql/churn_queries.sql` | 13 SQL queries |
| `excel/churn_summary.xlsx` | Excel dashboard |
| `dashboard/` | Power BI dashboard and build guide |
| `images/` | Dashboard and insight images |
| `prepare_data.py` | Step 1: data cleaning and feature engineering |
| `analysis.py` | Step 2: runs the SQL in SQLite, builds charts, saves `results.json` |
| `build_excel.py` | Step 3: builds `excel/churn_summary.xlsx` |
| `charts/` | 8 charts made with Matplotlib |

## Data cleaning
1. Trimmed stray spaces in text columns and renamed columns (`tenure` to `Tenure_Months`, `customerID` to `Customer_ID`, etc.).
2. `Total_Charges` was stored as text because **11 values were blank**. All 11 are new customers with tenure 0 who have not been billed yet, so they were set to 0 (checked with an assertion).
3. Checked duplicates (0 found, `Customer_ID` is unique) and nulls (0 after the fix above).
4. Converted `Senior_Citizen` from 0/1 to No/Yes and created `Churn_Flag` (1 = churned) so churn rate is a simple average.
5. Kept the category "No internet service" separate instead of merging it into "No". These customers churn far less (7.4%) and merging would hide the real effect of services like Tech Support. The SQL add-on analysis filters to internet customers only.
6. New columns: `Tenure_Group` (0-12, 13-24, 25-48, 49-72 months), `Charge_Band` (Low up to $35, Medium $35-70, High above $70), `Add_On_Count` (0 to 6 add-on services) and `Auto_Pay`.

## Key findings
- **Overall:** 1,869 of 7,043 customers churned (**26.5%**). Their monthly charges add up to about **$139K per month (about $1.67M a year)**, which is 30.5% of monthly revenue.
- **Contract is the biggest driver.** Month-to-month customers churn at **42.7%**, one-year at 11.3% and two-year at 2.8%. Month-to-month customers account for **87%** of lost revenue.
- **The first year is the danger zone.** Customers with 0-12 months tenure churn at **47.4%**, falling to 9.5% after four years. Churned customers stayed 18 months on average vs 37.6 months for retained ones.
- **Fiber optic churns at 41.9%** vs 19.0% for DSL, and fiber customers pay the most ($91.50 per month on average).
- **Electronic check payers churn at 45.3%**, versus 15.2% to 19.1% for other payment methods. Customers on automatic payment churn at 16.0% vs 34.7% for the rest.
- **Support services matter.** Internet customers without Online Security or Tech Support churn at about 42%, vs about 15% with them. Streaming services show almost no difference. Internet customers with no add-ons churn at 52.2%, those with all six at 5.3%. Because Tech Support customers are mostly on longer contracts (40% two-year vs 7%), the effect was re-checked inside the month-to-month group only: churn is still 50.4% without Tech Support vs 30.7% with it (query 13).
- **Other segments:** senior citizens 41.7% (vs 23.6%), no partner 33.0% (vs 19.7%), no dependents 31.3% (vs 15.5%). Gender makes no difference (26.9% vs 26.2%).
- **Highest-risk segment:** month-to-month + fiber optic + electronic check, **60.4% churn** across 1,307 customers.

## Recommendations
1. Offer discounts or perks for moving **month-to-month customers to a 1- or 2-year contract**, especially in their first 12 months.
2. Run a **first-year onboarding and check-in programme** (calls or offers at months 1 to 3), because nearly half of new customers leave in year one.
3. Investigate **fiber optic price and service quality**, since the most expensive service has the highest churn.
4. Encourage **automatic payment** with a small bill credit for customers who use electronic check.
5. Bundle **Online Security and Tech Support** (for example free for 3 months) for new month-to-month customers, and test whether it reduces churn.
6. Treat month-to-month + fiber + electronic check customers as the priority retention list.

## Limitations
- This is an association analysis, not proof of cause. Customers with Tech Support are also more likely to be on longer contracts, so part of the effect is shared with contract type (query 13 shows the gap shrinks but stays large). Recommendations should be tested with a small pilot (A/B test).
- The dataset is a sample and has no dates, so churn over calendar time cannot be studied.
- No cost or location data, so profitability by region is not possible.

## How to run
```
python -m venv .venv
.venv\Scripts\activate          (Windows)
pip install -r requirements.txt
python prepare_data.py
python analysis.py
python build_excel.py
```
Then open `dashboard/POWER_BI_GUIDE.md` to build the Power BI dashboard.

## Author
Akshay Kumar | BCA, GNIOT
