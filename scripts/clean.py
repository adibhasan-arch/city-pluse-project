import pandas as pd
import numpy as np

# ---------- Step 1: Load the data ----------
df = pd.read_csv("data/raw_data.csv")
rows_start = len(df)
print("Rows at start:", rows_start)

# ---------- Step 2: Remove duplicates (Objective 1) ----------
# Remove rows that are exactly the same
df = df.drop_duplicates()
print("After removing exact duplicates:", len(df))

# If the same Booking_ID appears again, keep the first one
df = df.drop_duplicates(subset="Booking_ID", keep="first")
print("After removing duplicate Booking_IDs:", len(df))

# ---------- Step 3: Strip extra spaces from text columns (Objective 2, part 1) ----------
text_cols = df.select_dtypes(include=["object", "string"]).columns
for col in text_cols:
    df[col] = df[col].str.strip()

print("Text columns cleaned:", list(text_cols))

# ---------- Step 4: Standardize casing (Objective 2, part 2) ----------
# Title Case for tier and service category
df["Membership_Tier"] = df["Membership_Tier"].str.title()
df["Service_Category"] = df["Service_Category"].str.title()

# Booking_Status: make everything lowercase, then map to the 4 standard values
status_map = {
    "attended": "Attended",
    "no-show": "No-Show",
    "cancelled": "Cancelled",
    "rescheduled": "Rescheduled",
}
df["Booking_Status"] = df["Booking_Status"].str.lower().map(status_map)

# ---------- Step 5: Payment mode mapping (Objective 2, part 3) ----------
payment_map = {
    "upi": "UPI",
    "credit card": "Credit Card",
    "cc": "Credit Card",
    "debit card": "Debit Card",
    "dc": "Debit Card",
    "digital wallet": "Digital Wallet",
    "wallet": "Digital Wallet",
    "pay at venue": "Pay at Venue",
    "venue": "Pay at Venue",
}
df["Payment_Mode"] = df["Payment_Mode"].str.lower().map(payment_map)
df["Payment_Mode"] = df["Payment_Mode"].fillna("Unknown")

# ---------- Step 6: City normalization (Objective 3) ----------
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

# ---------- Step 7: Parse dates (Objective 4) ----------
df["Appointment_Date"] = pd.to_datetime(
    df["Appointment_Date"], format="mixed", dayfirst=True, errors="coerce"
)
print("Invalid or missing dates:", df["Appointment_Date"].isna().sum())

# Drop rows where the date could not be read
df = df.dropna(subset=["Appointment_Date"])
print("Rows after dropping bad dates:", len(df))

# ---------- Quick checks ----------
print()
print(df["Booking_Status"].value_counts(dropna=False))
print(df["Payment_Mode"].value_counts(dropna=False))
print(df["Center_City"].value_counts(dropna=False))

# ---------- Step 8: Numeric string cleanup (Objective 5) ----------
# Slots_Booked: change words to numbers
df["Slots_Booked"] = df["Slots_Booked"].str.lower().replace({"two": "2", "three": "3"})
df["Slots_Booked"] = pd.to_numeric(df["Slots_Booked"], errors="coerce")

# Slot_Fee: remove $ and commas
df["Slot_Fee"] = df["Slot_Fee"].str.replace("$", "", regex=False)
df["Slot_Fee"] = df["Slot_Fee"].str.replace(",", "", regex=False)
df["Slot_Fee"] = pd.to_numeric(df["Slot_Fee"], errors="coerce")

# Lead_Time_Days: remove the word " days"
df["Lead_Time_Days"] = df["Lead_Time_Days"].str.replace(" days", "", regex=False)
df["Lead_Time_Days"] = pd.to_numeric(df["Lead_Time_Days"], errors="coerce")

# ---------- Step 9: Voucher discount cleanup (Objective 6) ----------
# Remember which values had a % sign, then remove the sign
has_percent = df["Voucher_Discount"].str.contains("%", na=False)
voucher = pd.to_numeric(
    df["Voucher_Discount"].str.replace("%", "", regex=False), errors="coerce"
)

# '15%' becomes 0.15
voucher = voucher.where(~has_percent, voucher / 100)

# Whole numbers like 10 become 0.10
voucher = voucher.where(voucher <= 1, voucher / 100)

# Blank becomes 0
voucher = voucher.fillna(0.0)

# Invalid values (below 0 or above 0.80) become 0
voucher = voucher.where((voucher >= 0) & (voucher <= 0.80), 0.0)
df["Voucher_Discount"] = voucher

# ---------- Step 10: Fill missing values (Objective 7) ----------
# Center_Zone: fill from the city
zone_map = {
    "Mumbai": "West",
    "Pune": "West",
    "Bengaluru": "South",
    "Hyderabad": "South",
    "Delhi": "North",
}
df["Center_Zone"] = df["Center_Zone"].fillna(df["Center_City"].map(zone_map))

# Walk-in guests have no Member_ID
df["Member_ID"] = df["Member_ID"].fillna("WALK-IN")

# Missing tier becomes Standard
df["Membership_Tier"] = df["Membership_Tier"].fillna("Standard")

# Slot_Fee: zero or negative is wrong, so make it blank, then fill with
# the median fee of the same Package_Code
df.loc[df["Slot_Fee"] <= 0, "Slot_Fee"] = np.nan
df["Slot_Fee"] = df["Slot_Fee"].fillna(
    df.groupby("Package_Code")["Slot_Fee"].transform("median")
)

# ---------- Quick checks ----------
print()
print("Voucher min and max:", df["Voucher_Discount"].min(), df["Voucher_Discount"].max())
print(df["Center_Zone"].value_counts(dropna=False))
print("Remaining nulls:")
print(df.isnull().sum())

# ---------- Step 11: Slots and lead time outliers (Objective 8) ----------
# Keep only valid slot counts (1 to 100), then make them whole numbers
rows_before = len(df)
df = df[(df["Slots_Booked"] > 0) & (df["Slots_Booked"] <= 100)]
df["Slots_Booked"] = df["Slots_Booked"].astype(int)
print()
print("Rows removed for invalid slots:", rows_before - len(df))

# Negative lead time is wrong, so make it blank, then fill with the median
df.loc[df["Lead_Time_Days"] < 0, "Lead_Time_Days"] = np.nan
lead_median = df["Lead_Time_Days"].median()
df["Lead_Time_Days"] = df["Lead_Time_Days"].fillna(lead_median).astype(int)

# ---------- Step 12: Experience rating (Objective 9) ----------
# Ratings must be between 1 and 5, anything else becomes blank
df.loc[(df["Experience_Rating"] < 1.0) | (df["Experience_Rating"] > 5.0),
       "Experience_Rating"] = np.nan

# Fill blanks with the median rating of the same Service_Category
df["Experience_Rating"] = df["Experience_Rating"].fillna(
    df.groupby("Service_Category")["Experience_Rating"].transform("median")
)
df["Experience_Rating"] = df["Experience_Rating"].round(1)

# ---------- Step 13: New columns (Objective 10) ----------
df["Gross_Booking_Value"] = df["Slots_Booked"] * df["Slot_Fee"]
df["Net_Booking_Value"] = df["Gross_Booking_Value"] * (1 - df["Voucher_Discount"])
df["Booking_Month"] = df["Appointment_Date"].dt.strftime("%Y-%m")
df["Booking_DayOfWeek"] = df["Appointment_Date"].dt.day_name()

# ---------- Step 14: Final check ----------
total_nulls = df.isnull().sum().sum()
print("Total nulls remaining:", total_nulls)

# ---------- Step 15: Cleaning summary ----------
print()
print("========== CLEANING SUMMARY ==========")
print("Rows at start        :", rows_start)
print("Rows at end          :", len(df))
print("Rows removed         :", rows_start - len(df))
print("Columns at end       :", df.shape[1])
print("Date range           :", df["Appointment_Date"].min().date(),
      "to", df["Appointment_Date"].max().date())
print("Total Net Value      :", round(df["Net_Booking_Value"].sum(), 2))
print("======================================")

# ---------- Step 16: Save the cleaned file ----------
df.to_csv("data/cleaned_booking_data.csv", index=False)
print("Saved: data/cleaned_booking_data.csv")