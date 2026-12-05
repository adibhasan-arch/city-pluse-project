import argparse
import pandas as pd
import numpy as np

# ---------- Step 1: Command-Line Argument Setup ----------
parser = argparse.ArgumentParser(description="City Pulse Booking Analytics")
parser.add_argument(
    "--status",
    type=str,
    default="Attended",
    help="Booking status to filter revenue analytics (default: Attended)",
)
args = parser.parse_args()

# ---------- Step 2: Load Cleaned Data ----------
df_all = pd.read_csv("data/cleaned_booking_data.csv")
df_all["Appointment_Date"] = pd.to_datetime(df_all["Appointment_Date"])

# Keep a separate filtered dataset for realized revenue KPIs
df_filtered = df_all[df_all["Booking_Status"] == args.status].copy()

print(f"\n================ CITY PULSE ANALYTICS (Status: {args.status}) ================")
print(f"Total Bookings (All Statuses): {len(df_all)}")
print(f"Filtered Bookings ({args.status}): {len(df_filtered)}\n")

# ---------- Objective 1: Topline KPIs ----------
print("--- 1. TOPLINE KPIs ---")
total_bookings = len(df_filtered)
total_slots = df_filtered["Slots_Booked"].sum()
gross_rev = df_filtered["Gross_Booking_Value"].sum()
net_rev = df_filtered["Net_Booking_Value"].sum()
avg_booking_val = df_filtered["Net_Booking_Value"].mean()
avg_rating = df_filtered["Experience_Rating"].mean()

kpi_df = pd.DataFrame({
    "Metric": [
        "Total Bookings",
        "Total Slots Booked",
        "Gross Revenue",
        "Net Revenue",
        "Average Booking Value",
        "Average Experience Rating",
    ],
    "Value": [
        f"{total_bookings}",
        f"{total_slots}",
        f"{gross_rev:,.2f}",
        f"{net_rev:,.2f}",
        f"{avg_booking_val:,.2f}",
        f"{avg_rating:.2f}",
    ],
})
print(kpi_df.to_string(index=False))

# ---------- Objective 2: City & Zone Leaderboard ----------
print("\n--- 2. CITY & ZONE LEADERBOARD ---")
city_summary = (
    df_filtered.groupby(["Center_Zone", "Center_City"], as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Slots=("Slots_Booked", "sum"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
    .sort_values("Net_Revenue", ascending=False)
)
city_summary["Revenue_Share_%"] = (
    city_summary["Net_Revenue"] / city_summary["Net_Revenue"].sum() * 100
).round(2)
print(city_summary.to_string(index=False))

# ---------- Objective 3: Service Category & Top 5 Packages ----------
print("\n--- 3A. SERVICE CATEGORY PERFORMANCE ---")
service_summary = (
    df_filtered.groupby("Service_Category", as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Net_Revenue=("Net_Booking_Value", "sum"),
        Avg_Rating=("Experience_Rating", "mean"),
    )
    .sort_values("Net_Revenue", ascending=False)
)
service_summary["Avg_Rating"] = service_summary["Avg_Rating"].round(2)
print(service_summary.to_string(index=False))

print("\n--- 3B. TOP 5 PACKAGES BY NET REVENUE ---")
top_packages = (
    df_filtered.groupby(["Package_Code", "Service_Category"], as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
    .sort_values("Net_Revenue", ascending=False)
    .head(5)
)
print(top_packages.to_string(index=False))

# ---------- Objective 4: Monthly Revenue & MoM Growth ----------
print("\n--- 4. MONTHLY REVENUE & MoM GROWTH ---")
monthly_summary = (
    df_filtered.groupby("Booking_Month", as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
    .sort_values("Booking_Month")
)
monthly_summary["MoM_Growth_%"] = (
    monthly_summary["Net_Revenue"].pct_change() * 100
).round(2)
print(monthly_summary.to_string(index=False))

# ---------- Objective 5: Day-of-Week Demand & Weekend vs Weekday Split ----------
print("\n--- 5A. DAY-OF-WEEK DEMAND ---")
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
dow_summary = (
    df_filtered.groupby("Booking_DayOfWeek", as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Slots=("Slots_Booked", "sum"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
)
dow_summary["Booking_DayOfWeek"] = pd.Categorical(
    dow_summary["Booking_DayOfWeek"], categories=day_order, ordered=True
)
dow_summary = dow_summary.sort_values("Booking_DayOfWeek")
print(dow_summary.to_string(index=False))

print("\n--- 5B. WEEKEND VS WEEKDAY SPLIT ---")
df_filtered["Day_Type"] = np.where(
    df_filtered["Booking_DayOfWeek"].isin(["Saturday", "Sunday"]), "Weekend", "Weekday"
)
weekend_split = (
    df_filtered.groupby("Day_Type", as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
)
weekend_split["Revenue_Share_%"] = (
    weekend_split["Net_Revenue"] / weekend_split["Net_Revenue"].sum() * 100
).round(2)
print(weekend_split.to_string(index=False))

# ---------- Objective 6: Membership Tier Value & Repeat Rate ----------
print("\n--- 6. MEMBERSHIP TIER VALUE & REPEAT RATE ---")
tier_summary = (
    df_filtered.groupby("Membership_Tier", as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Avg_Booking_Value=("Net_Booking_Value", "mean"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
    .sort_values("Net_Revenue", ascending=False)
)
tier_summary["Avg_Booking_Value"] = tier_summary["Avg_Booking_Value"].round(2)
print(tier_summary.to_string(index=False))

# Repeat rate excludes WALK-IN guests
members_only = df_filtered[df_filtered["Member_ID"] != "WALK-IN"]
member_counts = members_only["Member_ID"].value_counts()
repeat_members = (member_counts > 1).sum()
total_unique_members = len(member_counts)
repeat_rate = (repeat_members / total_unique_members * 100) if total_unique_members > 0 else 0
print(
    f"\nRegistered Members: {total_unique_members} | "
    f"Repeat Members (>1 booking): {repeat_members} | "
    f"Repeat Rate: {repeat_rate:.2f}%"
)

# ---------- Objective 7: Status Leakage Audit (All Bookings) ----------
print("\n--- 7. STATUS LEAKAGE AUDIT (ALL BOOKINGS) ---")
leakage_summary = (
    df_all.groupby("Booking_Status", as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Net_Value=("Net_Booking_Value", "sum"),
    )
    .sort_values("Bookings", ascending=False)
)
leakage_summary["Booking_Share_%"] = (
    leakage_summary["Bookings"] / len(df_all) * 100
).round(2)
leakage_summary["Value_Share_%"] = (
    leakage_summary["Net_Value"] / df_all["Net_Booking_Value"].sum() * 100
).round(2)
print(leakage_summary.to_string(index=False))

# ---------- Objective 8: Lead Time Windows vs Rating & No-Show Rate (All Bookings) ----------
print("\n--- 8. LEAD TIME WINDOWS VS RATING & NO-SHOW RATE ---")
lead_bins = [-1, 0, 3, 7, 14, 999]
lead_labels = ["Same Day (0d)", "1-3 Days", "4-7 Days", "8-14 Days", "15+ Days"]
df_all["Lead_Time_Window"] = pd.cut(df_all["Lead_Time_Days"], bins=lead_bins, labels=lead_labels)
df_all["Is_No_Show"] = (df_all["Booking_Status"] == "No-Show").astype(int)

lead_summary = (
    df_all.groupby("Lead_Time_Window", as_index=False, observed=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Avg_Rating=("Experience_Rating", "mean"),
        No_Show_Rate_Pct=("Is_No_Show", lambda x: round(x.mean() * 100, 2)),
    )
)

lead_summary["Avg_Rating"] = lead_summary["Avg_Rating"].round(2)
print(lead_summary.to_string(index=False))

corr = df_all["Lead_Time_Days"].corr(df_all["Experience_Rating"])
print(f"Lead Time vs Experience Rating Correlation: {corr:.4f}")

# ---------- Objective 9: Voucher Discount Tiers ----------
print("\n--- 9. VOUCHER DISCOUNT TIERS ---")
voucher_bins = [-0.01, 0.0, 0.10, 0.20, 1.0]
voucher_labels = ["No Discount (0%)", "Low (1-10%)", "Medium (11-20%)", "High (>20%)"]
df_filtered["Voucher_Tier"] = pd.cut(
    df_filtered["Voucher_Discount"], bins=voucher_bins, labels=voucher_labels
)
voucher_summary = (
    df_filtered.groupby("Voucher_Tier", as_index=False, observed=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Avg_Net_Value=("Net_Booking_Value", "mean"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
)
voucher_summary["Avg_Net_Value"] = voucher_summary["Avg_Net_Value"].round(2)
print(voucher_summary.to_string(index=False))

# ---------- Objective 10: Payment Mode Share & City Cross-Tab ----------
print("\n--- 10A. PAYMENT MODE SHARE ---")
payment_summary = (
    df_filtered.groupby("Payment_Mode", as_index=False)
    .agg(
        Bookings=("Booking_ID", "count"),
        Net_Revenue=("Net_Booking_Value", "sum"),
    )
    .sort_values("Bookings", ascending=False)
)
payment_summary["Booking_Share_%"] = (
    payment_summary["Bookings"] / len(df_filtered) * 100
).round(2)
print(payment_summary.to_string(index=False))

print("\n--- 10B. PAYMENT MODE BY CITY (% ROW SHARE) ---")
city_payment_ct = (
    pd.crosstab(df_filtered["Center_City"], df_filtered["Payment_Mode"], normalize="index") * 100
).round(2)
print(city_payment_ct.to_string())

# ---------- Export Combined Summary Report ----------
report_frames = []
for section_name, frame in [
    ("Topline_KPIs", kpi_df),
    ("City_Leaderboard", city_summary),
    ("Service_Category", service_summary),
    ("Monthly_Revenue", monthly_summary),
    ("Day_Of_Week", dow_summary),
    ("Membership_Tier", tier_summary),
    ("Status_Leakage", leakage_summary),
    ("Lead_Time_Windows", lead_summary),
    ("Voucher_Tiers", voucher_summary),
    ("Payment_Mode", payment_summary),
]:
    temp = frame.copy()
    temp.insert(0, "Report_Section", section_name)
    report_frames.append(temp)

final_report = pd.concat(report_frames, ignore_index=True)
final_report.to_csv("data/booking_summary_report.csv", index=False)
print("\nSaved summary report to: data/booking_summary_report.csv")

