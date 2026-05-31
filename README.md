# 🏘️ The Forsyth Boom: A Small Business & Growth Analysis
### Project 5 of 5 | Tools: Python · SQLite · Tableau

A data analysis project tracking the explosive growth of Forsyth County, Georgia from 2000–2023 — one of the fastest-growing counties in the United States. Built with Python, SQLite, and Tableau to examine population, household income, home values, and small business formation across zip codes and neighboring counties, revealing how a rural exurb transformed into one of metro Atlanta's wealthiest and most dynamic economic zones.

---

## Tools Used
| Tool | Purpose |
|---|---|
| Python | Data collection and cleaning |
| SQLite | Database storage and querying |
| DB Browser for SQLite | SQL query interface |
| Tableau Public | Interactive dashboards and visualizations |

---

## The Story

### Dashboard 1 — The Forsyth Boom: Growth Story (2010–2023)
Forsyth County started the decade at 175,000 residents and finished at 275,000 — a 57% increase in 13 years. Benchmarked against three neighboring counties (Cherokee, Hall, and Gwinnett), the growth charts tell an unambiguous story: Forsyth outpaced every peer on population, income, and home value. The median household income chart is the most striking — Forsyth's red line pulls away from the pack starting around 2014 and never looks back, reaching $107,800 by 2023. The home value chart shows an even steeper divergence post-2019, with Forsyth jumping from $332K to $428K in just four years while neighbors grew at half the pace.

![Growth Story Dashboard](images/Dashboard1_Growth.png)

---

### Dashboard 2 — The Business Story (2000–2021)
Behind the population numbers is a business formation story. Forsyth County went from roughly 2,800 total business establishments in 2000 to over 8,000 by 2021 — nearly tripling in two decades. The small vs. large business breakdown is the key insight: small businesses (under 50 employees) consistently represent over 80% of all establishments every single year. This county was not built by corporate relocations — it was built by entrepreneurs, contractors, and small operators following the rooftops north. The industry breakdown reveals that Retail Trade, Health Care, and Professional Services are the three dominant employment sectors, together accounting for the majority of the county's workforce.

![Business Story Dashboard](images/Dashboard2_Business.png)

---

### Dashboard 3 — Where the Growth Happened
The map is the showstopper. Forsyth County's six zip codes are filled and shaded by population density, with the darkest zones concentrated in central and east Forsyth (30041 at 57,800 and 30040 at 51,800) and the lightest in the north (30506 at 27,000). The income bar chart beside it tells the complementary story: the southern zip codes bordering Alpharetta and Suwanee (30004 at $144,200 and 30024 at $132,800) are the wealthiest, while the northern zip codes are still catching up. Growth arrived from the south and is moving north.

![Map Dashboard](images/Dashboard3_Map.png)

---

## 📊 Live Dashboard
**[View on Tableau Public](https://public.tableau.com/app/profile/bryce.gardner/viz/ForsythBoom/TheBusinessStory)**

---

## Project Structure
```
Forsyth Boom/
├── data/
│   ├── raw/                        
│   │   ├── acs_county_population.csv
│   │   ├── acs_zip_population.csv
│   │   ├── cbp_forsyth_total.csv
│   │   └── cbp_forsyth_by_size.csv
│   └── cleaned/                    
│       ├── county_population_clean.csv
│       ├── zip_population_clean.csv
│       ├── cbp_totals_clean.csv
│       └── cbp_by_size_clean.csv
├── scripts/
│   ├── 01_download_cbp.py          # Census County Business Patterns download
│   ├── 02_download_acs.py          # ACS population & income download
│   ├── 03_clean_data.py            # Data cleaning & standardization
│   └── 04_build_database.py        # SQLite database builder
├── sql/
│   └── forsyth_analysis.sql        # All analysis queries (Dashboards 1–3)
├── images/
│   ├── Dashboard1_Growth.png
│   ├── Dashboard2_Business.png
│   └── Dashboard3_Map.png
└── forsyth_boom.db                 # SQLite database — open in DB Browser
```

---

## Counties & Zip Codes Analyzed
| Geography | Type |
|---|---|
| Forsyth County | Focus County |
| Cherokee, Hall, Gwinnett | Neighboring County Benchmarks |
| 30004 (Alpharetta/South Forsyth) | Zip Code |
| 30024 (Suwanee/SE Forsyth) | Zip Code |
| 30028 (Cumming/NW) | Zip Code |
| 30040 (Cumming/Central) | Zip Code |
| 30041 (Cumming/East) | Zip Code |
| 30506 (Gainesville/North Forsyth) | Zip Code |

---

## Data Sources
| Metric | Source | Years Available |
|---|---|---|
| Population & Income | US Census Bureau ACS 5-Year Estimates | 2010–2023 |
| Business Establishments | Census County Business Patterns (CBP) | 2000–2021 |
| Home Values | US Census Bureau ACS 5-Year Estimates | 2010–2023 |
| Employment by Industry | Census County Business Patterns (CBP) | 2000–2021 |

---

## How to Run

### Requirements
```powershell
pip install requests pandas
```

### Step 1 — Download Data (Optional)
Scripts 01 and 02 pull live data from the Census API. A free API key from api.census.gov/data/key_signup.html is recommended. The database is pre-built and ready to use without running these.

```powershell
python scripts/01_download_cbp.py
python scripts/02_download_acs.py
```

### Step 2 — Clean & Build Database
```powershell
python scripts/03_clean_data.py
python scripts/04_build_database.py
```

### Step 3 — SQL Queries
1. Open **DB Browser for SQLite**
2. File → Open Database → select `forsyth_boom.db`
3. Click the **Execute SQL** tab
4. Open `sql/forsyth_analysis.sql` and run any query

### Step 4 — Tableau Dashboards
View live on Tableau Public:
**[The Forsyth Boom](https://public.tableau.com/app/profile/bryce.gardner/viz/ForsythBoom/TheBusinessStory)**

---

## SQL Views Included
| View | Description |
|---|---|
| `vw_forsyth_growth_summary` | Population & income trends with YoY growth % |
| `vw_county_comparison` | All 4 counties side by side by year |
| `vw_small_vs_large` | Small vs large business count by year |
| `vw_zip_heatmap` | Zip code population & income for map dashboard |
| `vw_business_summary_by_year` | Total establishments and payroll by year |

---

## Key Findings
- Forsyth County population grew **57%** from 2010 to 2023 — from 175,511 to 275,000 — outpacing every neighboring county
- Median household income reached **$107,800** by 2023, ranking Forsyth among Georgia's wealthiest counties and well above the national median
- Total business establishments **nearly tripled** from ~2,800 in 2000 to over 8,000 in 2021
- **Small businesses (<50 employees) represent 82%+ of all establishments** every year — the county economy was built on entrepreneurship, not corporate relocation
- Median home values surged from **$250,900 in 2010 to $428,000 in 2023** — a 70% increase, with the steepest climb occurring post-2019
- The wealthiest zip code (30004, bordering Alpharetta) has a median household income of **$144,200** — nearly double the northernmost zip code (30506 at $87,800)
- Growth arrived from the south and is moving north — southern zip codes urbanized first, northern zip codes are the next frontier

---

## Author
Bryce Gardner
- GitHub: [brycegardner90](https://github.com/brycegardner90)
- LinkedIn: [Bryce Gardner](https://www.linkedin.com/in/bryce-gardner-16a889183)

---

## Portfolio Navigation

| Project | Topic | Tools |
|---|---|---|
| [Project 1 — Video Game Sales Analysis](https://github.com/brycegardner90/video-game-sales-analysis) | Global video game sales trends (1980–2020) | SQL · Power BI |
| [Project 2 — NFL Penalty Bias Analysis](https://github.com/brycegardner90/nfl-penalty-analysis) | Do certain NFL teams get more blown calls? | Python · SQL · Power BI |
| [Project 3 — Atlanta Rising](https://github.com/brycegardner90/Atlanta-Rising-A-Century-of-Growth) | Atlanta's century of economic & demographic growth | Python · SQLite · Power BI |
| [Project 4 — Restaurant Industry Analysis](https://github.com/brycegardner90/restaurant-industry-analysis) | National restaurant industry analysis | Python · SQLite · Tableau |
| **Project 5 — The Forsyth Boom** *(you are here)* | Forsyth County small business & growth analysis | Python · SQLite · Tableau |
