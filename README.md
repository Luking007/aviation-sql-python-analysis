# US Domestic Aviation Performance Analysis — 2024
### SQL + Python Portfolio Project

**Author:** Oyewo Lukman Segun  
**Background:** B.Eng Aeronautical & Astronautical Engineering | TS Academy Data Analytics  
**Tools:** Python · SQLite · Pandas · Matplotlib  
**GitHub:** [github.com/Luking007](https://github.com/Luking007)  
**LinkedIn:** [linkedin.com/in/oyewo-lukman](https://linkedin.com/in/oyewo-lukman)

---

## Project Overview

This project analyses **81,589 US domestic flight records** across 8 airlines, 15 airports, and all 12 months of 2024. It demonstrates end-to-end data analysis skills — from database design and SQL querying to Python-based visualization and business insight generation.

The dataset is realistically structured with seasonal patterns, delay logic, revenue calculations, and aircraft performance metrics — mirroring the kind of operational data found at airlines, aviation analytics firms, and airport authorities.

---

## What This Project Demonstrates

### SQL Skills (8 Progressive Queries)
| Query | Technique | Business Question |
|-------|-----------|-------------------|
| Q1 | GROUP BY + CASE WHEN + Aggregates | Which airline has the best on-time performance? |
| Q2 | Multi-table INNER JOIN | Which routes generate the most revenue? |
| Q3 | WHERE filter + Subquery percentage | What causes the most flight delays? |
| Q4 | CTE (Common Table Expression) | How does performance change month by month? |
| Q5 | Window Functions — RANK() OVER() | How do airlines rank by revenue and punctuality? |
| Q6 | HAVING clause + Conditional Aggregation | Which routes suffer worst delays? |
| Q7 | Three-table JOIN + Multiple Aggregates | How does aircraft type affect revenue? |
| Q8 | Subquery in HAVING | Which airlines perform below fleet average? |

### Python Skills
- **Data generation** — realistic flight data with seasonal patterns and operational logic
- **Database operations** — SQLite creation, schema design, foreign key relationships
- **Data manipulation** — Pandas DataFrames, aggregation, filtering
- **Visualization** — Matplotlib multi-chart layouts, dual axes, custom colour palettes
- **Business communication** — automated insight generation from query results

---

## Database Schema

```
airlines          airports           aircraft_types
──────────────    ──────────────     ──────────────────
airline_code PK   airport_code PK    aircraft_type PK
airline_name      city               body_type
hub_city          state              capacity
                  region

flights (81,589 rows)
─────────────────────────────────────────────
flight_id PK          delay_minutes
flight_date           delay_reason
month                 cancelled
day_of_week           distance_miles
airline_code FK       aircraft_type FK
origin FK             aircraft_cap
destination FK        passengers
sched_dep_min         load_factor
sched_arr_min         revenue_usd
                      fuel_cost_usd
```

---

## Key Findings

| Metric | Finding |
|--------|---------|
| **Best OTP Airline** | Frontier Airlines (69.8%) |
| **Highest Revenue** | Southwest Airlines ($414M) |
| **Most Common Delay** | Carrier delays (28% of all delays) |
| **Worst Delay Month** | February (winter weather impact) |
| **Best OTP Month** | April (shoulder season advantage) |
| **Fleet Avg OTP** | ~69% — significant room for improvement |

---

## Visualizations

![Aviation Analytics Dashboard](Lukman_Aviation_SQL_Analysis.png)

**Chart 1 — OTP by Airline:** Colour-coded performance tiers with fleet average reference line  
**Chart 2 — Monthly Revenue vs OTP:** Dual-axis showing seasonal revenue and punctuality trends  
**Chart 3 — Delay by Cause:** Bar + line combination showing frequency and severity by cause  
**Chart 4 — Revenue & Profit Margin:** Horizontal ranking with profit margin overlay

---

## Files in This Repository

```
aviation-sql-analysis/
│
├── aviation_analysis.py              ← Main Python script (run this)
├── README.md                         ← This file
│
├── Lukman_Aviation_Analytics.db      ← Generated SQLite database
├── Lukman_Aviation_SQL_Results.xlsx  ← All 8 query results in Excel
└── Lukman_Aviation_SQL_Analysis.png  ← 4-chart visualization
```

---

## How To Run

### Requirements
- Python 3.8 or higher
- pip (Python package manager)

### Step 1 — Install dependencies
```bash
pip install pandas numpy matplotlib openpyxl
```

### Step 2 — Run the script
```bash
python aviation_analysis.py
```

### Step 3 — View outputs
Three files will be created in the same folder:
- `Lukman_Aviation_Analytics.db` — open with DB Browser for SQLite
- `Lukman_Aviation_SQL_Results.xlsx` — open with Excel or Google Sheets
- `Lukman_Aviation_SQL_Analysis.png` — open with any image viewer

**Total runtime:** approximately 30–60 seconds depending on your machine.

---

## Sample SQL Queries

### Airline OTP with CASE WHEN
```sql
SELECT
    a.airline_name,
    COUNT(*) AS total_flights,
    SUM(CASE WHEN f.delay_minutes = 0 THEN 1 ELSE 0 END) AS on_time_flights,
    ROUND(100.0 * SUM(CASE WHEN f.delay_minutes = 0 THEN 1 ELSE 0 END)
          / COUNT(*), 2) AS otp_pct
FROM flights f
JOIN airlines a ON f.airline_code = a.airline_code
GROUP BY a.airline_name
ORDER BY otp_pct DESC;
```

### Monthly Trend using CTE
```sql
WITH monthly_stats AS (
    SELECT month, COUNT(*) AS total_flights,
           ROUND(SUM(revenue_usd)/1000000.0, 2) AS revenue_m
    FROM flights GROUP BY month
)
SELECT month, total_flights, revenue_m
FROM monthly_stats ORDER BY month;
```

### Revenue Ranking with Window Functions
```sql
SELECT
    a.airline_name,
    ROUND(SUM(f.revenue_usd)/1000000.0, 2) AS revenue_m,
    RANK() OVER (ORDER BY SUM(f.revenue_usd) DESC) AS revenue_rank
FROM flights f
JOIN airlines a ON f.airline_code = a.airline_code
GROUP BY a.airline_name;
```

---

## About The Author

Aviation Data Analyst combining a B.Eng in Aeronautical & Astronautical Engineering with data analytics skills across Power BI, Excel, SQL, and Python.

**Portfolio projects include:**
- Logistics Operations Dashboard — $299M revenue, 125 drivers, 120 trucks (Power BI)
- Nigerian Aviation Operations Dashboard — ₦125.5B revenue, 5 airlines (Power BI)
- Retail Customer Analytics — 264,834 transactions, t-test significance testing (Quantium/Forage)
- E-commerce GA4 Dashboard — 437K sessions, $1.25M revenue (Power BI)
- US Aviation Performance Analysis — 81,589 flights, 8 SQL queries (this project)

**Certifications:** TS Academy Data Analytics · Quantium Forage · PwC Forage · Tata iQ Forage · GE Aerospace Forage · British Airways Forage

**Open to:** Remote data analyst roles globally | Upwork freelance contracts

---

*Data in this project is synthetically generated for portfolio purposes using realistic aviation operational parameters.*
