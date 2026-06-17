# Power BI Dashboard: E-Commerce User Behavior Funnel Analysis

## Dashboard Overview

A 4-page interactive Power BI dashboard visualizing the complete user journey from homepage to purchase confirmation, built on MySQL-exported data.

## Pages

### Page 1: Funnel Overview
- Funnel chart: Home → Listing → Product → Payment → Confirmation
- KPI cards: Overall conversion rate (2.40%), total users (100,000), avg pages visited (4.95)
- Slicers: Channel, device, user type (new vs returning)

### Page 2: User Profile
- Age distribution histogram
- Gender ratio (Male/Female/Unknown)
- Market distribution (Market 1-4)
- Device & OS breakdown

### Page 3: Channel & Device Analysis
- Conversion rate by channel (Direct, Ads, SEO, unknown)
- Conversion rate by device (Desktop vs Mobile)
- Channel × Device cross-analysis matrix
- New user ratio by channel

### Page 4: Segmented Funnel Comparison
- Funnel by channel (side-by-side funnels)
- Funnel by device
- New vs returning user funnel comparison

## Data Connection

### Option 1: MySQL Direct (Recommended)
1. Open Power BI Desktop
2. Get Data → MySQL Database
3. Server: localhost | Database: ecommerce_analysis
4. Import table: user_behavior (or use custom SQL queries)
5. Use the SQL scripts in scripts/sql/ for reusable queries

### Option 2: CSV Import
1. Get Data → Text/CSV
2. Select data/cleaned/user_behavior_cleaned.csv
3. Load and start building visuals

## Key DAX Measures (Examples)

Use these measures to build powerful interactive visuals:

```dax
Overall Conversion Rate = 
DIVIDE(
    COUNTROWS(FILTER(user_behavior, user_behavior[is_converted] = 1)),
    COUNTROWS(user_behavior)
)

Avg Pages Visited = AVERAGE(user_behavior[total_pages_visited])

Home to Listing Drop Rate = 
1 - DIVIDE(SUM(user_behavior[listing_page]), COUNTROWS(user_behavior))

New User % = DIVIDE(
    COUNTROWS(FILTER(user_behavior, user_behavior[new_user] = 1)),
    COUNTROWS(user_behavior)
)
```

## Notes for Interviewers
- This dashboard is connected to the same data source used by the Python and MySQL scripts in this project
- The funnel visualization approach (multi-page drill-down) demonstrates understanding of both executive summary and granular analysis
- The cross-filtering between pages allows dynamic exploration by channel, device, and user segment
