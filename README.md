# City Pulse Booking

### Omnichannel Appointment & Studio Analytics

## Project Team
* **Adib Hasan**
* **Hemanth Singh**
* **Sanika B Raj**
* **Shahiba Arshiya Banu**
* **Kudumala Ganga Siva Kumar Reddy**

---

## 1. Project Overview
**City Pulse Booking** is an end-to-end **Pandas & NumPy** data cleaning and analytics pipeline for studio and consultation hubs in **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**.

The company exported one year (2025) of booking logs: **1,235 raw records, 15 columns** (`data/raw_data.csv`). The data had duplicate IDs, four date formats, city typos, words instead of numbers, currency symbols, invalid discounts and ratings, and many missing values. Our pipeline cleans it and then answers business questions on revenue, demand, member value and cancellations.

---

## 2. Repository Structure
```text
city-pulse-booking/
├── readme.md
├── setup.sh
├── requirement.txt
├── data/
│   ├── raw_data.csv                 # Input: raw 2025 reservation logs
│   ├── cleaned_booking_data.csv     # Output of clean.py
│   └── booking_summary_report.csv   # Output of analysis.py
└── scripts/
    ├── clean.py                     # 10-step data cleaning & feature engineering
    └── analysis.py                  # 10-part business analysis (CLI)
```

---

## 3. How to Run
```bash
bash setup.sh                                  # creates .venv and installs pandas, numpy
source .venv/Scripts/activate                  # Windows (Mac/Linux: source .venv/bin/activate)
python scripts/clean.py
python scripts/analysis.py --status Attended   # --status is optional, default: Attended
```

---

## 4. Data Cleaning (`scripts/clean.py`)

| # | Objective | What we did |
|---|-----------|-------------|
| 1 | Deduplication | Removed exact duplicates (1,235 → 1,205) and repeated Booking IDs, keeping the first (→ 1,200) |
| 2 | Text standardization | Stripped spaces, fixed casing, mapped Booking Status and Payment Mode (CC → Credit Card, blanks → Unknown) |
| 3 | City normalization | Mapped all typos to 5 cities (Mumabi → Mumbai, hyd → Hyderabad, Bangalore → Bengaluru, New Delhi → Delhi) |
| 4 | Date parsing | Parsed mixed formats with `pd.to_datetime`; dropped 45 invalid dates (→ 1,155) |
| 5 | Numeric cleanup | Words to numbers (two → 2), removed `$`, commas and " days" |
| 6 | Voucher discount | Converted `15%` and `10` to decimals; invalid values (below 0 or above 0.80) reset to 0 |
| 7 | Imputation | Zone from city, `WALK-IN` for missing members, `Standard` tier, median fee per package |
| 8 | Outliers | Removed invalid slot counts (0, negative, 500, 999); negative lead time filled with median |
| 9 | Ratings | Ratings outside 1 to 5 filled with median per service category |
| 10 | Feature engineering | Added Gross Value, Net Value, Booking Month, Day of Week; verified zero nulls and exported |

---

## 5. Business Analysis (`scripts/analysis.py`)
Ten analyses, filtered by `--status` (default `Attended`): topline KPIs, city and zone leaderboard, service and top 5 packages, monthly revenue with MoM growth, day-of-week demand, membership tier value and repeat rate, no-show and cancellation leakage, lead time vs rating, voucher tier elasticity, and payment mode share by city. Results are printed as tables and saved to `data/booking_summary_report.csv`.

---

## 6. Tech Stack
Python 3 · pandas · numpy · argparse · VS C
