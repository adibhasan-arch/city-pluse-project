"""
Bronze Layer - Data Cleaning (scripts/bronze.py)
Reads raw booking logs from data/raw_data.csv, applies 10 cleaning steps,
prints a row-audit log, checks for zero missing values, and saves data/bronze_data.csv.
"""

import pandas as pd
import numpy as np

# Load raw dataset
df = pd.read_csv("data/raw_data.csv")
rows_start = len(df)
print("========== BRONZE LAYER: ROW AUDIT LOG ==========")
print(f"1. Raw rows loaded                  : {rows_start}")

# ---------------------------------------------------------
# Objective 1: Booking Deduplication
# ---------------------------------------------------------
# First remove completely identical rows
df = df.drop_duplicates()
print(f"2. After exact drop_duplicates()    : {len(df)}")

# Next remove duplicate Booking_ID rows, keeping the first booking record
df = df.drop_duplicates(subset="Booking_ID", keep="first")
print(f"3. After unique Booking_ID filter   : {len(df)}")

# ---------------------------------------------------------
# Objective 2: Whitespace & Text Standardization
# ---------------------------------------------------------
# Strip leading and trailing spaces from every text column
text_columns = df.select_dtypes(include=["object", "string"]).columns
for col in text_columns:
    df[col] = df[col].str.strip()

# Standardize Service_Category, Membership_Tier, and Booking_Status to Title Case
df["Service_Category"] = df["Service_Category"].str.title()
df["Membership_Tier"] = df["Membership_Tier"].str.title()
df["Booking_Status"] = df["Booking_Status"].str.title()

# Standardize Payment_Mode abbreviations and fill missing payment modes with 'Unknown'
payment_map = {
    "cc": "Credit Card",
    "credit card": "Credit Card",
    "dc": "Debit Card",
    "debit card": "Debit Card",
    "wallet": "Digital Wallet",
    "digital wallet": "Digital Wallet",
    "venue": "Pay at Venue",
    "pay at venue": "Pay at Venue",
    "upi": "UPI",
}
df["Payment_Mode"] = df["Payment_Mode"].str.lower().map(payment_map)
df["Payment_Mode"] = df["Payment_Mode"].fillna("Unknown")

# ---------------------------------------------------------
# Objective 3: Center City Normalization
# ---------------------------------------------------------
# Map typos, abbreviations, and casing variants to 5 canonical city names
city_map = {
    "mumbai": "Mumbai",
    "mumabi": "Mumbai",
    "pune": "Pune",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}
df["Center_City"] = df["Center_City"].str.lower().map(city_map)

# ---------------------------------------------------------
# Objective 4: Multi-Format Date Parsing
# ---------------------------------------------------------
# Parse mixed date formats; invalid dates like '2025-02-30' or 'INVALID_DATE' become NaT
df["Appointment_Date"] = pd.to_datetime(
    df["Appointment_Date"], format="mixed", dayfirst=True, errors="coerce"
)
df = df.dropna(subset=["Appointment_Date"])
print(f"4. After dropping invalid/null dates: {len(df)}")

# ---------------------------------------------------------
# Objective 5: Numeric String Sanitization
# ---------------------------------------------------------
# Convert word numbers ('two', 'three') to digits in Slots_Booked, then convert to numeric
df["Slots_Booked"] = df["Slots_Booked"].str.lower().replace({"two": "2", "three": "3"})
df["Slots_Booked"] = pd.to_numeric(df["Slots_Booked"], errors="coerce")

# Remove '$' and ',' from Slot_Fee and convert to numeric
df["Slot_Fee"] = df["Slot_Fee"].str.replace("$", "", regex=False)
df["Slot_Fee"] = df["Slot_Fee"].str.replace(",", "", regex=False)
df["Slot_Fee"] = pd.to_numeric(df["Slot_Fee"], errors="coerce")

# Remove ' days' text from Lead_Time_Days and convert to numeric
df["Lead_Time_Days"] = df["Lead_Time_Days"].str.replace(" days", "", case=False, regex=False)
df["Lead_Time_Days"] = pd.to_numeric(df["Lead_Time_Days"], errors="coerce")

# ---------------------------------------------------------
# Objective 6: Voucher Discount Normalization
# ---------------------------------------------------------
# Track which values had a '%' sign so '15%' becomes 0.15
has_percent = df["Voucher_Discount"].str.contains("%", na=False)
voucher = pd.to_numeric(
    df["Voucher_Discount"].str.replace("%", "", regex=False), errors="coerce"
)

# Divide '%' values by 100
voucher = voucher.where(~has_percent, voucher / 100)

# Scale whole numbers (e.g., 10 -> 0.10, 30 -> 0.30)
voucher = voucher.where(voucher <= 1, voucher / 100)

# Fill missing discounts with 0.0 and reset out-of-bounds (< 0 or > 0.50) to 0.0
voucher = voucher.fillna(0.0)
voucher = voucher.where((voucher >= 0.0) & (voucher <= 0.50), 0.0)
df["Voucher_Discount"] = voucher

# ---------------------------------------------------------
# Objective 7: Domain-Driven Imputation
# ---------------------------------------------------------
# Fill missing Center_Zone using the city-to-zone mapping
zone_map = {
    "Mumbai": "West",
    "Pune": "West",
    "Bengaluru": "South",
    "Hyderabad": "South",
    "Delhi": "North",
}
df["Center_Zone"] = df["Center_Zone"].fillna(df["Center_City"].map(zone_map))

# Fill missing Member_ID for walk-in guests and missing Membership_Tier with 'Standard'
df["Member_ID"] = df["Member_ID"].fillna("WALK-IN")
df["Membership_Tier"] = df["Membership_Tier"].fillna("Standard")

# Replace zero or negative Slot_Fee with NaN, then fill using median fee per Package_Code
df.loc[df["Slot_Fee"] <= 0, "Slot_Fee"] = np.nan
df["Slot_Fee"] = df["Slot_Fee"].fillna(
    df.groupby("Package_Code")["Slot_Fee"].transform("median")
)

# ---------------------------------------------------------
# Objective 8: Slots & Lead Time Outlier Filtering
# ---------------------------------------------------------
# Keep valid slot counts between 1 and 20, then convert to integer
df = df[(df["Slots_Booked"] > 0) & (df["Slots_Booked"] <= 20)].copy()
df["Slots_Booked"] = df["Slots_Booked"].astype(int)
print(f"5. After filtering Slots_Booked     : {len(df)}")

# Replace negative Lead_Time_Days with NaN, then fill with the median and convert to integer
df.loc[df["Lead_Time_Days"] < 0, "Lead_Time_Days"] = np.nan
lead_median = df["Lead_Time_Days"].median()
df["Lead_Time_Days"] = df["Lead_Time_Days"].fillna(lead_median).astype(int)

# ---------------------------------------------------------
# Objective 9: Experience Rating Validation & Imputation
# ---------------------------------------------------------
# Valid ratings are between 1.0 and 5.0; set invalid ones to NaN
df.loc[
    (df["Experience_Rating"] < 1.0) | (df["Experience_Rating"] > 5.0),
    "Experience_Rating",
] = np.nan

# Impute missing ratings with the median rating of that Service_Category
df["Experience_Rating"] = df["Experience_Rating"].fillna(
    df.groupby("Service_Category")["Experience_Rating"].transform("median")
)
df["Experience_Rating"] = df["Experience_Rating"].round(1)

# ---------------------------------------------------------
# Objective 10: Verification & Clean Export
# ---------------------------------------------------------
remaining_nulls = df.isnull().sum().sum()
assert remaining_nulls == 0, f"Expected 0 nulls, but found {remaining_nulls}!"

print(f"6. Final clean row count            : {len(df)}")
print(f"   Total rows removed               : {rows_start - len(df)}")
print(f"   Remaining null values            : {remaining_nulls}")
print("=================================================")

df.to_csv("data/bronze_data.csv", index=False)
print("Saved cleaned Bronze dataset to: data/bronze_data.csv")
