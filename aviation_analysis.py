"""
============================================================
US DOMESTIC AVIATION PERFORMANCE ANALYSIS — 2024
SQL + Python Portfolio Project

Author:  Oyewo Lukman Segun
Role:    Data Analyst | B.Eng Aeronautical Engineering
Tools:   Python, SQLite, Pandas, Matplotlib, Seaborn
GitHub:  github.com/Luking007
============================================================

HOW TO RUN:
1. Open terminal / command prompt
2. Navigate to the folder where this file is saved
3. Run: python aviation_analysis.py
4. Three output files will be created in the same folder:
   - Lukman_Aviation_Analytics.db      (SQLite database)
   - Lukman_Aviation_SQL_Results.xlsx  (Query results)
   - Lukman_Aviation_SQL_Analysis.png  (4-chart visualization)
============================================================
"""

# ── STEP 1: IMPORT LIBRARIES ──────────────────────────────────────────────────
# These are the tools we use throughout the project
import sqlite3          # built into Python — no install needed
import pandas as pd     # data manipulation
import numpy as np      # numbers and random data generation
import matplotlib.pyplot as plt        # charts
import matplotlib.patches as mpatches  # chart legend patches
from datetime import datetime, timedelta
import random
import os

print("=" * 60)
print("US DOMESTIC AVIATION PERFORMANCE ANALYSIS — 2024")
print("Author: Oyewo Lukman Segun")
print("=" * 60)
print()

# Set random seeds so results are reproducible every time you run
np.random.seed(42)
random.seed(42)

# ── STEP 2: DEFINE REFERENCE DATA ────────────────────────────────────────────
# These are the master lists for our database tables

airlines_data = [
    # (code, full name, hub city)
    ('AA', 'American Airlines',  'Dallas'),
    ('DL', 'Delta Air Lines',    'Atlanta'),
    ('UA', 'United Airlines',    'Chicago'),
    ('SW', 'Southwest Airlines', 'Dallas'),
    ('B6', 'JetBlue Airways',    'New York'),
    ('AS', 'Alaska Airlines',    'Seattle'),
    ('NK', 'Spirit Airlines',    'Miramar'),
    ('F9', 'Frontier Airlines',  'Denver'),
]

airports_data = [
    # (code, city, state, region)
    ('ATL', 'Atlanta',       'GA', 'South'),
    ('LAX', 'Los Angeles',   'CA', 'West'),
    ('ORD', 'Chicago',       'IL', 'Midwest'),
    ('DFW', 'Dallas',        'TX', 'South'),
    ('DEN', 'Denver',        'CO', 'West'),
    ('JFK', 'New York',      'NY', 'Northeast'),
    ('SFO', 'San Francisco', 'CA', 'West'),
    ('SEA', 'Seattle',       'WA', 'West'),
    ('MIA', 'Miami',         'FL', 'South'),
    ('BOS', 'Boston',        'MA', 'Northeast'),
    ('LAS', 'Las Vegas',     'NV', 'West'),
    ('PHX', 'Phoenix',       'AZ', 'West'),
    ('IAH', 'Houston',       'TX', 'South'),
    ('MSP', 'Minneapolis',   'MN', 'Midwest'),
    ('DTW', 'Detroit',       'MI', 'Midwest'),
]

aircraft_types = [
    # (type name, body type, passenger capacity)
    ('Boeing 737',    'Narrow',   160),
    ('Boeing 757',    'Narrow',   195),
    ('Boeing 767',    'Wide',     218),
    ('Airbus A320',   'Narrow',   150),
    ('Airbus A321',   'Narrow',   180),
    ('Boeing 787',    'Wide',     242),
    ('Embraer 175',   'Regional',  76),
    ('Boeing 777',    'Wide',     314),
]

delay_reasons  = ['Weather', 'Carrier', 'NAS', 'Security', 'Late Aircraft', 'None']
delay_weights  = [0.20, 0.28, 0.18, 0.02, 0.17, 0.15]

# ── STEP 3: GENERATE REALISTIC FLIGHT DATA ───────────────────────────────────
print("STEP 1: Generating 365 days of flight data...")
print("  (This may take 20-40 seconds — building 80,000+ records)")
print()

flights = []
flight_id  = 1
start_date = datetime(2024, 1, 1)

# Loop through every day of 2024
for day_offset in range(365):
    date  = start_date + timedelta(days=day_offset)
    month = date.month
    dow   = date.weekday()  # 0=Monday, 6=Sunday

    # Seasonal traffic patterns — summer and holiday peaks
    season_multiplier = {
        1:0.88, 2:0.80, 3:0.90, 4:0.95,
        5:1.00, 6:1.10, 7:1.15, 8:1.12,
        9:0.95, 10:0.98, 11:1.05, 12:1.08
    }[month]

    # Weekends (Fri/Sat/Sun) have more leisure travel
    weekend_mod = 1.12 if dow >= 4 else 0.95

    # How many flights depart today
    n_flights = int(np.random.normal(220, 18) * season_multiplier * weekend_mod)
    n_flights = max(150, n_flights)

    for _ in range(n_flights):
        # Pick airline weighted by market share
        airline = random.choices(
            [a[0] for a in airlines_data],
            weights=[18, 20, 17, 22, 8, 7, 5, 3]
        )[0]

        # Pick origin airport randomly
        origin = random.choice(airports_data)[0]

        # Pick destination — must be different from origin
        dest_pool = [a[0] for a in airports_data if a[0] != origin]
        destination = random.choice(dest_pool)

        # Estimate distance based on airport positions in our list
        o_idx    = [a[0] for a in airports_data].index(origin)
        d_idx    = [a[0] for a in airports_data].index(destination)
        distance = int(abs(o_idx - d_idx) * 180 + np.random.normal(400, 120))
        distance = max(200, min(2800, distance))  # clamp to realistic range

        # Scheduled departure time (minutes from midnight, 5am to 10pm)
        sched_dep = random.randint(300, 1320)
        flight_dur = int(distance / 7.5 + np.random.normal(10, 8))
        sched_arr  = sched_dep + flight_dur

        # Delay probability — higher in winter and summer storm season
        delay_prob = 0.28
        if month in [1, 2, 12]: delay_prob += 0.08  # winter weather
        if month in [6, 7, 8]:  delay_prob += 0.05  # summer storms
        if dow == 0:             delay_prob += 0.03  # Monday congestion

        delayed = random.random() < delay_prob
        if delayed:
            delay_min = int(np.random.exponential(35))
            delay_min = max(1, min(360, delay_min))
            reason    = random.choices(
                delay_reasons[:-1], weights=delay_weights[:-1]
            )[0]
        else:
            delay_min = 0
            reason    = 'None'

        # Flights delayed >4 hours have 15% chance of cancellation
        cancelled = int(delay_min > 240 and random.random() < 0.15)

        # Revenue and cost calculations
        seat_rev    = round(0.08 * distance + np.random.normal(45, 20), 2)
        seat_rev    = max(49, min(650, seat_rev))
        aircraft    = random.choice(aircraft_types)
        load_factor = round(np.random.uniform(0.62, 0.94), 3)
        passengers  = int(aircraft[2] * load_factor)
        revenue     = round(passengers * seat_rev, 2)
        fuel_cost   = round(distance * 0.045 * np.random.uniform(0.9, 1.1), 2)

        flights.append((
            flight_id, date.strftime('%Y-%m-%d'), date.month,
            date.strftime('%A'), airline, origin, destination,
            sched_dep, sched_arr, delay_min, reason, cancelled,
            distance, aircraft[0], aircraft[2], passengers,
            load_factor, revenue, fuel_cost,
        ))
        flight_id += 1

print(f"  ✓ Generated {len(flights):,} flight records across 365 days")
print()

# ── STEP 4: BUILD THE SQLITE DATABASE ────────────────────────────────────────
print("STEP 2: Building SQLite database with 4 related tables...")

db_path = 'Lukman_Aviation_Analytics.db'
if os.path.exists(db_path):
    os.remove(db_path)

conn = sqlite3.connect(db_path)
cur  = conn.cursor()

# Create all 4 tables with proper foreign key relationships
cur.executescript("""
-- TABLE 1: Airlines master data
CREATE TABLE airlines (
    airline_code TEXT PRIMARY KEY,
    airline_name TEXT NOT NULL,
    hub_city     TEXT
);

-- TABLE 2: Airports master data
CREATE TABLE airports (
    airport_code TEXT PRIMARY KEY,
    city         TEXT NOT NULL,
    state        TEXT,
    region       TEXT
);

-- TABLE 3: Aircraft types reference
CREATE TABLE aircraft_types (
    aircraft_type TEXT PRIMARY KEY,
    body_type     TEXT,
    capacity      INTEGER
);

-- TABLE 4: Main flights fact table (references all 3 above)
CREATE TABLE flights (
    flight_id       INTEGER PRIMARY KEY,
    flight_date     TEXT NOT NULL,
    month           INTEGER,
    day_of_week     TEXT,
    airline_code    TEXT,
    origin          TEXT,
    destination     TEXT,
    sched_dep_min   INTEGER,
    sched_arr_min   INTEGER,
    delay_minutes   INTEGER DEFAULT 0,
    delay_reason    TEXT,
    cancelled       INTEGER DEFAULT 0,
    distance_miles  INTEGER,
    aircraft_type   TEXT,
    aircraft_cap    INTEGER,
    passengers      INTEGER,
    load_factor     REAL,
    revenue_usd     REAL,
    fuel_cost_usd   REAL,
    FOREIGN KEY (airline_code)  REFERENCES airlines(airline_code),
    FOREIGN KEY (origin)        REFERENCES airports(airport_code),
    FOREIGN KEY (destination)   REFERENCES airports(airport_code),
    FOREIGN KEY (aircraft_type) REFERENCES aircraft_types(aircraft_type)
);
""")

# Insert reference data into master tables
cur.executemany("INSERT INTO airlines VALUES (?,?,?)", airlines_data)
cur.executemany("INSERT INTO airports VALUES (?,?,?,?)", airports_data)
cur.executemany("INSERT INTO aircraft_types VALUES (?,?,?)", aircraft_types)

# Insert all flight records (in batches for speed)
cur.executemany("""
    INSERT INTO flights VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
""", flights)

conn.commit()
print(f"  ✓ Database created: {db_path}")
print(f"  ✓ Tables: airlines ({len(airlines_data)} rows), "
      f"airports ({len(airports_data)} rows), "
      f"aircraft_types ({len(aircraft_types)} rows), "
      f"flights ({len(flights):,} rows)")
print()

# ── STEP 5: SQL QUERIES ───────────────────────────────────────────────────────
print("STEP 3: Running 8 SQL analytical queries...")
print()

queries = {}

# ── Q1: Basic GROUP BY + Aggregates ──────────────────────────────────────────
queries['OTP_by_Airline'] = """
-- Q1: On-Time Performance Rate by Airline
-- Skills demonstrated: GROUP BY, CASE WHEN, COUNT, AVG, ORDER BY
SELECT
    a.airline_name,
    COUNT(*)                                              AS total_flights,
    SUM(CASE WHEN f.delay_minutes = 0 THEN 1 ELSE 0 END) AS on_time_flights,
    ROUND(
        100.0 * SUM(CASE WHEN f.delay_minutes = 0 THEN 1 ELSE 0 END)
        / COUNT(*), 2
    )                                                     AS otp_pct,
    ROUND(AVG(f.delay_minutes), 1)                        AS avg_delay_min,
    SUM(f.cancelled)                                      AS cancellations
FROM flights f
JOIN airlines a ON f.airline_code = a.airline_code
GROUP BY a.airline_name
ORDER BY otp_pct DESC;
"""

# ── Q2: Multi-table JOIN ──────────────────────────────────────────────────────
queries['Revenue_by_Route'] = """
-- Q2: Top 15 Routes by Total Revenue
-- Skills demonstrated: Multi-table JOIN, string concatenation, GROUP BY
SELECT
    o.city || ' (' || f.origin || ')'      AS origin_city,
    d.city || ' (' || f.destination || ')' AS dest_city,
    COUNT(*)                               AS total_flights,
    ROUND(SUM(f.revenue_usd)/1000000.0, 2) AS revenue_millions,
    ROUND(AVG(f.load_factor)*100, 1)       AS avg_load_factor_pct,
    ROUND(AVG(f.delay_minutes), 1)         AS avg_delay_min
FROM flights f
JOIN airports o ON f.origin      = o.airport_code
JOIN airports d ON f.destination = d.airport_code
GROUP BY f.origin, f.destination
ORDER BY revenue_millions DESC
LIMIT 15;
"""

# ── Q3: Filtered GROUP BY ─────────────────────────────────────────────────────
queries['Delay_by_Reason'] = """
-- Q3: Delay Analysis by Cause (on-time flights excluded)
-- Skills demonstrated: WHERE filter, percentage calculation using subquery
SELECT
    delay_reason,
    COUNT(*)                   AS occurrences,
    ROUND(AVG(delay_minutes), 1) AS avg_delay_min,
    MAX(delay_minutes)           AS max_delay_min,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM flights WHERE delay_minutes > 0),
        2
    )                            AS pct_of_all_delays
FROM flights
WHERE delay_minutes > 0
GROUP BY delay_reason
ORDER BY occurrences DESC;
"""

# ── Q4: CTE (Common Table Expression) ────────────────────────────────────────
queries['Monthly_Trend_CTE'] = """
-- Q4: Monthly Performance Trend using CTE
-- Skills demonstrated: WITH clause (CTE), CASE WHEN for month names
WITH monthly_stats AS (
    SELECT
        month,
        COUNT(*)                                              AS total_flights,
        SUM(CASE WHEN delay_minutes = 0 THEN 1 ELSE 0 END)   AS on_time,
        ROUND(AVG(delay_minutes), 1)                          AS avg_delay,
        ROUND(SUM(revenue_usd)/1000000.0, 2)                  AS revenue_m,
        SUM(cancelled)                                        AS cancellations
    FROM flights
    GROUP BY month
)
SELECT
    CASE month
        WHEN 1 THEN 'January'   WHEN 2  THEN 'February'
        WHEN 3 THEN 'March'     WHEN 4  THEN 'April'
        WHEN 5 THEN 'May'       WHEN 6  THEN 'June'
        WHEN 7 THEN 'July'      WHEN 8  THEN 'August'
        WHEN 9 THEN 'September' WHEN 10 THEN 'October'
        WHEN 11 THEN 'November' WHEN 12 THEN 'December'
    END                                          AS month_name,
    total_flights,
    ROUND(100.0 * on_time / total_flights, 1)    AS otp_pct,
    avg_delay,
    revenue_m,
    cancellations
FROM monthly_stats
ORDER BY month;
"""

# ── Q5: Window Functions ──────────────────────────────────────────────────────
queries['Airline_Ranking_Windows'] = """
-- Q5: Airline Revenue & Punctuality Ranking using Window Functions
-- Skills demonstrated: RANK() OVER(), multiple window partitions
SELECT
    a.airline_name,
    ROUND(SUM(f.revenue_usd)/1000000.0, 2)               AS revenue_m,
    ROUND(AVG(f.load_factor)*100, 1)                      AS avg_load_pct,
    ROUND(AVG(f.delay_minutes), 1)                        AS avg_delay_min,
    RANK() OVER (ORDER BY SUM(f.revenue_usd) DESC)        AS revenue_rank,
    RANK() OVER (ORDER BY AVG(f.delay_minutes) ASC)       AS punctuality_rank,
    ROUND(
        100.0 * SUM(f.revenue_usd - f.fuel_cost_usd)
        / SUM(f.revenue_usd), 1
    )                                                     AS profit_margin_pct
FROM flights f
JOIN airlines a ON f.airline_code = a.airline_code
GROUP BY a.airline_name
ORDER BY revenue_rank;
"""

# ── Q6: HAVING clause ────────────────────────────────────────────────────────
queries['Worst_Delay_Routes'] = """
-- Q6: Routes with Worst Average Delay (minimum 100 flights threshold)
-- Skills demonstrated: HAVING clause, multi-table JOIN, conditional aggregation
SELECT
    o.city                                                AS origin_city,
    d.city                                                AS dest_city,
    f.origin || '-' || f.destination                      AS route_code,
    COUNT(*)                                              AS total_flights,
    ROUND(AVG(f.delay_minutes), 1)                        AS avg_delay_min,
    ROUND(
        100.0 * SUM(CASE WHEN f.delay_minutes > 0 THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                     AS delay_rate_pct,
    SUM(f.cancelled)                                      AS cancellations
FROM flights f
JOIN airports o ON f.origin      = o.airport_code
JOIN airports d ON f.destination = d.airport_code
GROUP BY f.origin, f.destination
HAVING total_flights >= 100
ORDER BY avg_delay_min DESC
LIMIT 10;
"""

# ── Q7: Three-table JOIN ──────────────────────────────────────────────────────
queries['Aircraft_Performance'] = """
-- Q7: Revenue and Efficiency by Aircraft Type (3-table join)
-- Skills demonstrated: JOIN across 3 tables, multiple aggregates
SELECT
    f.aircraft_type,
    at.body_type,
    at.capacity                                           AS max_capacity,
    COUNT(*)                                              AS total_flights,
    ROUND(AVG(f.load_factor)*100, 1)                      AS avg_load_pct,
    ROUND(AVG(f.revenue_usd), 0)                          AS avg_revenue_per_flight,
    ROUND(SUM(f.revenue_usd)/1000000.0, 2)                AS total_revenue_m,
    ROUND(AVG(f.delay_minutes), 1)                        AS avg_delay_min
FROM flights f
JOIN aircraft_types at ON f.aircraft_type = at.aircraft_type
GROUP BY f.aircraft_type
ORDER BY total_revenue_m DESC;
"""

# ── Q8: Subquery ─────────────────────────────────────────────────────────────
queries['Below_Average_OTP'] = """
-- Q8: Airlines Performing Below Fleet Average OTP (using subquery)
-- Skills demonstrated: Subquery in HAVING clause, benchmark comparison
SELECT
    a.airline_name,
    ROUND(
        100.0 * SUM(CASE WHEN f.delay_minutes = 0 THEN 1 ELSE 0 END)
        / COUNT(*), 2
    )                  AS airline_otp_pct,
    ROUND(AVG(f.delay_minutes), 1) AS avg_delay_min,
    (
        SELECT ROUND(
            100.0 * SUM(CASE WHEN delay_minutes = 0 THEN 1 ELSE 0 END)
            / COUNT(*), 2
        )
        FROM flights
    )                  AS fleet_avg_otp_pct
FROM flights f
JOIN airlines a ON f.airline_code = a.airline_code
GROUP BY a.airline_name
HAVING airline_otp_pct < (
    SELECT 100.0 * SUM(CASE WHEN delay_minutes = 0 THEN 1 ELSE 0 END)
           / COUNT(*)
    FROM flights
)
ORDER BY airline_otp_pct ASC;
"""

# Run all queries and store results as DataFrames
results = {}
for q_name, sql in queries.items():
    df = pd.read_sql_query(sql, conn)
    results[q_name] = df
    print(f"  ✓ {q_name}: {len(df)} rows returned")

conn.close()
print()

# ── STEP 6: EXPORT SQL RESULTS TO EXCEL ──────────────────────────────────────
print("STEP 4: Exporting query results to Excel...")

xl_path = 'Lukman_Aviation_SQL_Results.xlsx'
with pd.ExcelWriter(xl_path, engine='openpyxl') as writer:
    for q_name, df in results.items():
        # Sheet name max 31 chars
        sheet_name = q_name[:31]
        df.to_excel(writer, sheet_name=sheet_name, index=False)

print(f"  ✓ Saved: {xl_path}")
print(f"  ✓ Sheets: {len(results)} query results")
print()

# ── STEP 7: CREATE PYTHON VISUALIZATIONS ─────────────────────────────────────
print("STEP 5: Creating 4-chart visualization...")

# Design colours — matching your Power BI dashboard palette
NAVY  = '#1E2A4A'
TEAL  = '#00C4A7'
BLUE  = '#4F6BED'
GREEN = '#10B981'
RED   = '#EF4444'
AMBER = '#F59E0B'
GREY  = '#6B7280'
LIGHT = '#F4F6FB'

# Global chart style settings
plt.rcParams.update({
    'font.family':        'DejaVu Sans',
    'axes.facecolor':     'white',
    'figure.facecolor':   LIGHT,
    'axes.spines.top':    False,
    'axes.spines.right':  False,
    'axes.grid':          True,
    'grid.alpha':         0.3,
    'grid.color':         '#E5E7EB',
    'axes.labelcolor':    GREY,
    'xtick.color':        GREY,
    'ytick.color':        GREY,
})

# Create 2x2 figure layout
fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.patch.set_facecolor(LIGHT)
fig.suptitle(
    'US Domestic Aviation Performance Analysis — 2024\n'
    'Prepared by: Oyewo Lukman Segun  |  B.Eng Aeronautical Engineering  |  '
    'TS Academy Data Analytics  |  github.com/Luking007',
    fontsize=12, fontweight='bold', color=NAVY, y=0.99
)

# ─── CHART 1: OTP by Airline (top-left) ──────────────────────────────────────
ax1 = axes[0, 0]
df_otp = results['OTP_by_Airline'].sort_values('otp_pct')

# Colour bars by performance tier
bar_colours = []
for val in df_otp['otp_pct']:
    if val >= 72:   bar_colours.append(GREEN)
    elif val >= 68: bar_colours.append(AMBER)
    else:           bar_colours.append(RED)

bars1 = ax1.barh(df_otp['airline_name'], df_otp['otp_pct'],
                 color=bar_colours, height=0.55, edgecolor='white', linewidth=0.5)

# Fleet average reference line
fleet_avg = df_otp['otp_pct'].mean()
ax1.axvline(x=fleet_avg, color=NAVY, linestyle='--', linewidth=1.8,
            label=f'Fleet avg: {fleet_avg:.1f}%')

# Data labels on bars
for bar, val in zip(bars1, df_otp['otp_pct']):
    ax1.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height()/2,
             f'{val:.1f}%', va='center', fontsize=9,
             color=NAVY, fontweight='bold')

ax1.set_title('On-Time Performance Rate by Airline',
              fontweight='bold', color=NAVY, fontsize=11, pad=10)
ax1.set_xlabel('OTP % (flights with zero delay)')
ax1.set_xlim(0, 100)

# Custom legend
patches = [
    mpatches.Patch(color=GREEN, label='≥72%  Good'),
    mpatches.Patch(color=AMBER, label='68-72%  Average'),
    mpatches.Patch(color=RED,   label='<68%  Poor'),
]
ax1.legend(handles=patches, fontsize=8, loc='lower right')

# ─── CHART 2: Monthly Revenue vs OTP (top-right) ─────────────────────────────
ax2 = axes[0, 1]
df_mo = results['Monthly_Trend_CTE']

# Use short month names for x-axis
month_short = [m[:3] for m in df_mo['month_name']]

# Revenue as bars (primary y-axis)
bars2 = ax2.bar(month_short, df_mo['revenue_m'],
                color=TEAL, alpha=0.65, label='Revenue ($M)', width=0.6,
                edgecolor='white')

# OTP as line (secondary y-axis)
ax2b = ax2.twinx()
ax2b.plot(month_short, df_mo['otp_pct'],
          color=NAVY, linewidth=2.5, marker='o', markersize=6,
          label='OTP %', zorder=5)
ax2b.axhline(y=df_mo['otp_pct'].mean(), color=RED,
             linestyle='--', linewidth=1.2, alpha=0.8, label='Avg OTP')

ax2.set_title('Monthly Revenue vs On-Time Performance',
              fontweight='bold', color=NAVY, fontsize=11, pad=10)
ax2.set_xlabel('Month 2024')
ax2.set_ylabel('Revenue ($M)', color=TEAL)
ax2b.set_ylabel('OTP %', color=NAVY)
ax2.tick_params(axis='y', colors=TEAL)
ax2b.tick_params(axis='y', colors=NAVY)
ax2.tick_params(axis='x', rotation=45)

# Combined legend
h1, l1 = ax2.get_legend_handles_labels()
h2, l2 = ax2b.get_legend_handles_labels()
ax2b.legend(h1+h2, l1+l2, fontsize=8, loc='lower left')

# ─── CHART 3: Delay by Cause (bottom-left) ───────────────────────────────────
ax3 = axes[1, 0]
df_del = results['Delay_by_Reason']

reason_colour_map = {
    'Carrier':       RED,
    'Weather':       BLUE,
    'NAS':           AMBER,
    'Late Aircraft': NAVY,
    'Security':      GREEN,
}
bar_col3 = [reason_colour_map.get(r, GREY) for r in df_del['delay_reason']]

bars3 = ax3.bar(df_del['delay_reason'], df_del['occurrences'],
                color=bar_col3, width=0.6, edgecolor='white')

# Avg delay duration as line on secondary axis
ax3b = ax3.twinx()
ax3b.plot(df_del['delay_reason'], df_del['avg_delay_min'],
          'D--', color=TEAL, linewidth=2, markersize=8, label='Avg Delay (min)')

# Percentage labels above bars
for bar, pct in zip(bars3, df_del['pct_of_all_delays']):
    ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 60,
             f'{pct:.1f}%', ha='center', fontsize=9,
             color=NAVY, fontweight='bold')

ax3.set_title('Flight Delays by Cause — Count & Severity',
              fontweight='bold', color=NAVY, fontsize=11, pad=10)
ax3.set_xlabel('Delay Reason')
ax3.set_ylabel('Number of Delayed Flights')
ax3b.set_ylabel('Avg Delay Duration (minutes)', color=TEAL)
ax3b.tick_params(colors=TEAL)
ax3b.legend(fontsize=9, loc='upper right')

# ─── CHART 4: Airline Revenue & Profit Margin (bottom-right) ─────────────────
ax4 = axes[1, 1]
df_rank = results['Airline_Ranking_Windows'].sort_values('revenue_m', ascending=True)

# Colour top 3 earners differently
bar_col4 = []
for i in range(len(df_rank)):
    if i == len(df_rank) - 1:    bar_col4.append(TEAL)   # #1 = teal
    elif i >= len(df_rank) - 3:  bar_col4.append(NAVY)   # #2-3 = navy
    else:                        bar_col4.append(BLUE)   # rest = blue

bars4 = ax4.barh(df_rank['airline_name'], df_rank['revenue_m'],
                 color=bar_col4, height=0.55, edgecolor='white')

# Profit margin as line on secondary x-axis
ax4b = ax4.twiny()
ax4b.plot(df_rank['profit_margin_pct'], df_rank['airline_name'],
          'D--', color=AMBER, linewidth=1.8, markersize=7,
          label='Profit Margin %')

# Revenue labels on bars
for bar, val in zip(bars4, df_rank['revenue_m']):
    ax4.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
             f'${val:.0f}M', va='center', fontsize=9,
             color=NAVY, fontweight='bold')

ax4.set_title('Airline Revenue & Profit Margin Ranking',
              fontweight='bold', color=NAVY, fontsize=11, pad=10)
ax4.set_xlabel('Total Revenue ($M)')
ax4b.set_xlabel('Profit Margin %', color=AMBER)
ax4b.tick_params(colors=AMBER)
ax4b.legend(fontsize=9, loc='lower right')

plt.tight_layout(rect=[0, 0, 1, 0.96])

png_path = 'Lukman_Aviation_SQL_Analysis.png'
plt.savefig(png_path, dpi=150, bbox_inches='tight', facecolor=LIGHT)
plt.close()
print(f"  ✓ Saved: {png_path}")
print()

# ── STEP 8: PRINT KEY INSIGHTS ────────────────────────────────────────────────
print("=" * 60)
print("KEY BUSINESS INSIGHTS")
print("=" * 60)

df_o = results['OTP_by_Airline']
df_r = results['Airline_Ranking_Windows']
df_m = results['Monthly_Trend_CTE']
df_d = results['Delay_by_Reason']

total_revenue = df_m['revenue_m'].sum()
total_cancel  = df_m['cancellations'].sum()

print(f"\nDATASET SUMMARY")
print(f"  Total flights analysed : {len(flights):,}")
print(f"  Date range             : January 2024 — December 2024")
print(f"  Airlines               : {len(airlines_data)}")
print(f"  Airports               : {len(airports_data)}")
print(f"  Total revenue          : ${total_revenue:.1f}M")
print(f"  Total cancellations    : {total_cancel:,}")

print(f"\nON-TIME PERFORMANCE")
print(f"  Best OTP airline  : {df_o.iloc[0]['airline_name']} ({df_o.iloc[0]['otp_pct']}%)")
print(f"  Worst OTP airline : {df_o.iloc[-1]['airline_name']} ({df_o.iloc[-1]['otp_pct']}%)")
print(f"  Fleet average OTP : {df_o['otp_pct'].mean():.1f}%")
print(f"  Best OTP month    : {df_m.loc[df_m['otp_pct'].idxmax(), 'month_name']} ({df_m['otp_pct'].max():.1f}%)")
print(f"  Worst OTP month   : {df_m.loc[df_m['otp_pct'].idxmin(), 'month_name']} ({df_m['otp_pct'].min():.1f}%)")

print(f"\nREVENUE PERFORMANCE")
print(f"  Highest revenue airline : {df_r.iloc[0]['airline_name']} (${df_r.iloc[0]['revenue_m']}M)")
print(f"  Best profit margin      : {df_r.loc[df_r['profit_margin_pct'].idxmax(), 'airline_name']} ({df_r['profit_margin_pct'].max():.1f}%)")
print(f"  Worst delay month       : {df_m.loc[df_m['avg_delay'].idxmax(), 'month_name']} ({df_m['avg_delay'].max():.1f} min avg)")

print(f"\nDELAY ANALYSIS")
top_delay = df_d.iloc[0]
print(f"  Most common delay cause : {top_delay['delay_reason']} ({top_delay['pct_of_all_delays']}% of delays)")
print(f"  Highest avg duration    : {df_d.loc[df_d['avg_delay_min'].idxmax(), 'delay_reason']} ({df_d['avg_delay_min'].max()} min)")

print()
print("=" * 60)
print("OUTPUT FILES CREATED:")
print(f"  1. {db_path}")
print(f"     → SQLite database with 4 tables and {len(flights):,} flight records")
print(f"  2. {xl_path}")
print(f"     → Excel workbook with {len(results)} query result sheets")
print(f"  3. {png_path}")
print(f"     → 4-chart visualization saved at 150 DPI")
print("=" * 60)
print()
print("PROJECT COMPLETE. Ready for GitHub upload and portfolio use.")
print()
print("SQL SKILLS DEMONSTRATED:")
skills = [
    "Q1: GROUP BY + CASE WHEN + COUNT + AVG",
    "Q2: Multi-table INNER JOIN (3 tables)",
    "Q3: WHERE filter + percentage subquery",
    "Q4: CTE (Common Table Expression) + CASE WHEN",
    "Q5: Window Functions — RANK() OVER()",
    "Q6: HAVING clause + conditional aggregation",
    "Q7: Three-table JOIN + multiple aggregates",
    "Q8: Subquery in HAVING for benchmark comparison",
]
for s in skills:
    print(f"  ✓ {s}")
print()
