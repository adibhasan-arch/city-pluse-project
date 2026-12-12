"""
Gold Layer - Business Analytics (scripts/gold.py)
Reads enriched bookings from data/silver_data.csv, supports optional --city filtering,
prints 10 analytical summaries, and exports Gold CSV reports to reports/.
"""

import argparse
import os
import sys
import numpy as np
import pandas as pd

# ---------------------------------------------------------
# Command-Line Interface (--city filter, default: ALL)
# ---------------------------------------------------------
parser = argparse.ArgumentParser(description="City Pulse Booking Gold Analytics")
parser.add_argument(
    "--city",
    type=str,
    default="ALL",
    help="Filter analytics by city (e.g., Mumbai, Pune, Bengaluru, Delhi, Hyderabad) or ALL",
)
args = parser.parse_args()

# Ensure the reports folder exists
os.makedirs("reports", exist_ok=True)

# Load Silver dataset
df_silver = pd.read_csv("data/silver_data.csv")
df_silver["Appointment_Date"] = pd.to_datetime(df_silver["Appointment_Date"])

# Apply --city filter (case-insensitive)
city_input = args.city.strip()
if city_input.upper() == "ALL":
    df_city = df_silver.copy()
    city_label = "ALL"
else:
    matched = df_silver[df_silver["Center_City"].str.lower() == city_input.lower()].copy()
    if matched.empty:
        valid_cities = sorted(df_silver["Center_City"].unique())
        print(f"Error: City '{args.city}' not found. Valid options: ALL, {', '.join(valid_cities)}")
        sys.exit(1)
    df_city = matched
    city_label = df_city["Center_City"].iloc[0]

# Attended bookings are used for realized revenue KPIs
df_attended = df_city[df_city["Booking_Status"] == "Attended"].copy()

print(f"\n================ CITY PULSE GOLD ANALYTICS (City: {city_label}) ================")
print(f"Total Records (All Statuses): {len(df_city)}")
print(f"Attended Bookings           : {len(df_attended)}\n")

# ---------------------------------------------------------
# Objective 1: Executive Booking Topline KPIs
# ---------------------------------------------------------
print("--- 1. EXECUTIVE BOOKING TOPLINE KPIs ---")
total_attended = len(df_attended)
total_slots = int(df_attended["Slots_Booked"].sum())
gross_revenue = round(df_attended["Gross_Revenue"].sum(), 2)
total_discount = round(df_attended["Voucher_Amount"].sum(), 2)
net_revenue = round(df_attended["Net_Revenue"].sum(), 2)
abv = round(df_attended["Net_Revenue"].mean(), 2) if total_attended > 0 else 0.0

kpi_df = pd.DataFrame({
    "Metric": [
        "Total Attended Bookings",
        "Total Slots Booked",
        "Gross Revenue",
        "Total Voucher Discount",
        "Net Revenue",
        "Average Booking Value (ABV)",
    ],
    "Value": [
        total_attended,
        total_slots,
        gross_revenue,
        total_discount,
        net_revenue,
        abv,
    ],
})
print(kpi_df.to_string(index=False))
kpi_df.to_csv("reports/gold_kpi_summary.csv", index=False)

# ---------------------------------------------------------
# Objective 2: City & Zone Revenue Leaderboard
# ---------------------------------------------------------
print("\n--- 2. CITY & ZONE REVENUE LEADERBOARD ---")
city_leaderboard = (
    df_attended.groupby(["Center_Zone", "Center_City"], as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
        ABV=("Net_Revenue", "mean"),
    )
    .sort_values("Net_Revenue", ascending=False)
)
city_leaderboard["Net_Revenue"] = city_leaderboard["Net_Revenue"].round(2)
city_leaderboard["ABV"] = city_leaderboard["ABV"].round(2)
total_chain_rev = city_leaderboard["Net_Revenue"].sum()
city_leaderboard["Revenue_Share_Pct"] = (
    (city_leaderboard["Net_Revenue"] / total_chain_rev) * 100
).round(2) if total_chain_rev > 0 else 0.0

print(city_leaderboard.to_string(index=False))
city_leaderboard.to_csv("reports/gold_city_leaderboard.csv", index=False)

# ---------------------------------------------------------
# Objective 3: Service Category & Top 5 Package Performance
# ---------------------------------------------------------
print("\n--- 3A. SERVICE CATEGORY PERFORMANCE ---")
service_summary = (
    df_attended.groupby("Service_Category", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Slots_Booked=("Slots_Booked", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
        Avg_Voucher_Discount_Pct=("Voucher_Discount", lambda x: round(x.mean() * 100, 2)),
    )
    .sort_values("Net_Revenue", ascending=False)
)
service_summary["Net_Revenue"] = service_summary["Net_Revenue"].round(2)
print(service_summary.to_string(index=False))
service_summary.to_csv("reports/gold_service_category.csv", index=False)

print("\n--- 3B. TOP 5 PACKAGES BY NET REVENUE ---")
top5_packages = (
    df_attended.groupby(["Package_Code", "Service_Category"], as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Slots_Booked=("Slots_Booked", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
    )
    .sort_values("Net_Revenue", ascending=False)
    .head(5)
)
top5_packages["Net_Revenue"] = top5_packages["Net_Revenue"].round(2)
print(top5_packages.to_string(index=False))
top5_packages.to_csv("reports/gold_top5_packages.csv", index=False)

# ---------------------------------------------------------
# Objective 4: Monthly Booking Trend & MoM Growth
# ---------------------------------------------------------
print("\n--- 4. MONTHLY BOOKING TREND & MoM GROWTH ---")
monthly_trend = (
    df_attended.groupby("Appointment_Month", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
    )
    .sort_values("Appointment_Month")
)
monthly_trend["Net_Revenue"] = monthly_trend["Net_Revenue"].round(2)
monthly_trend["MoM_Growth_Pct"] = (
    monthly_trend["Net_Revenue"].pct_change() * 100
).round(2)
print(monthly_trend.to_string(index=False))
monthly_trend.to_csv("reports/gold_monthly_trend.csv", index=False)

# ---------------------------------------------------------
# Objective 5: Day-of-Week & Lead Time Performance
# ---------------------------------------------------------
print("\n--- 5A. DAY-OF-WEEK PERFORMANCE ---")
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
dow_perf = (
    df_attended.groupby("Appointment_DayOfWeek", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
        ABV=("Net_Revenue", "mean"),
    )
)
dow_perf["Appointment_DayOfWeek"] = pd.Categorical(
    dow_perf["Appointment_DayOfWeek"], categories=day_order, ordered=True
)
dow_perf = dow_perf.sort_values("Appointment_DayOfWeek")
dow_perf["Net_Revenue"] = dow_perf["Net_Revenue"].round(2)
dow_perf["ABV"] = dow_perf["ABV"].round(2)
print(dow_perf.to_string(index=False))
dow_perf.to_csv("reports/gold_day_of_week.csv", index=False)

print("\n--- 5B. LEAD TIME BUCKET PERFORMANCE ---")
lead_order = ["Same-Day", "Short (1–3 days)", "Standard (4–7 days)", "Advance (>7 days)"]
lead_perf = (
    df_attended.groupby("Lead_Time_Bucket", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
        ABV=("Net_Revenue", "mean"),
    )
)
lead_perf["Lead_Time_Bucket"] = pd.Categorical(
    lead_perf["Lead_Time_Bucket"], categories=lead_order, ordered=True
)
lead_perf = lead_perf.sort_values("Lead_Time_Bucket")
lead_perf["Net_Revenue"] = lead_perf["Net_Revenue"].round(2)
lead_perf["ABV"] = lead_perf["ABV"].round(2)
print(lead_perf.to_string(index=False))
lead_perf.to_csv("reports/gold_lead_time_performance.csv", index=False)

# ---------------------------------------------------------
# Objective 6: Membership Tier Revenue & Attendance Analysis
# ---------------------------------------------------------
print("\n--- 6. MEMBERSHIP TIER REVENUE & ATTENDANCE ANALYSIS ---")
# Group walk-in guests separately as 'WALK-IN' alongside registered membership tiers
df_city["Member_Group"] = np.where(
    df_city["Is_Walk_In"], "WALK-IN", df_city["Membership_Tier"]
)
df_city["Is_Attended"] = (df_city["Booking_Status"] == "Attended").astype(int)

tier_all = (
    df_city.groupby("Member_Group", as_index=False)
    .agg(
        Total_Bookings=("Booking_ID", "count"),
        Attended_Bookings=("Is_Attended", "sum"),
    )
)

df_att_tier = df_city[df_city["Booking_Status"] == "Attended"]
tier_rev = (
    df_att_tier.groupby("Member_Group", as_index=False)
    .agg(
        Net_Revenue=("Net_Revenue", "sum"),
        ABV=("Net_Revenue", "mean"),
    )
)

tier_analysis = pd.merge(tier_all, tier_rev, on="Member_Group", how="left").fillna(0.0)
tier_analysis["Attendance_Rate_Pct"] = (
    tier_analysis["Attended_Bookings"] / tier_analysis["Total_Bookings"] * 100
).round(2)
tier_analysis["Net_Revenue"] = tier_analysis["Net_Revenue"].round(2)
tier_analysis["ABV"] = tier_analysis["ABV"].round(2)

tier_order = ["Platinum", "Gold", "Silver", "Standard", "WALK-IN"]
tier_analysis["Member_Group"] = pd.Categorical(
    tier_analysis["Member_Group"], categories=tier_order, ordered=True
)
tier_analysis = tier_analysis.sort_values("Member_Group")
tier_analysis = tier_analysis.rename(columns={"Member_Group": "Membership_Tier"})
print(tier_analysis.to_string(index=False))
tier_analysis.to_csv("reports/gold_membership_tier.csv", index=False)

# ---------------------------------------------------------
# Objective 7: Booking Status & Cancellation/No-Show Loss Audit
# ---------------------------------------------------------
print("\n--- 7A. OVERALL BOOKING STATUS & REVENUE LOSS AUDIT ---")
status_overall = (
    df_city.groupby("Booking_Status", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Gross_Revenue=("Gross_Revenue", "sum"),
        Revenue_Lost=("Revenue_Lost", "sum"),
    )
    .sort_values("Booking_Count", ascending=False)
)
status_overall["Booking_Share_Pct"] = (
    status_overall["Booking_Count"] / len(df_city) * 100
).round(2)
status_overall["Gross_Revenue"] = status_overall["Gross_Revenue"].round(2)
status_overall["Revenue_Lost"] = status_overall["Revenue_Lost"].round(2)
print(status_overall.to_string(index=False))
status_overall.to_csv("reports/gold_booking_status_overall.csv", index=False)

print("\n--- 7B. BOOKING STATUS BREAKDOWN BY SERVICE CATEGORY ---")
status_by_service = (
    df_city.groupby(["Service_Category", "Booking_Status"], as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Revenue_Lost=("Revenue_Lost", "sum"),
    )
)
cat_totals = status_by_service.groupby("Service_Category")["Booking_Count"].transform("sum")
status_by_service["Status_Share_Pct"] = (
    status_by_service["Booking_Count"] / cat_totals * 100
).round(2)
status_by_service["Revenue_Lost"] = status_by_service["Revenue_Lost"].round(2)
print(status_by_service.to_string(index=False))
status_by_service.to_csv("reports/gold_booking_status_by_service.csv", index=False)

# ---------------------------------------------------------
# Objective 8: Lead Time vs. Experience Rating Correlation
# ---------------------------------------------------------
print("\n--- 8. LEAD TIME VS EXPERIENCE RATING (ATTENDED) ---")
lead_rating = (
    df_attended.groupby("Lead_Time_Bucket", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Mean_Experience_Rating=("Experience_Rating", "mean"),
    )
)
lead_rating["Lead_Time_Bucket"] = pd.Categorical(
    lead_rating["Lead_Time_Bucket"], categories=lead_order, ordered=True
)
lead_rating = lead_rating.sort_values("Lead_Time_Bucket")
lead_rating["Mean_Experience_Rating"] = lead_rating["Mean_Experience_Rating"].round(2)

pearson_corr = round(df_attended["Lead_Time_Days"].corr(df_attended["Experience_Rating"]), 4)
print(lead_rating.to_string(index=False))
print(f"Pearson Correlation (Lead_Time_Days vs Experience_Rating): {pearson_corr}")
lead_rating.to_csv("reports/gold_lead_time_vs_rating.csv", index=False)

# ---------------------------------------------------------
# Objective 9: Voucher Discount Tier Booking Elasticity
# ---------------------------------------------------------
print("\n--- 9. VOUCHER DISCOUNT TIER BOOKING ELASTICITY ---")
voucher_order = ["0% (Full Price)", "1%–10% (Low)", "11%–20% (Medium)", ">20% (Deep)"]
voucher_elasticity = (
    df_attended.groupby("Voucher_Tier", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Avg_Slots_Per_Booking=("Slots_Booked", "mean"),
        Avg_Net_Revenue_Per_Booking=("Net_Revenue", "mean"),
        Total_Net_Revenue=("Net_Revenue", "sum"),
    )
)
voucher_elasticity["Voucher_Tier"] = pd.Categorical(
    voucher_elasticity["Voucher_Tier"], categories=voucher_order, ordered=True
)
voucher_elasticity = voucher_elasticity.sort_values("Voucher_Tier")
voucher_elasticity["Avg_Slots_Per_Booking"] = voucher_elasticity["Avg_Slots_Per_Booking"].round(2)
voucher_elasticity["Avg_Net_Revenue_Per_Booking"] = voucher_elasticity["Avg_Net_Revenue_Per_Booking"].round(2)
voucher_elasticity["Total_Net_Revenue"] = voucher_elasticity["Total_Net_Revenue"].round(2)
print(voucher_elasticity.to_string(index=False))
voucher_elasticity.to_csv("reports/gold_voucher_elasticity.csv", index=False)

# ---------------------------------------------------------
# Objective 10: Payment Mode Adoption & City Cross-Tabulation
# ---------------------------------------------------------
print("\n--- 10A. PAYMENT MODE ADOPTION ---")
payment_summary = (
    df_attended.groupby("Payment_Mode", as_index=False)
    .agg(
        Booking_Count=("Booking_ID", "count"),
        Net_Revenue=("Net_Revenue", "sum"),
        ABV=("Net_Revenue", "mean"),
    )
    .sort_values("Net_Revenue", ascending=False)
)
payment_summary["Net_Revenue"] = payment_summary["Net_Revenue"].round(2)
payment_summary["ABV"] = payment_summary["ABV"].round(2)
total_pay_rev = payment_summary["Net_Revenue"].sum()
payment_summary["Revenue_Share_Pct"] = (
    (payment_summary["Net_Revenue"] / total_pay_rev) * 100
).round(2) if total_pay_rev > 0 else 0.0
print(payment_summary.to_string(index=False))
payment_summary.to_csv("reports/gold_payment_mode.csv", index=False)

print("\n--- 10B. PAYMENT MODE SHARE (%) BY CITY ---")
payment_by_city = (
    pd.crosstab(df_attended["Center_City"], df_attended["Payment_Mode"], normalize="index") * 100
).round(2)
print(payment_by_city.to_string())
payment_by_city.to_csv("reports/gold_payment_by_city.csv", index=True)

print("\nAll Gold CSV reports saved successfully in reports/!")