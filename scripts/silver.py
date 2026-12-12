"""
Silver Layer - Data Enrichment (scripts/silver.py)
Reads cleaned bookings from data/bronze_data.csv, creates 7 sets of business features,
rounds monetary columns, verifies zero null values, and saves data/silver_data.csv.
"""

import pandas as pd

# Load Bronze dataset and parse Appointment_Date as datetime
df = pd.read_csv("data/bronze_data.csv")
df["Appointment_Date"] = pd.to_datetime(df["Appointment_Date"])

# ---------------------------------------------------------
# Objective 1: Revenue Features
# ---------------------------------------------------------
# Gross_Revenue = total fee before discount
df["Gross_Revenue"] = df["Slots_Booked"] * df["Slot_Fee"]

# Net_Revenue = revenue after applying voucher discount
df["Net_Revenue"] = df["Gross_Revenue"] * (1 - df["Voucher_Discount"])

# Voucher_Amount = total dollar discount given
df["Voucher_Amount"] = df["Gross_Revenue"] - df["Net_Revenue"]

# ---------------------------------------------------------
# Objective 2: Calendar Features
# ---------------------------------------------------------
df["Appointment_Month"] = df["Appointment_Date"].dt.strftime("%Y-%m")
df["Appointment_DayOfWeek"] = df["Appointment_Date"].dt.day_name()
df["Is_Weekend"] = df["Appointment_DayOfWeek"].isin(["Saturday", "Sunday"])

# ---------------------------------------------------------
# Objective 3: Voucher Tier Feature
# ---------------------------------------------------------
def get_voucher_tier(discount):
    if discount == 0:
        return "0% (Full Price)"
    elif discount <= 0.10:
        return "1%–10% (Low)"
    elif discount <= 0.20:
        return "11%–20% (Medium)"
    else:
        return ">20% (Deep)"


df["Voucher_Tier"] = df["Voucher_Discount"].apply(get_voucher_tier)

# ---------------------------------------------------------
# Objective 4: Lead Time Bucket Feature
# ---------------------------------------------------------
def get_lead_time_bucket(days):
    if days == 0:
        return "Same-Day"
    elif days <= 3:
        return "Short (1–3 days)"
    elif days <= 7:
        return "Standard (4–7 days)"
    else:
        return "Advance (>7 days)"


df["Lead_Time_Bucket"] = df["Lead_Time_Days"].apply(get_lead_time_bucket)

# ---------------------------------------------------------
# Objective 5: Walk-In Flag
# ---------------------------------------------------------
df["Is_Walk_In"] = df["Member_ID"] == "WALK-IN"

# ---------------------------------------------------------
# Objective 6: Revenue Loss Feature
# ---------------------------------------------------------
# Cancelled and No-Show bookings represent lost gross revenue
is_lost = df["Booking_Status"].isin(["Cancelled", "No-Show"])
df["Revenue_Lost"] = df["Gross_Revenue"].where(is_lost, 0.0)

# ---------------------------------------------------------
# Objective 7: Verification & Enriched Export
# ---------------------------------------------------------
# Round all monetary columns to 2 decimal places
money_cols = [
    "Slot_Fee",
    "Gross_Revenue",
    "Net_Revenue",
    "Voucher_Amount",
    "Revenue_Lost",
]
for col in money_cols:
    df[col] = df[col].round(2)

# Keep Voucher_Amount consistent with rounded Gross_Revenue and Net_Revenue
df["Voucher_Amount"] = (df["Gross_Revenue"] - df["Net_Revenue"]).round(2)

# Verify zero missing values
remaining_nulls = df.isnull().sum().sum()
assert remaining_nulls == 0, f"Expected 0 nulls, but found {remaining_nulls}!"

print("========== SILVER LAYER SUMMARY ==========")
print("Final shape  :", df.shape)
print("Final columns:", list(df.columns))
print("Null values  :", remaining_nulls)
print("==========================================")

df.to_csv("data/silver_data.csv", index=False)
print("Saved enriched Silver dataset to: data/silver_data.csv")
