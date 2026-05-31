"""
Script 1 — Download Census County Business Patterns (CBP) Data
Project: The Forsyth Boom
Source: Census Bureau API — County Business Patterns
Coverage: Forsyth County, GA (FIPS: 13117) — 2000 to 2021
"""

import requests
import pandas as pd
import os
import time

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Georgia FIPS = 13, Forsyth County FIPS = 117
STATE_FIPS = "13"
COUNTY_FIPS = "117"

# CBP API years available (2000-2021 via Census API)
YEARS = list(range(2000, 2022))

# Fields to pull
# EMP = total employees, ESTAB = number of establishments, PAYANN = annual payroll ($1000s)
FIELDS = "EMP,ESTAB,PAYANN,NAICS2017,NAICS2017_LABEL"


def fetch_cbp_year(year):
    """Fetch County Business Patterns for Forsyth County for a given year."""
    # The endpoint changed over time
    if year >= 2017:
        url = f"https://api.census.gov/data/{year}/cbp"
        params = {
            "get": "EMP,ESTAB,PAYANN,NAICS2017,NAICS2017_LABEL",
            "for": f"county:{COUNTY_FIPS}",
            "in": f"state:{STATE_FIPS}",
            "EMPSZES": "001"  # Total (all sizes)
        }
    elif year >= 2012:
        url = f"https://api.census.gov/data/{year}/cbp"
        params = {
            "get": "EMP,ESTAB,PAYANN,NAICS2012,NAICS2012_LABEL",
            "for": f"county:{COUNTY_FIPS}",
            "in": f"state:{STATE_FIPS}",
            "EMPSZES": "001"
        }
    else:
        url = f"https://api.census.gov/data/{year}/cbp"
        params = {
            "get": "EMP,ESTAB,PAYANN,NAICS2007,NAICS2007_LABEL",
            "for": f"county:{COUNTY_FIPS}",
            "in": f"state:{STATE_FIPS}",
            "EMPSZES": "001"
        }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        df = pd.DataFrame(data[1:], columns=data[0])
        df['year'] = year
        return df
    except Exception as e:
        print(f"  ERROR for {year}: {e}")
        return None


def fetch_cbp_by_employment_size(year):
    """Fetch establishment counts by employment size band for small vs large analysis."""
    if year >= 2017:
        url = f"https://api.census.gov/data/{year}/cbp"
        params = {
            "get": "ESTAB,EMPSZES,EMPSZES_LABEL",
            "for": f"county:{COUNTY_FIPS}",
            "in": f"state:{STATE_FIPS}",
        }
    else:
        url = f"https://api.census.gov/data/{year}/cbp"
        params = {
            "get": "ESTAB,EMPSZES,EMPSZES_LABEL",
            "for": f"county:{COUNTY_FIPS}",
            "in": f"state:{STATE_FIPS}",
        }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        df = pd.DataFrame(data[1:], columns=data[0])
        df['year'] = year
        return df
    except Exception as e:
        print(f"  ERROR size bands {year}: {e}")
        return None


# --- Run total employment/establishments pull ---
print("=== Fetching CBP Total Data (Employment & Establishments) ===")
all_frames = []
for year in YEARS:
    print(f"  Fetching {year}...")
    df = fetch_cbp_year(year)
    if df is not None:
        all_frames.append(df)
    time.sleep(0.5)  # Be kind to the API

if all_frames:
    combined = pd.concat(all_frames, ignore_index=True)
    out_path = os.path.join(OUTPUT_DIR, 'cbp_forsyth_total.csv')
    combined.to_csv(out_path, index=False)
    print(f"\n✅ Saved: cbp_forsyth_total.csv ({len(combined)} rows)")
else:
    print("❌ No data retrieved for total CBP.")

# --- Run employment size band pull ---
print("\n=== Fetching CBP by Employment Size Band ===")
size_frames = []
for year in YEARS:
    print(f"  Fetching {year}...")
    df = fetch_cbp_by_employment_size(year)
    if df is not None:
        size_frames.append(df)
    time.sleep(0.5)

if size_frames:
    size_combined = pd.concat(size_frames, ignore_index=True)
    out_path = os.path.join(OUTPUT_DIR, 'cbp_forsyth_by_size.csv')
    size_combined.to_csv(out_path, index=False)
    print(f"\n✅ Saved: cbp_forsyth_by_size.csv ({len(size_combined)} rows)")
else:
    print("❌ No data retrieved for size band CBP.")

print("\nScript 1 complete.")
