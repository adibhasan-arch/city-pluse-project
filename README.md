# City Pulse Booking — Appointment Scheduling & Center Analytics

## 1. Project Introduction

**City Pulse Booking** is a data engineering and business analytics capstone project built around a multi-city wellness and lifestyle appointment booking platform operating across **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**. The platform manages bookings across five service categories (**Home Consultation**, **Personal Styling**, **Wellness & Spa**, **Tech Repair**, and **Fitness Studio**) and multiple membership tiers (**Platinum**, **Gold**, **Silver**, **Standard**, plus **WALK-IN** guests).

The raw operations log (`data/raw_data.csv`, containing **1,235 records** from 2025) includes duplicate reservations, mixed date formats, inconsistent city spellings, currency symbols inside numeric fields, negative/outlier slot counts, and missing values. This project implements a modular **Medallion Architecture** pipeline (`Bronze → Silver → Gold → BI`) using Python, Pandas, NumPy, and Matplotlib to clean the data, engineer business features, compute KPIs, and generate executive charts.

---

## 2. Project Objectives

1. **Bronze Layer (`scripts/bronze.py`):** Clean and standardize raw booking logs through 10 data-hygiene steps (deduplication, text normalization, city canonicalization, mixed-format date parsing, numeric string sanitization, voucher normalization, domain-driven imputation, outlier filtering, rating validation, and zero-null verification).
2. **Silver Layer (`scripts/silver.py`):** Enrich the cleaned dataset with 7 business feature sets (Gross/Net Revenue, Voucher Amount, calendar attributes, weekend flag, voucher tiers, lead time buckets, walk-in flag, and revenue lost to cancellations/no-shows).
3. **Gold Layer (`scripts/gold.py`):** Compute 10 analytical summaries (with an optional `--city` CLI filter) and export summary CSV tables to `reports/`.
4. **BI Layer (`scripts/bi.py`):** Generate 11 formatted Matplotlib visualizations in `reports/` covering KPIs, city/service performance, monthly trends, membership attendance, booking status leakage, lead-time satisfaction, voucher elasticity, and payment adoption.

---

## 3. Technologies Used

- **Python 3** (standard library: `argparse`, `os`, `sys`)
- **Pandas (`>=2.0.0`)** — data loading, cleaning, grouping, crosstabs, and CSV exports
- **NumPy (`>=1.24.0`)** — missing-value handling (`np.nan`) and conditional array logic (`np.where`)
- **Matplotlib (`>=3.7.0`)** — executive KPI cards, bar charts, line charts, pie charts, dual-axis charts, and stacked bar charts

---

## 4. Project Folder Structure

```text
city-pluse-project/
├── README.md
├── requirement.txt
├── setup.sh
├── data/
│   ├── raw_data.csv              # 1,235 raw booking records (input)
│   ├── bronze_data.csv           # 1,111 cleaned records (Bronze output)
│   └── silver_data.csv           # 1,111 enriched records, 25 columns (Silver output)
├── scripts/
│   ├── bronze.py                 # Layer 1: Data cleaning (10 objectives)
│   ├── silver.py                 # Layer 2: Feature enrichment (7 objectives)
│   ├── gold.py                   # Layer 3: Business analytics & --city CLI (10 objectives)
│   └── bi.py                     # Layer 4: Matplotlib visualizations (11 charts)
└── reports/
    ├── gold_*.csv                # 14 Gold summary CSV reports
    └── 01_*.png ... 11_*.png     # 11 BI chart images
```

---

## 5. Medallion Pipeline Architecture

### Bronze Layer (`scripts/bronze.py`)
Reads `data/raw_data.csv` (1,235 rows) and produces `data/bronze_data.csv` (1,111 rows, 0 nulls):
- **Deduplication:** Drops 30 exact duplicate rows and 5 duplicate `Booking_ID` rows (keeping the first record).
- **Text & Payment Standardization:** Strips whitespace, applies Title Case to `Service_Category`, `Membership_Tier`, and `Booking_Status`, maps `Payment_Mode` abbreviations (`CC` → `Credit Card`, `DC` → `Debit Card`, `Wallet` → `Digital Wallet`, `Venue` → `Pay at Venue`, `UPI` → `UPI`), and fills missing payment modes with `Unknown`.
- **City Normalization:** Maps variants (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`, uppercase/lowercase) to 5 canonical names: `Mumbai`, `Pune`, `Bengaluru`, `Delhi`, and `Hyderabad`.
- **Date Parsing:** Uses `pd.to_datetime(..., format="mixed", dayfirst=True, errors="coerce")` and drops 45 rows with null/invalid dates (`2025-02-30`, `2025-13-45`, `INVALID_DATE`).
- **Numeric Sanitization & Voucher Scaling:** Converts `'two'`/`'three'` in `Slots_Booked`, removes `$`/`,` from `Slot_Fee`, removes `' days'` from `Lead_Time_Days`, and normalizes `Voucher_Discount` into `[0.0, 0.50]` (converting `'15%'` or `15` to `0.15`, and resetting invalid values like `-0.1`, `99`, `150` to `0.0`).
- **Imputation & Outlier Removal:** Imputes `Center_Zone` from `Center_City`, fills missing `Member_ID` with `WALK-IN` and `Membership_Tier` with `Standard`, imputes invalid `Slot_Fee <= 0` using package-level medians, drops 44 rows with invalid `Slots_Booked` (`<= 0` or `> 20`), imputes negative/null `Lead_Time_Days` with the column median, and validates/imputes `Experience_Rating` (`1.0–5.0`) using service-category medians.

### Silver Layer (`scripts/silver.py`)
Reads `data/bronze_data.csv` and produces `data/silver_data.csv` (1,111 rows, 25 columns, 0 nulls):
- **Revenue Features:** `Gross_Revenue = Slots_Booked * Slot_Fee`, `Net_Revenue = Gross_Revenue * (1 - Voucher_Discount)`, `Voucher_Amount = Gross_Revenue - Net_Revenue`.
- **Calendar Features:** `Appointment_Month` (`YYYY-MM`), `Appointment_DayOfWeek` (`Monday`–`Sunday`), and `Is_Weekend` (`True` for Saturday/Sunday).
- **Segmentation Buckets:**
  - `Voucher_Tier`: `0% (Full Price)`, `1%–10% (Low)`, `11%–20% (Medium)`, `>20% (Deep)`
  - `Lead_Time_Bucket`: `Same-Day` (0 days), `Short (1–3 days)`, `Standard (4–7 days)`, `Advance (>7 days)`
- **Operational Flags & Loss:** `Is_Walk_In` (`Member_ID == 'WALK-IN'`) and `Revenue_Lost` (equals `Gross_Revenue` for `Cancelled` and `No-Show`, `0.0` otherwise). All monetary columns are rounded to 2 decimal places.

### Gold Layer (`scripts/gold.py`)
Reads `data/silver_data.csv`, supports an optional `--city` CLI flag (default: `ALL`), prints 10 formatted tables to the console, and exports 14 CSV reports into `reports/`.

### BI Layer (`scripts/bi.py`)
Reads `data/silver_data.csv` and the Gold CSV reports in `reports/` to generate 11 presentation-ready PNG charts saved in `reports/`.

---

## 6. Installation & Execution Instructions

### Install Dependencies
Using `pip` directly:
```bash
pip install -r requirement.txt
```
Or using the setup script (Git Bash / Linux / macOS):
```bash
bash setup.sh
```

### Run the Complete Pipeline (in order)
Run all commands from the project root directory (`city-pluse-project/`):
```bash
python scripts/bronze.py
python scripts/silver.py
python scripts/gold.py --city ALL
python scripts/bi.py
```

### Optional City Filtering in Gold Layer
You can analyze a single city using the `--city` flag (case-insensitive):
```bash
python scripts/gold.py --city Mumbai
python scripts/gold.py --city Bengaluru
```
*(Re-run `python scripts/gold.py --city ALL` before running `python scripts/bi.py` to generate company-wide charts.)*

---

## 7. Generated Reports (`reports/`)

### Gold CSV Reports
| File | Description |
| :--- | :--- |
| `reports/gold_kpi_summary.csv` | Executive topline KPIs for attended bookings |
| `reports/gold_city_leaderboard.csv` | Net revenue, bookings, ABV, and share (%) by zone and city |
| `reports/gold_service_category.csv` | Revenue, slots booked, and avg voucher discount (%) by service line |
| `reports/gold_top5_packages.csv` | Top 5 `Package_Code`s ranked by Net Revenue |
| `reports/gold_monthly_trend.csv` | Monthly Net Revenue, bookings, and MoM growth (%) for 2025 |
| `reports/gold_day_of_week.csv` | Bookings, Net Revenue, and ABV across Monday–Sunday |
| `reports/gold_lead_time_performance.csv` | Bookings, Net Revenue, and ABV across lead time buckets |
| `reports/gold_membership_tier.csv` | Bookings, Net Revenue, ABV, and Attendance Rate (%) by tier + WALK-IN |
| `reports/gold_booking_status_overall.csv` | Overall status distribution and Gross Revenue lost |
| `reports/gold_booking_status_by_service.csv` | Status breakdown and Revenue Lost within each service category |
| `reports/gold_lead_time_vs_rating.csv` | Mean Experience Rating across lead time buckets |
| `reports/gold_voucher_elasticity.csv` | Average slots and Net Revenue per booking across voucher tiers |
| `reports/gold_payment_mode.csv` | Booking count, Net Revenue, share (%), and ABV by payment mode |
| `reports/gold_payment_by_city.csv` | Normalized cross-tabulation (%) of payment modes across cities |

### BI Chart Visualizations
1. `reports/01_kpi_summary.png` — Executive KPI summary cards
2. `reports/02_city_revenue.png` — Net Revenue by city with % share labels
3. `reports/03_service_revenue.png` — Horizontal bar chart of Net Revenue by service category
4. `reports/04_top5_packages.png` — Top 5 service packages by Net Revenue
5. `reports/05_monthly_trend.png` — Monthly Net Revenue trend with MoM growth (%) annotations
6. `reports/06_day_and_leadtime.png` — Two-panel chart of Net Revenue by weekday and lead time bucket
7. `reports/07_membership_tier.png` — Net Revenue and Attendance Rate (%) by membership tier
8. `reports/08_booking_status.png` — Booking status distribution pie chart
9. `reports/09_leadtime_vs_rating.png` — Mean Experience Rating by lead time bucket
10. `reports/10_voucher_tier.png` — Average Net Revenue per booking by voucher tier
11. `reports/11_payment_by_city.png` — Stacked bar chart of payment mode share (%) by city

![Executive KPI Summary](reports/01_kpi_summary.png)
![Net Revenue by City](reports/02_city_revenue.png)
![Monthly Revenue Trend](reports/05_monthly_trend.png)
![Booking Status Distribution](reports/08_booking_status.png)

---

## 8. Key Business Insights (2025 Dataset)

- **Topline Performance (Attended):** Out of **1,111** clean bookings, **850 (76.51%)** were attended across **1,940 slots**, generating **\$286,839.88** in Gross Revenue, **\$23,337.80** in voucher discounts, and **\$263,502.08** in Net Revenue (Average Booking Value: **\$310.00**).
- **Top Cities:** **Bengaluru** leads with **\$68,025.41** (**25.82%** share), closely followed by **Mumbai** at **\$66,094.40** (**25.08%** share). Together, Bengaluru and Mumbai generate over half (**50.90%**) of total Net Revenue, while **Pune** achieves the highest ABV (**\$330.91**).
- **Top Service Category & Package:** **Home Consultation** is the highest-grossing service category (**\$87,303.89**, 194 bookings), and package **`PKG-HC-502`** is the #1 package overall (**\$47,162.83**). **Wellness & Spa** leads in total slots booked (**417 slots**).
- **Revenue Leakage from No-Shows & Cancellations:** **No-Shows** (**132 bookings**, **11.88%**) and **Cancellations** (**63 bookings**, **5.67%**) cause **\$65,801.80** in lost Gross Revenue (**\$46,848.14** from No-Shows and **\$18,953.66** from Cancellations).
- **Lead Time Strongly Impacts Satisfaction:** Experience Rating declines steadily as booking lead time increases, with a strong negative Pearson correlation of **r = -0.6278** (`Same-Day`: **4.62**, `Short (1–3 days)`: **4.48**, `Standard (4–7 days)`: **4.15**, `Advance (>7 days)`: **3.46**).
- **Membership Tiers & Walk-Ins:** **Silver** members contribute the highest total Net Revenue (**\$86,552.44**), while **Gold** members achieve the highest ABV (**\$345.07**). **WALK-IN** guests have the highest attendance rate (**78.41%**), compared to **74.26%** for Platinum and **74.84%** for Gold.
- **Voucher Elasticity:** Full-price bookings (`0%`) generate the highest Average Net Revenue per booking (**\$347.15**), whereas medium discounts (`11%–20%`) drive the largest group sizes (**2.52 slots per booking**). Deep discounts (`>20%`) yield the lowest average Net Revenue (**\$201.36**).
- **Payment Adoption:** **UPI** is the dominant payment mode across every city (**37.85%** of Net Revenue, **\$99,746.39**, and highest ABV at **\$342.77**), reaching **40.52%** of attended bookings in Pune.
