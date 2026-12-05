# city-pluse-project
# City Pulse Booking — Omnichannel Appointment & Studio Analytics

## 1. Project Overview
City Pulse Booking is a Python data engineering and analytics pipeline built for a multi-city retail services and consultation business. The pipeline cleans noisy omnichannel booking records and generates operational, financial, and customer retention insights across five Indian metro hubs.

## 2. Folder Structure
```text
city-pulse-booking/
├── data/
│   ├── raw_data.csv                  # Original input dataset (1,235 rows)
│   ├── cleaned_booking_data.csv      # Hygiene-verified dataset (1,111 rows, 0 nulls)
│   └── booking_summary_report.csv    # Consolidated analytics summary tables
├── scripts/
│   ├── clean.py                      # End-to-end data cleaning and feature engineering
│   └── analysis.py                   # CLI-enabled KPI and operational reporting
├── requirement.txt                   # Python dependencies
├── setup.sh                          # Virtual environment setup script
└── readme.md                         # Project documentation and key findings
```

## 3. Setup & Execution

### Environment Setup
```bash
bash setup.sh
source .venv/Scripts/activate   # On macOS/Linux: source .venv/bin/activate
```

### Run Data Cleaning
```bash
python scripts/clean.py
```

### Run Analytics Report (CLI Options)
```bash
# Default analysis (filters realized revenue by 'Attended' bookings)
python scripts/analysis.py

# Filter revenue metrics by a specific booking status
python scripts/analysis.py --status Cancelled
python scripts/analysis.py --status No-Show
```

## 4. Data Hygiene & Cleaning Rules (`scripts/clean.py`)
1. **Deduplication:** Removed 30 exact row duplicates and 5 duplicate `Booking_ID` records (keeping first occurrence), reducing 1,235 rows to 1,200.
2. **Text & Status Standardization:** Stripped whitespace across all string columns, standardized `Membership_Tier` and `Service_Category` to Title Case, mapped `Booking_Status` to four canonical values (`Attended`, `No-Show`, `Cancelled`, `Rescheduled`), and mapped `Payment_Mode` variants (`cc`, `dc`, `wallet`, `venue`) while filling nulls as `Unknown`.
3. **City Normalization:** Consolidated spelling variants (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`) into five standard cities (`Mumbai`, `Bengaluru`, `Delhi`, `Pune`, `Hyderabad`).
4. **Date Parsing:** Parsed `Appointment_Date` using `format="mixed"` and `dayfirst=True` with `errors="coerce"`, dropping 45 unparseable or invalid calendar rows (leaving 1,155 rows).
5. **Numeric String Parsing:** Converted word numbers (`two`, `three`) in `Slots_Booked` to digits, stripped `$` and `,` from `Slot_Fee`, and removed `" days"` from `Lead_Time_Days`.
6. **Voucher Normalization:** Converted percentage strings (e.g., `15%`) and whole-number percentages (`10`) to decimal proportions, filled nulls with `0.0`, and reset out-of-range discounts (`< 0` or `> 0.80`) to `0.0`.
7. **Missing Value Imputation:** Mapped missing `Center_Zone` values from `Center_City`, labeled missing `Member_ID` entries as `WALK-IN`, defaulted missing `Membership_Tier` to `Standard`, and imputed invalid `Slot_Fee` values (`<= 0`) using the package-level median (`Package_Code`).
8. **Outlier Filtering & Lead Time Imputation:** Retained valid `Slots_Booked` within `[1, 100]` (removing 44 outlier rows for a final count of 1,111 rows) and imputed negative `Lead_Time_Days` using the dataset median.
9. **Rating Validation:** Replaced out-of-bounds `Experience_Rating` values (`< 1` or `> 5`) and nulls with the median rating per `Service_Category` rounded to 1 decimal place.
10. **Feature Engineering:** Created `Gross_Booking_Value`, `Net_Booking_Value`, `Booking_Month`, and `Booking_DayOfWeek`, achieving 0 remaining nulls across 19 columns.

## 5. Key Analytical Findings (`Attended` Baseline)
* **Topline Performance:** Across **850 attended bookings** (1,940 slots), realized net revenue reached **₹263,502.16** (from ₹286,839.87 gross revenue) with an average booking value of **₹310.00** and an average rating of **4.37 / 5.0**.
* **Top Market:** **Bengaluru** led all cities with **₹68,025.41** (**25.82%** revenue share), closely followed by **Mumbai** at **₹66,094.44** (**25.08%**).
* **Top Service & Package:** **Home Consultation** generated the highest category revenue (**₹87,303.91** across 194 bookings), anchored by top package **PKG-HC-502** (**₹47,162.83**).
* **Demand Patterns:** **Weekdays** drove **72.9%** of realized revenue (₹192,104.92), with **Tuesday** generating the highest single-day revenue (**₹42,928.08**) and **September 2025** marking the peak revenue month (**₹28,388.78**, +43.94% MoM).
* **Member Retention:** Among 312 registered members (excluding walk-ins), **224 booked more than once**, yielding a **71.79% repeat rate**. **Silver** tier contributed the highest total revenue (**₹93,790.13**), while **Gold** recorded the highest average booking value (**₹342.22**).
* **Revenue Leakage:** Across all 1,111 valid bookings, **23.49%** did not convert to attendance—led by **No-Shows** (**11.88%** of bookings; **₹43,440.00** in unrealized value), followed by **Rescheduled** (5.94%) and **Cancelled** (5.67%).
* **Lead Time Impact:** Experience rating shows a strong negative correlation with lead time (**r = -0.6230**), dropping from **4.62** for same-day bookings to **3.49** for bookings made 8–14 days in advance.
* **Payment Preferences:** **UPI** is the dominant payment mode (**34.24%** of attended bookings; **₹99,746.42**), peaking in Pune at **40.52%**.
