"""Step 1: clean the raw Telco Customer Churn data.

Input : data/raw/telco_churn.csv
Output: data/processed/churn_clean.csv
Run   : python prepare_data.py
"""
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUT = Path("data/processed/churn_clean.csv")

RENAME = {
    "customerID": "Customer_ID", "gender": "Gender", "SeniorCitizen": "Senior_Citizen",
    "Partner": "Partner", "Dependents": "Dependents", "tenure": "Tenure_Months",
    "PhoneService": "Phone_Service", "MultipleLines": "Multiple_Lines",
    "InternetService": "Internet_Service", "OnlineSecurity": "Online_Security",
    "OnlineBackup": "Online_Backup", "DeviceProtection": "Device_Protection",
    "TechSupport": "Tech_Support", "StreamingTV": "Streaming_TV",
    "StreamingMovies": "Streaming_Movies", "Contract": "Contract",
    "PaperlessBilling": "Paperless_Billing", "PaymentMethod": "Payment_Method",
    "MonthlyCharges": "Monthly_Charges", "TotalCharges": "Total_Charges", "Churn": "Churn",
}
ADD_ONS = ["Online_Security", "Online_Backup", "Device_Protection",
           "Tech_Support", "Streaming_TV", "Streaming_Movies"]
FINAL_COLUMNS = [
    "Customer_ID", "Gender", "Senior_Citizen", "Partner", "Dependents",
    "Tenure_Months", "Tenure_Group", "Phone_Service", "Multiple_Lines",
    "Internet_Service", "Online_Security", "Online_Backup", "Device_Protection",
    "Tech_Support", "Streaming_TV", "Streaming_Movies", "Add_On_Count",
    "Contract", "Paperless_Billing", "Payment_Method", "Auto_Pay",
    "Monthly_Charges", "Charge_Band", "Total_Charges", "Churn", "Churn_Flag",
]


def find_raw() -> Path:
    path = RAW_DIR / "telco_churn.csv"
    if path.exists():
        return path
    raise FileNotFoundError(f"Put the Telco churn CSV at {path}")


def main() -> None:
    raw_path = find_raw()
    df = pd.read_csv(raw_path)
    n_raw, c_raw = df.shape
    print(f"raw file : {raw_path.name} -> {n_raw} rows x {c_raw} columns")

    # 1. Trim stray spaces in every text column
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].str.strip()

    # 2. Readable, SQL/DAX friendly column names
    df = df.rename(columns=RENAME)

    # 3. Total_Charges is text in the raw file because 11 values are blank.
    #    All 11 are brand-new customers (tenure 0) who have not been billed yet -> 0.
    total = pd.to_numeric(df["Total_Charges"], errors="coerce")
    blank = total.isna()
    assert (df.loc[blank, "Tenure_Months"] == 0).all(), "blank Total_Charges for tenured customer"
    print(f"Total_Charges blanks fixed (tenure 0 -> 0): {int(blank.sum())}")
    df["Total_Charges"] = total.fillna(0.0)

    # 4. Duplicates
    dup = int(df.duplicated().sum())
    df = df.drop_duplicates()
    assert df["Customer_ID"].is_unique, "Customer_ID is not unique"
    print(f"duplicates removed: {dup}")

    # 5. Senior_Citizen 0/1 -> No/Yes so every Yes/No column reads the same way
    df["Senior_Citizen"] = df["Senior_Citizen"].map({0: "No", 1: "Yes"})

    # 6. Target column as a 1/0 flag (easy to SUM and average)
    df["Churn_Flag"] = (df["Churn"] == "Yes").astype(int)

    # 7. Feature engineering
    df["Tenure_Group"] = pd.cut(
        df["Tenure_Months"], bins=[-1, 12, 24, 48, 72],
        labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"],
    ).astype(str)
    df["Charge_Band"] = pd.cut(
        df["Monthly_Charges"], bins=[0, 35, 70, 1000],
        labels=["1-Low", "2-Medium", "3-High"],
    ).astype(str)
    df["Add_On_Count"] = (df[ADD_ONS] == "Yes").sum(axis=1)
    df["Auto_Pay"] = df["Payment_Method"].str.contains("automatic").map({True: "Yes", False: "No"})

    # 8. Quality checks
    assert df.isna().sum().sum() == 0, "null values found"
    assert set(df["Churn"]) == {"Yes", "No"}
    assert df["Tenure_Months"].between(0, 72).all()
    assert (df["Monthly_Charges"] > 0).all()

    df = df[FINAL_COLUMNS].sort_values("Customer_ID").reset_index(drop=True)
    df.to_csv(OUT, index=False)
    print(f"clean file: {OUT} -> {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"churned: {int(df['Churn_Flag'].sum())} ({df['Churn_Flag'].mean():.2%})")


if __name__ == "__main__":
    main()
