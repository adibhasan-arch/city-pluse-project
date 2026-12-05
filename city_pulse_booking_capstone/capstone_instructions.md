# Capstone Project: City Pulse Booking — Omnichannel Appointment & Studio Analytics

## 1. Project Overview
* **Project Name:** City Pulse Booking
* **Industry Domain:** Retail Services & Experience Booking (Multi-City Studio & Consultation Hubs)
* **Primary Technology:** Python (`pandas`, `numpy`)
* **Development Environment:** Visual Studio Code (VS Code)
* **Dataset:** `data/raw_data.csv` (1,235 raw appointment booking records across 5 major cities in 2025)

**Business Context:**  
City Pulse Booking manages in-store styling appointments, wellness spa sessions, tech repair benches, fitness studio classes, and home consultations across **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**. Operations extracted a full year of reservation logs (`raw_data.csv`), containing double-booked IDs, mixed calendar formats, walk-in member gaps, and invalid feedback entries. Your goal is to build a modular **Pandas data cleaning and booking analytics pipeline** in VS Code.

---

## 2. Required Project Structure
Create the following exact directory and file hierarchy in your VS Code workspace:

```text
city-pulse-booking/
├── readme.md
├── setup.sh
├── requirement.txt
├── data/
│   └── raw_data.csv
└── scripts/
    ├── clean.py
    └── analysis.py
```

*(Execution Outputs: `scripts/clean.py` exports `data/cleaned_booking_data.csv`, and `scripts/analysis.py` prints console analytical tables and exports `data/booking_summary_report.csv`.)*

---

## 3. VS Code Setup & Execution Guidelines

### Step 1: Initialize Workspace in VS Code
1. Create a folder named `city-pulse-booking` and place the provided `raw_data.csv` inside `city-pulse-booking/data/`.
2. Open VS Code, go to **File > Open Folder...**, and open `city-pulse-booking`.
3. Open the VS Code Integrated Terminal using `` Ctrl+` `` (Windows/Linux) or `` Cmd+` `` (macOS).

### Step 2: Configure `requirement.txt`
Create `requirement.txt` in the project root:
```text
pandas>=2.0.0
numpy>=1.24.0
```

### Step 3: Configure `setup.sh`
Create `setup.sh` in the project root to automate workspace folders, virtual environment creation, and library installation:
```bash
#!/usr/bin/env bash
set -e

echo "Initializing City Pulse Booking workspace..."
mkdir -p data scripts

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "Virtual environment created at .venv"
fi

source .venv/bin/activate
pip install --upgrade pip
pip install -r requirement.txt

echo "Setup complete! Activate via: source .venv/bin/activate"
```
*(Windows users can execute `setup.sh` in Git Bash inside VS Code or activate via `.venv\Scripts\activate`.)*

### Step 4: Select Interpreter & Execute Pipeline in VS Code
1. Run `bash setup.sh` in the terminal.
2. Open the Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`), choose **Python: Select Interpreter**, and select `./.venv/bin/python`.
3. Create `readme.md` documenting your project structure, data hygiene rules, CLI options, and utilization insights.
4. Run the pipeline sequentially (note that `analysis.py` accepts an optional `--status` CLI flag via `argparse`, defaulting to `'Attended'`):
   ```bash
   python scripts/clean.py
   python scripts/analysis.py --status Attended
   ```

---

## 4. Dataset Schema (`data/raw_data.csv`)

| Column Name | Expected Type | Description & Known Data Anomalies |
| :--- | :--- | :--- |
| `Booking_ID` | `str` | Unique reservation identifier (`BKG-30001` onward); contains exact duplicates and duplicate booking IDs. |
| `Appointment_Date` | `datetime64` | Scheduled service date in 2025; mixed formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `Mon DD, YYYY`, `YYYY/MM/DD`), nulls, and invalid dates (`2025-02-30`, `INVALID_DATE`). |
| `Center_City` | `str` | Experience center city; inconsistent casing, spaces, and typos (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`). |
| `Center_Zone` | `str` | Geographic zone (`West`, `South`, `North`); ~8% missing values. |
| `Member_ID` | `str` | Registered member ID (`MEM-2001` onward); extra spaces and missing values for walk-in guests. |
| `Membership_Tier` | `str` | Loyalty tier (`Platinum`, `Gold`, `Silver`, `Standard`); casing/spacing inconsistencies and nulls. |
| `Service_Category` | `str` | Experience vertical (`Wellness & Spa`, `Personal Styling`, `Tech Repair`, `Fitness Studio`, `Home Consultation`); inconsistent casing/spacing. |
| `Package_Code` | `str` | Service package SKU (e.g., `PKG-WS-101`). |
| `Slots_Booked` | `int` | Number of session slots/guests reserved; includes negative numbers, zeros, word numbers (`two`, `three`), and system glitches (`500`, `999`). |
| `Slot_Fee` | `float` | Base fee per slot in USD; includes `$` symbols, commas, negative fees, and missing values. |
| `Voucher_Discount` | `float` | Promo voucher discount; mixed representations (`0.15`, `15%`, `10`), invalid values (`-0.1`, `150`), and nulls. |
| `Payment_Mode` | `str` | Settlement mode (`UPI`, `Credit Card`, `Debit Card`, `Digital Wallet`, `Pay at Venue`); abbreviations (`CC`, `DC`, `Wallet`, `Venue`), mixed case, and nulls. |
| `Booking_Status` | `str` | Reservation outcome (`Attended`, `No-Show`, `Cancelled`, `Rescheduled`); inconsistent casing. |
| `Experience_Rating` | `float` | Post-session satisfaction score (`1.0` to `5.0`); includes nulls and out-of-range values (`0.0`, `-1.0`, `6.5`, `7.5`). |
| `Lead_Time_Days` | `int` | Advance booking window in days; includes `' days'` suffixes, negative values (`-2`), and nulls. |

---

## 5. Data Cleaning Objectives (`scripts/clean.py`)

Implement all **10 cleaning objectives** in `scripts/clean.py` using `pandas`:

1. **Booking Deduplication:** Remove exact duplicate rows (`drop_duplicates()`) and resolve duplicate `Booking_ID` records by retaining the first valid entry.
2. **Whitespace & Text Standardization:** Strip leading/trailing whitespace across all string columns and standardize casing (`Title Case` for `Membership_Tier` and `Service_Category`; normalize `Booking_Status` to `'Attended'`, `'No-Show'`, `'Cancelled'`, `'Rescheduled'`). Map `Payment_Mode` abbreviations (`'cc'`/`'credit card'` $\rightarrow$ `'Credit Card'`, `'dc'` $\rightarrow$ `'Debit Card'`, `'wallet'` $\rightarrow$ `'Digital Wallet'`, `'venue'`/`'pay at venue'` $\rightarrow$ `'Pay at Venue'`, `'upi'` $\rightarrow$ `'UPI'`, and nulls $\rightarrow$ `'Unknown'`).
3. **Center City Normalization:** Map all spelling variants and typos in `Center_City` to 5 canonical city names: `'Mumbai'` (`'Mumabi'`), `'Pune'`, `'Bengaluru'` (`'Bangalore'`), `'Delhi'` (`'New Delhi'`), and `'Hyderabad'` (`'hyd'`).
4. **Multi-Format Date Parsing:** Parse `Appointment_Date` across mixed date formats (`pd.to_datetime(..., format='mixed', dayfirst=True, errors='coerce')`) and drop rows with `NaT`.
5. **Numeric String Sanitization:** Convert word-based slot counts (`'two'` $\rightarrow$ `2`, `'three'` $\rightarrow$ `3`) to numeric; strip `$` and `,` from `Slot_Fee`; strip `' days'` suffixes from `Lead_Time_Days`; coerce all three columns to numeric types.
6. **Voucher Discount Normalization:** Standardize `Voucher_Discount` into clean decimal fractions (`0.0` to `0.80`) by parsing `%` strings (`'15%'` $\rightarrow$ `0.15`), rescaling whole numbers (`10` $\rightarrow$ `0.10`), filling nulls with `0.0`, and resetting invalid values (`< 0` or `> 0.80`) to `0.0`.
7. **Domain-Driven Imputation:** Impute missing `Center_Zone` from `Center_City` (`Mumbai`/`Pune` $\rightarrow$ `'West'`, `Bengaluru`/`Hyderabad` $\rightarrow$ `'South'`, `Delhi` $\rightarrow$ `'North'`); fill missing `Member_ID` with `'WALK-IN'`; fill missing `Membership_Tier` with `'Standard'`; replace `Slot_Fee <= 0` with `NaN` and impute using the median `Slot_Fee` per `Package_Code`.
8. **Slots & Lead-Time Outlier Handling:** Filter out invalid slot bookings (`Slots_Booked <= 0` or `Slots_Booked > 100`) and convert `Slots_Booked` to `int`; replace negative `Lead_Time_Days` (`< 0`) with `NaN` and impute missing values with the column median (`int`).
9. **Experience Rating Validation & Imputation:** Invalidate out-of-range `Experience_Rating` values (`< 1.0` or `> 5.0`) by setting them to `NaN`, then impute missing ratings using the median rating grouped by `Service_Category` (rounded to 1 decimal place).
10. **Feature Engineering & Export:** Create four derived columns—`Gross_Booking_Value` (`Slots_Booked * Slot_Fee`), `Net_Booking_Value` (`Gross_Booking_Value * (1 - Voucher_Discount)`), `Booking_Month` (`YYYY-MM`), and `Booking_DayOfWeek` (day name)—verify zero remaining nulls, print a cleaning summary log, and export to `data/cleaned_booking_data.csv`.

---

## 6. Business Analysis Objectives (`scripts/analysis.py`)

Implement all **10 analytical objectives** in `scripts/analysis.py` (supporting `--status` CLI filtering, defaulting to `'Attended'`), printing formatted tables and exporting `data/booking_summary_report.csv`:

1. **Executive Booking Topline KPIs:** Filter for `'Attended'` bookings and compute Total Attended Bookings, Total Slots Booked, Gross Booking Value, Total Voucher Discount, Net Booking Value, and Average Booking Value (ABV).
2. **City & Zone Revenue Leaderboard:** Aggregate attended bookings by `Center_Zone` and `Center_City` to rank hubs by Net Booking Value, Booking Count, ABV, and percentage share of total company booking revenue.
3. **Service Category & Top 5 Package Performance:** Compute Net Booking Value, Slots Booked, and Average Voucher Discount (%) by `Service_Category`, and identify the **Top 5 `Package_Code`s** by Net Booking Value.
4. **Monthly Booking Revenue & MoM Growth:** Group attended bookings by `Booking_Month` (`2025-01` to `2025-12`) to compute monthly Net Booking Value, Booking Count, and Month-over-Month (MoM) percentage growth via `.pct_change()`.
5. **Day-of-Week Slot Demand & Weekend Split:** Analyze Booking Count, Total Slots Booked, and Net Booking Value across `Booking_DayOfWeek` (Monday–Sunday) and compare Weekend vs. Weekday utilization.
6. **Membership Tier Value & Repeat Booking Rate:** Compare `Platinum`, `Gold`, `Silver`, and `Standard` tiers across Total Net Booking Value, ABV, Average Voucher Discount (%), and repeat member rate (share of non-`'WALK-IN'` members with $>1$ attended booking).
7. **Booking Status & No-Show/Cancellation Leakage Audit:** Calculate the percentage distribution of `Booking_Status` (`Attended`, `No-Show`, `Cancelled`, `Rescheduled`) overall and by `Service_Category`, quantifying Gross Booking Value lost to no-shows and cancellations.
8. **Advance Lead Time vs. Experience Rating & No-Show Rate:** Compute the Pearson correlation (`df['Lead_Time_Days'].corr(df['Experience_Rating'])`) across all bookings and summarize mean `Experience_Rating` and `No-Show` rate (%) across lead-time windows (`Same-Day (0d)`, `1–3 Days`, `4–7 Days`, `8–14 Days`).
9. **Voucher Discount Tier Elasticity:** Segment attended bookings into four voucher tiers—`0% (Full Price)`, `1%–10% (Low)`, `11%–20% (Medium)`, and `>20% (Deep)`—and compare Average Slots Booked and Average Net Booking Value per booking.
10. **Payment Mode Adoption & City Cross-Tabulation:** Calculate booking count, revenue share (%), and ABV by `Payment_Mode`, then generate a normalized `pd.crosstab()` showing payment mode share (%) across each `Center_City`.
