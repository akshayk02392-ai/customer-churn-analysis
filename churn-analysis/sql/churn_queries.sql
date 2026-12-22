-- Telco Customer Churn: 13 analysis queries (SQLite syntax)
-- Table: customers  (loaded from data/churn_clean.csv)
-- Churn_Flag = 1 for customers who left, 0 for customers who stayed.
-- Each query starts with a "-- name:" line, which analysis.py uses to run them one by one.

-- name: 01_kpis
SELECT COUNT(*)                                              AS total_customers,
       SUM(Churn_Flag)                                       AS churned_customers,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)          AS churn_rate_pct,
       ROUND(AVG(Tenure_Months), 1)                          AS avg_tenure_months,
       ROUND(AVG(Monthly_Charges), 2)                        AS avg_monthly_charges,
       ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN Monthly_Charges ELSE 0 END), 2)       AS monthly_revenue_lost,
       ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN Monthly_Charges ELSE 0 END) * 12, 2)  AS annualised_revenue_lost,
       ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN Monthly_Charges ELSE 0 END) * 100.0
             / SUM(Monthly_Charges), 2)                      AS pct_of_monthly_revenue_lost
FROM customers;

-- name: 02_churn_by_contract
SELECT Contract,
       COUNT(*)                                     AS customers,
       SUM(Churn_Flag)                              AS churned,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(Monthly_Charges), 2)               AS avg_monthly_charges
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- name: 03_churn_by_internet_service
SELECT Internet_Service,
       COUNT(*)                                     AS customers,
       SUM(Churn_Flag)                              AS churned,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(Monthly_Charges), 2)               AS avg_monthly_charges
FROM customers
GROUP BY Internet_Service
ORDER BY churn_rate_pct DESC;

-- name: 04_churn_by_payment_method
SELECT Payment_Method,
       COUNT(*)                                     AS customers,
       SUM(Churn_Flag)                              AS churned,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY Payment_Method
ORDER BY churn_rate_pct DESC;

-- name: 05_churn_by_tenure_group
SELECT Tenure_Group,
       COUNT(*)                                     AS customers,
       SUM(Churn_Flag)                              AS churned,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY Tenure_Group
ORDER BY Tenure_Group;

-- name: 06_churn_by_demographics
SELECT 'Gender' AS factor, Gender AS segment, COUNT(*) AS customers, SUM(Churn_Flag) AS churned,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM customers GROUP BY Gender
UNION ALL
SELECT 'Senior Citizen', Senior_Citizen, COUNT(*), SUM(Churn_Flag),
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers GROUP BY Senior_Citizen
UNION ALL
SELECT 'Partner', Partner, COUNT(*), SUM(Churn_Flag),
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers GROUP BY Partner
UNION ALL
SELECT 'Dependents', Dependents, COUNT(*), SUM(Churn_Flag),
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers GROUP BY Dependents
UNION ALL
SELECT 'Paperless Billing', Paperless_Billing, COUNT(*), SUM(Churn_Flag),
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers GROUP BY Paperless_Billing
UNION ALL
SELECT 'Auto Pay', Auto_Pay, COUNT(*), SUM(Churn_Flag),
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers GROUP BY Auto_Pay
ORDER BY factor, segment;

-- name: 07_churn_by_charge_band
-- Low = up to $35, Medium = $35 to $70, High = above $70 per month
SELECT Charge_Band,
       COUNT(*)                                     AS customers,
       SUM(Churn_Flag)                              AS churned,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY Charge_Band
ORDER BY Charge_Band;

-- name: 08_addon_service_impact
-- Only internet customers (customers without internet cannot have these services)
SELECT 'Online Security' AS service, Online_Security AS has_service, COUNT(*) AS customers,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM customers WHERE Internet_Service <> 'No' GROUP BY Online_Security
UNION ALL
SELECT 'Online Backup', Online_Backup, COUNT(*), ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers WHERE Internet_Service <> 'No' GROUP BY Online_Backup
UNION ALL
SELECT 'Device Protection', Device_Protection, COUNT(*), ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers WHERE Internet_Service <> 'No' GROUP BY Device_Protection
UNION ALL
SELECT 'Tech Support', Tech_Support, COUNT(*), ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers WHERE Internet_Service <> 'No' GROUP BY Tech_Support
UNION ALL
SELECT 'Streaming TV', Streaming_TV, COUNT(*), ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers WHERE Internet_Service <> 'No' GROUP BY Streaming_TV
UNION ALL
SELECT 'Streaming Movies', Streaming_Movies, COUNT(*), ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers WHERE Internet_Service <> 'No' GROUP BY Streaming_Movies
ORDER BY service, has_service DESC;

-- name: 09_churn_by_addon_count
SELECT Add_On_Count,
       COUNT(*)                                     AS customers,
       SUM(Churn_Flag)                              AS churned,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM customers
WHERE Internet_Service <> 'No'
GROUP BY Add_On_Count
ORDER BY Add_On_Count;

-- name: 10_revenue_lost_by_contract
-- Window function: SUM(...) OVER () gives the grand total, so each row can show its share
SELECT Contract,
       SUM(Churn_Flag) AS churned_customers,
       ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN Monthly_Charges ELSE 0 END), 2) AS monthly_revenue_lost,
       ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN Monthly_Charges ELSE 0 END) * 100.0
             / SUM(SUM(CASE WHEN Churn_Flag = 1 THEN Monthly_Charges ELSE 0 END)) OVER (), 2) AS share_of_lost_revenue_pct
FROM customers
GROUP BY Contract
ORDER BY monthly_revenue_lost DESC;

-- name: 11_highest_risk_segments
-- CTE + RANK(): contract x internet service x payment method, at least 50 customers per segment
WITH segments AS (
    SELECT Contract, Internet_Service, Payment_Method,
           COUNT(*)                                     AS customers,
           SUM(Churn_Flag)                              AS churned,
           ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
    FROM customers
    GROUP BY Contract, Internet_Service, Payment_Method
    HAVING COUNT(*) >= 50
)
SELECT RANK() OVER (ORDER BY churn_rate_pct DESC) AS risk_rank,
       Contract, Internet_Service, Payment_Method, customers, churned, churn_rate_pct
FROM segments
ORDER BY risk_rank
LIMIT 10;

-- name: 12_churned_vs_retained_profile
SELECT Churn,
       COUNT(*)                         AS customers,
       ROUND(AVG(Tenure_Months), 1)     AS avg_tenure_months,
       ROUND(AVG(Monthly_Charges), 2)   AS avg_monthly_charges,
       ROUND(AVG(Total_Charges), 2)     AS avg_lifetime_charges,
       ROUND(AVG(Add_On_Count), 2)      AS avg_add_ons
FROM customers
GROUP BY Churn;

-- name: 13_support_effect_within_month_to_month
-- Control for contract type: do security and support still matter when everyone is on the same contract?
SELECT 'Tech Support' AS service, Tech_Support AS has_service, COUNT(*) AS customers,
       ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM customers
WHERE Contract = 'Month-to-month' AND Internet_Service <> 'No'
GROUP BY Tech_Support
UNION ALL
SELECT 'Online Security', Online_Security, COUNT(*), ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2)
FROM customers
WHERE Contract = 'Month-to-month' AND Internet_Service <> 'No'
GROUP BY Online_Security
ORDER BY service, has_service DESC;
