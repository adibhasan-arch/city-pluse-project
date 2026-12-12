"""
BI Layer - Business Intelligence Visualizations (scripts/bi.py)
Reads data/silver_data.csv and reports/gold_*.csv summary tables,
and generates 11 PNG charts inside the reports/ directory using Matplotlib.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

# Ensure output folder exists
os.makedirs("reports", exist_ok=True)

# Use a clean built-in Matplotlib style
plt.style.use("ggplot")

# Load Silver dataset and Gold CSV summaries
df_silver = pd.read_csv("data/silver_data.csv")
df_attended = df_silver[df_silver["Booking_Status"] == "Attended"]

kpi_df = pd.read_csv("reports/gold_kpi_summary.csv")
city_df = pd.read_csv("reports/gold_city_leaderboard.csv")
service_df = pd.read_csv("reports/gold_service_category.csv")
top5_df = pd.read_csv("reports/gold_top5_packages.csv")
monthly_df = pd.read_csv("reports/gold_monthly_trend.csv")
dow_df = pd.read_csv("reports/gold_day_of_week.csv")
lead_perf_df = pd.read_csv("reports/gold_lead_time_performance.csv")
tier_df = pd.read_csv("reports/gold_membership_tier.csv")
status_df = pd.read_csv("reports/gold_booking_status_overall.csv")
lead_rating_df = pd.read_csv("reports/gold_lead_time_vs_rating.csv")
voucher_df = pd.read_csv("reports/gold_voucher_elasticity.csv")
payment_city_df = pd.read_csv("reports/gold_payment_by_city.csv", index_col="Center_City")

# ---------------------------------------------------------
# Chart 1: Executive KPI Summary Card
# ---------------------------------------------------------
fig, axes = plt.subplots(2, 3, figsize=(13, 5.5))
fig.suptitle("City Pulse Booking — Executive KPI Summary (Attended)", fontsize=15, fontweight="bold")

kpi_map = dict(zip(kpi_df["Metric"], kpi_df["Value"]))
cards = [
    ("Total Attended Bookings", f"{int(kpi_map['Total Attended Bookings']):,}", "#2b5c8f"),
    ("Total Slots Booked", f"{int(kpi_map['Total Slots Booked']):,}", "#2e8b57"),
    ("Gross Revenue", f"${kpi_map['Gross Revenue']:,.2f}", "#4a6fa5"),
    ("Total Voucher Discount", f"${kpi_map['Total Voucher Discount']:,.2f}", "#d97706"),
    ("Net Revenue", f"${kpi_map['Net Revenue']:,.2f}", "#15803d"),
    ("Average Booking Value (ABV)", f"${kpi_map['Average Booking Value (ABV)']:,.2f}", "#7c3aed"),
]

for ax, (title, value, color) in zip(axes.flat, cards):
    ax.set_facecolor("#f8fafc")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor(color)
        spine.set_linewidth(2)
    ax.text(0.5, 0.62, value, ha="center", va="center", fontsize=20, fontweight="bold", color=color)
    ax.text(0.5, 0.25, title, ha="center", va="center", fontsize=10, color="#334155")

plt.tight_layout(rect=[0, 0, 1, 0.92])
plt.savefig("reports/01_kpi_summary.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 2: Net Revenue by City with % Share Labels
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(city_df["Center_City"], city_df["Net_Revenue"], color="#2563eb", width=0.55)
ax.set_title("Net Revenue by City (with Revenue Share %)", fontsize=13, fontweight="bold")
ax.set_xlabel("City")
ax.set_ylabel("Net Revenue ($)")
ax.set_ylim(0, city_df["Net_Revenue"].max() * 1.18)

for bar, (_, row) in zip(bars, city_df.iterrows()):
    height = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        height + city_df["Net_Revenue"].max() * 0.02,
        f"${height:,.0f}\n({row['Revenue_Share_Pct']:.1f}%)",
        ha="center",
        va="bottom",
        fontsize=9,
    )

plt.tight_layout()
plt.savefig("reports/02_city_revenue.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 3: Horizontal Bar Chart of Net Revenue by Service Category
# ---------------------------------------------------------
service_sorted = service_df.sort_values("Net_Revenue", ascending=True)
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(service_sorted["Service_Category"], service_sorted["Net_Revenue"], color="#0d9488", height=0.55)
ax.set_title("Net Revenue by Service Category", fontsize=13, fontweight="bold")
ax.set_xlabel("Net Revenue ($)")
ax.set_ylabel("Service Category")
ax.set_xlim(0, service_sorted["Net_Revenue"].max() * 1.18)

for bar in bars:
    width = bar.get_width()
    ax.text(
        width + service_sorted["Net_Revenue"].max() * 0.015,
        bar.get_y() + bar.get_height() / 2,
        f"${width:,.0f}",
        va="center",
        ha="left",
        fontsize=9,
    )

plt.tight_layout()
plt.savefig("reports/03_service_revenue.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 4: Top 5 Packages by Net Revenue
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(top5_df["Package_Code"], top5_df["Net_Revenue"], color="#7c3aed", width=0.55)
ax.set_title("Top 5 Service Packages by Net Revenue", fontsize=13, fontweight="bold")
ax.set_xlabel("Package Code")
ax.set_ylabel("Net Revenue ($)")
ax.set_ylim(0, top5_df["Net_Revenue"].max() * 1.18)

for bar, (_, row) in zip(bars, top5_df.iterrows()):
    height = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        height + top5_df["Net_Revenue"].max() * 0.02,
        f"${height:,.0f}\n({row['Service_Category']})",
        ha="center",
        va="bottom",
        fontsize=8,
    )

plt.tight_layout()
plt.savefig("reports/04_top5_packages.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 5: Monthly Net Revenue Trend with MoM Growth Annotations
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(
    monthly_df["Appointment_Month"],
    monthly_df["Net_Revenue"],
    marker="o",
    linewidth=2.5,
    color="#1d4ed8",
    label="Monthly Net Revenue",
)
ax.set_title("Monthly Net Revenue Trend & MoM Growth (%)", fontsize=13, fontweight="bold")
ax.set_xlabel("Appointment Month")
ax.set_ylabel("Net Revenue ($)")
ax.set_ylim(0, monthly_df["Net_Revenue"].max() * 1.2)
plt.xticks(rotation=45)

for idx, row in monthly_df.iterrows():
    if pd.notna(row["MoM_Growth_Pct"]):
        sign = "+" if row["MoM_Growth_Pct"] >= 0 else ""
        label_text = f"{sign}{row['MoM_Growth_Pct']:.1f}%"
        ax.annotate(
            label_text,
            xy=(row["Appointment_Month"], row["Net_Revenue"]),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color="#15803d" if row["MoM_Growth_Pct"] >= 0 else "#dc2626",
            fontweight="bold",
        )

ax.legend()
plt.tight_layout()
plt.savefig("reports/05_monthly_trend.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 6: Two-Panel Chart — Weekday & Lead Time Net Revenue
# ---------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Net Revenue by Day of Week and Lead Time Bucket", fontsize=14, fontweight="bold")

# Left panel: Weekday
bars1 = ax1.bar(dow_df["Appointment_DayOfWeek"], dow_df["Net_Revenue"], color="#2563eb", width=0.6)
ax1.set_title("Net Revenue by Day of Week")
ax1.set_xlabel("Day of Week")
ax1.set_ylabel("Net Revenue ($)")
ax1.tick_params(axis="x", rotation=30)
ax1.set_ylim(0, dow_df["Net_Revenue"].max() * 1.15)
for bar in bars1:
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width() / 2, h, f"${h:,.0f}", ha="center", va="bottom", fontsize=8)

# Right panel: Lead time bucket
bars2 = ax2.bar(lead_perf_df["Lead_Time_Bucket"], lead_perf_df["Net_Revenue"], color="#059669", width=0.55)
ax2.set_title("Net Revenue by Lead Time Bucket")
ax2.set_xlabel("Lead Time Bucket")
ax2.set_ylabel("Net Revenue ($)")
ax2.tick_params(axis="x", rotation=15)
ax2.set_ylim(0, lead_perf_df["Net_Revenue"].max() * 1.15)
for bar in bars2:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width() / 2, h, f"${h:,.0f}", ha="center", va="bottom", fontsize=8)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig("reports/06_day_and_leadtime.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 7: Membership Tier Net Revenue & Attendance Rate
# ---------------------------------------------------------
fig, ax1 = plt.subplots(figsize=(10, 5.5))
bars = ax1.bar(tier_df["Membership_Tier"], tier_df["Net_Revenue"], color="#3b82f6", width=0.5, label="Net Revenue ($)")
ax1.set_title("Net Revenue and Attendance Rate by Membership Tier", fontsize=13, fontweight="bold")
ax1.set_xlabel("Membership Tier")
ax1.set_ylabel("Net Revenue ($)", color="#1d4ed8")
ax1.set_ylim(0, tier_df["Net_Revenue"].max() * 1.6)

for bar in bars:
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width() / 2, h + tier_df["Net_Revenue"].max() * 0.02, f"${h:,.0f}", ha="center", va="bottom", fontsize=8)

ax2 = ax1.twinx()
ax2.plot(
    tier_df["Membership_Tier"],
    tier_df["Attendance_Rate_Pct"],
    color="#dc2626",
    marker="o",
    linewidth=2.5,
    label="Attendance Rate (%)",
)
ax2.set_ylabel("Attendance Rate (%)", color="#dc2626")
ax2.set_ylim(0, 105)

for x, y in zip(tier_df["Membership_Tier"], tier_df["Attendance_Rate_Pct"]):
    ax2.annotate(f"{y:.1f}%", xy=(x, y), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color="#dc2626", fontweight="bold")

# Combine legends from both axes
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

plt.tight_layout()
plt.savefig("reports/07_membership_tier.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 8: Booking Status Distribution
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 6))
colors = ["#16a34a", "#ef4444", "#f59e0b", "#3b82f6"]
wedges, texts, autotexts = ax.pie(
    status_df["Booking_Count"],
    labels=status_df["Booking_Status"],
    autopct="%1.1f%%",
    startangle=140,
    colors=colors[:len(status_df)],
    textprops={"fontsize": 10},
)
for autotext in autotexts:
    autotext.set_color("white")
    autotext.set_fontweight("bold")

ax.set_title("Booking Status Distribution (All Records)", fontsize=13, fontweight="bold")
ax.legend(
    [f"{row['Booking_Status']} ({row['Booking_Count']})" for _, row in status_df.iterrows()],
    title="Booking Status",
    loc="best",
)
plt.tight_layout()
plt.savefig("reports/08_booking_status.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 9: Mean Experience Rating by Lead Time Bucket
# ---------------------------------------------------------
corr_value = df_attended["Lead_Time_Days"].corr(df_attended["Experience_Rating"])
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(
    lead_rating_df["Lead_Time_Bucket"],
    lead_rating_df["Mean_Experience_Rating"],
    color="#f59e0b",
    width=0.5,
)
ax.set_title(
    f"Mean Experience Rating by Lead Time Bucket (Pearson r = {corr_value:.3f})",
    fontsize=13,
    fontweight="bold",
)
ax.set_xlabel("Lead Time Bucket")
ax.set_ylabel("Mean Experience Rating (1.0 - 5.0)")
ax.set_ylim(0, 5.5)

for bar in bars:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, h + 0.1, f"{h:.2f}", ha="center", va="bottom", fontsize=10, fontweight="bold")

plt.tight_layout()
plt.savefig("reports/09_leadtime_vs_rating.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 10: Average Net Revenue per Booking by Voucher Tier
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(
    voucher_df["Voucher_Tier"],
    voucher_df["Avg_Net_Revenue_Per_Booking"],
    color="#8b5cf6",
    width=0.5,
)
ax.set_title("Average Net Revenue per Booking by Voucher Tier", fontsize=13, fontweight="bold")
ax.set_xlabel("Voucher Discount Tier")
ax.set_ylabel("Average Net Revenue per Booking ($)")
ax.set_ylim(0, voucher_df["Avg_Net_Revenue_Per_Booking"].max() * 1.18)

for bar, (_, row) in zip(bars, voucher_df.iterrows()):
    h = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        h + voucher_df["Avg_Net_Revenue_Per_Booking"].max() * 0.02,
        f"${h:,.2f}\n(Avg {row['Avg_Slots_Per_Booking']:.2f} slots)",
        ha="center",
        va="bottom",
        fontsize=8.5,
    )

plt.tight_layout()
plt.savefig("reports/10_voucher_tier.png", dpi=150)
plt.close()

# ---------------------------------------------------------
# Chart 11: Stacked Bar Chart of Payment Mode Share (%) by City
# ---------------------------------------------------------
ax = payment_city_df.plot(kind="bar", stacked=True, figsize=(10, 6), colormap="tab10")
ax.set_title("Payment Mode Share (%) by City", fontsize=13, fontweight="bold")
ax.set_xlabel("City")
ax.set_ylabel("Share of Attended Bookings (%)")
ax.set_ylim(0, 105)
plt.xticks(rotation=0)
ax.legend(title="Payment Mode", bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout()
plt.savefig("reports/11_payment_by_city.png", dpi=150)
plt.close()

print("All 11 BI charts generated successfully in reports/!")
