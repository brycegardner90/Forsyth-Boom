"""
Script 2 — Download Census ACS Population & Economic Data
Project: The Forsyth Boom
Source: Census Bureau ACS 5-Year Estimates + Decennial Census
Coverage: Forsyth, Cherokee, Hall, Gwinnett counties — 2005 to 2023
Also pulls zip-code level population for the heatmap dashboard.
"""

import requests
import pandas as pd
import os
import time

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# County FIPS codes (Georgia state FIPS = 13)
STATE_FIPS = "13"
COUNTIES = {
    "Forsyth":  "117",
    "Cherokee": "057",
    "Hall":     "139",
    "Gwinnett": "135",
}

# ACS 5-Year first available: 2009 (covers 2005-2009). Annually from 2010 onward.
ACS_YEARS = list(range(2010, 2024))  # 2010-2023

# Variables we want:
# B01003_001E = total population
# B19013_001E = median household income
# B23025_004E = employed civilians 16+
# B25077_001E = median home value
# B01002_001E = median age
ACS_VARS = "B01003_001E,B19013_001E,B23025_004E,B25077_001E,B01002_001E"


def fetch_acs_county(year, state, county):
    """Fetch ACS 5-year estimates for a single county."""
    url = f"https://api.census.gov/data/{year}/acs/acs5"
    params = {
        "get": f"NAME,{ACS_VARS}",
        "for": f"county:{county}",
        "in": f"state:{state}"
    }
    try:
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        df = pd.DataFrame(data[1:], columns=data[0])
        df['year'] = year
        return df
    except Exception as e:
        print(f"    ERROR {county} {year}: {e}")
        return None


# --- Pull all 4 counties across all years ---
print("=== Fetching ACS County Population & Economic Data ===")
county_frames = []
for county_name, county_fips in COUNTIES.items():
    print(f"\n  {county_name} County ({county_fips}):")
    for year in ACS_YEARS:
        print(f"    {year}...", end=' ')
        df = fetch_acs_county(year, STATE_FIPS, county_fips)
        if df is not None:
            df['county_name'] = county_name
            county_frames.append(df)
            print("✓")
        else:
            print("✗")
        time.sleep(0.4)

if county_frames:
    combined = pd.concat(county_frames, ignore_index=True)
    # Rename columns to readable names
    rename_map = {
        'B01003_001E': 'population',
        'B19013_001E': 'median_household_income',
        'B23025_004E': 'employed_civilians',
        'B25077_001E': 'median_home_value',
        'B01002_001E': 'median_age',
    }
    combined.rename(columns=rename_map, inplace=True)
    out_path = os.path.join(OUTPUT_DIR, 'acs_county_population.csv')
    combined.to_csv(out_path, index=False)
    print(f"\n✅ Saved: acs_county_population.csv ({len(combined)} rows)")
else:
    print("❌ No county ACS data retrieved.")


# --- Zip code level population for Forsyth County (Dashboard 3 map) ---
# Forsyth County zip codes
FORSYTH_ZIPS = ["30004", "30024", "30028", "30040", "30041", "30506", "30028", "30114"]

print("\n=== Fetching ACS Zip Code Level Population (for heat map) ===")
zip_frames = []

# ACS zip code (ZCTA) data available from 2011 onward
ZIP_YEARS = list(range(2011, 2024))

for year in ZIP_YEARS:
    print(f"  {year}...")
    url = f"https://api.census.gov/data/{year}/acs/acs5"
    params = {
        "get": f"NAME,B01003_001E,B19013_001E,B25077_001E",
        "for": "zip code tabulation area:*",
        "in": f"state:{STATE_FIPS}"
    }
    try:
        r = requests.get(url, params=params, timeout=45)
        r.raise_for_status()
        data = r.json()
        df = pd.DataFrame(data[1:], columns=data[0])
        # Filter to Forsyth zips only
        df_forsyth = df[df['zip code tabulation area'].isin(FORSYTH_ZIPS)].copy()
        df_forsyth['year'] = year
        zip_frames.append(df_forsyth)
        print(f"    Found {len(df_forsyth)} Forsyth zip codes")
    except Exception as e:
        print(f"    ERROR {year}: {e}")
    time.sleep(0.5)

if zip_frames:
    zip_combined = pd.concat(zip_frames, ignore_index=True)
    zip_combined.rename(columns={
        'B01003_001E': 'population',
        'B19013_001E': 'median_household_income',
        'B25077_001E': 'median_home_value',
        'zip code tabulation area': 'zip_code'
    }, inplace=True)
    out_path = os.path.join(OUTPUT_DIR, 'acs_zip_population.csv')
    zip_combined.to_csv(out_path, index=False)
    print(f"\n✅ Saved: acs_zip_population.csv ({len(zip_combined)} rows)")
else:
    print("❌ No zip code ACS data retrieved.")

print("\nScript 2 complete.")
