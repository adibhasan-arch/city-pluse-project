# city-pluse-project
# City Pulse Booking 

#Omnichannel Appointment & Studio Analytics

## Project Team
* **Adib Hasan : AU25UG-001**
* **Hemanth Singh :AU25UG-021**
* **Sanika B Raj**
* **Shahiba Arshiya Banu**
* **Kudumala Ganga Siva Kumar Reddy : AU25UG-016**

---

## 1. Project Overview
**City Pulse Booking** is an end-to-end **Pandas & NumPy** data cleaning and studio analytics pipeline built for multi-city retail and experience hubs across **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**.

The pipeline processes **1,235 raw 2025 appointment records** (`data/raw_data.csv`), resolves real-world booking anomalies (duplicate IDs, mixed date formats, walk-in member gaps, currency strings, and invalid ratings), and generates executive utilization and revenue reports via a CLI-driven analytics engine.

---

## 2. Repository Structure
```text
city-pulse-booking/
├── readme.md
├── setup.sh
├── requirement.txt
├── data/
│   ├── raw_data.csv                 # Input: Raw 2025 reservation logs
│   ├── cleaned_booking_data.csv     # Output: Standardized & imputed dataset
│   └── booking_summary_report.csv   # Output: Consolidated analytical tables
└── scripts/
    ├── clean.py                     # 10-step data hygiene & feature engineering
    └── analysis.py                  # 10-part CLI business intelligence pipeline
