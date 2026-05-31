"""
Script 3 — Clean & Merge Raw Data
Project: The Forsyth Boom
Reads raw CSVs from data/raw/, cleans them, and outputs to data/cleaned/
These cleaned files go directly into SQLite via Script 4.
"""

import pandas as pd
import numpy as np
import os

RAW_DIR   = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
CLEAN_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'cleaned')
os.makedirs(CLEAN_DIR, exist_ok=True)


# ──────────────────────────────────────────────
# 1. Clean ACS County Population Data
# ──────────────────────────────────────────────
print("=== Cleaning ACS County Population ===")
try:
    df = pd.read_csv(os.path.join(RAW_DIR, 'acs_county_population.csv'))
    print(f"  Loaded: {len(df)} rows")

    # Convert numeric columns (Census returns strings, nulls as -666666666)
    num_cols = ['population', 'median_household_income', 'employed_civilians',
                'median_home_value', 'median_age']
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col] = df[col].replace(-666666666, np.nan)

    # Keep only columns we need
    keep_cols = ['year', 'county_name', 'state', 'county'] + \
                [c for c in num_cols if c in df.columns]
    df = df[keep_cols].copy()
    df = df.sort_values(['county_name', 'year']).reset_index(drop=True)

    out = os.path.join(CLEAN_DIR, 'county_population_clean.csv')
    df.to_csv(out, index=False)
    print(f"  ✅ Saved: county_population_clean.csv ({len(df)} rows)")
    print(df.head(3).to_string())
except FileNotFoundError:
    print("  ⚠️  acs_county_population.csv not found — run Script 2 first")


# ──────────────────────────────────────────────
# 2. Clean ACS Zip Code Population Data
# ──────────────────────────────────────────────
print("\n=== Cleaning ACS Zip Code Population ===")
try:
    df = pd.read_csv(os.path.join(RAW_DIR, 'acs_zip_population.csv'))
    print(f"  Loaded: {len(df)} rows")

    num_cols = ['population', 'median_household_income', 'median_home_value']
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col] = df[col].replace(-666666666, np.nan)

    # Add zip code label for readability
    zip_labels = {
        "30004": "Alpharetta/South Forsyth",
        "30024": "Suwanee/SE Forsyth",
        "30028": "Cumming/NW",
        "30040": "Cumming/Central",
        "30041": "Cumming/East",
        "30506": "Gainesville/North Forsyth",
        "30114": "Canton/West Forsyth Edge",
    }
    df['zip_label'] = df['zip_code'].astype(str).map(zip_labels).fillna('Other')

    df = df.sort_values(['zip_code', 'year']).reset_index(drop=True)
    out = os.path.join(CLEAN_DIR, 'zip_population_clean.csv')
    df.to_csv(out, index=False)
    print(f"  ✅ Saved: zip_population_clean.csv ({len(df)} rows)")
    print(df.head(3).to_string())
except FileNotFoundError:
    print("  ⚠️  acs_zip_population.csv not found — run Script 2 first")


# ──────────────────────────────────────────────
# 3. Clean CBP Business Totals
# ──────────────────────────────────────────────
print("\n=== Cleaning CBP Business Totals ===")
try:
    df = pd.read_csv(os.path.join(RAW_DIR, 'cbp_forsyth_total.csv'))
    print(f"  Loaded: {len(df)} rows")

    # Identify NAICS label column regardless of vintage
    naics_label_col = next((c for c in df.columns if 'LABEL' in c), None)
    naics_code_col  = next((c for c in df.columns if 'NAICS' in c and 'LABEL' not in c), None)

    num_cols = ['EMP', 'ESTAB', 'PAYANN']
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col] = df[col].replace(-1, np.nan)  # CBP suppression flag

    rename = {'EMP': 'total_employees', 'ESTAB': 'establishments', 'PAYANN': 'annual_payroll_1000s'}
    if naics_label_col:
        rename[naics_label_col] = 'industry_label'
    if naics_code_col:
        rename[naics_code_col] = 'naics_code'
    df.rename(columns=rename, inplace=True)

    df['annual_payroll_dollars'] = df['annual_payroll_1000s'] * 1000

    df = df.sort_values(['year', 'naics_code'] if 'naics_code' in df.columns else ['year']).reset_index(drop=True)
    out = os.path.join(CLEAN_DIR, 'cbp_totals_clean.csv')
    df.to_csv(out, index=False)
    print(f"  ✅ Saved: cbp_totals_clean.csv ({len(df)} rows)")
    print(df.head(3).to_string())
except FileNotFoundError:
    print("  ⚠️  cbp_forsyth_total.csv not found — run Script 1 first")


# ──────────────────────────────────────────────
# 4. Clean CBP by Employment Size Band
# ──────────────────────────────────────────────
print("\n=== Cleaning CBP Employment Size Bands ===")
try:
    df = pd.read_csv(os.path.join(RAW_DIR, 'cbp_forsyth_by_size.csv'))
    print(f"  Loaded: {len(df)} rows")

    if 'ESTAB' in df.columns:
        df['ESTAB'] = pd.to_numeric(df['ESTAB'], errors='coerce')

    # EMPSZES codes:
    # 001 = All, 212 = <5, 220 = 5-9, 230 = 10-19, 240 = 20-49,
    # 250 = 50-99, 260 = 100-249, 270 = 250-499, 280 = 500-999, 290 = 1000+
    small_biz_codes = ['212', '220', '230', '240']   # <50 employees = small
    large_biz_codes = ['250', '260', '270', '280', '290']  # 50+ = large

    if 'EMPSZES' in df.columns:
        df['size_category'] = df['EMPSZES'].astype(str).apply(
            lambda x: 'Small (<50 employees)' if x in small_biz_codes
                      else ('Large (50+ employees)' if x in large_biz_codes
                            else 'Total')
        )

    df.rename(columns={'ESTAB': 'establishments', 'EMPSZES_LABEL': 'size_label'}, inplace=True)
    df = df.sort_values(['year', 'EMPSZES'] if 'EMPSZES' in df.columns else ['year']).reset_index(drop=True)

    out = os.path.join(CLEAN_DIR, 'cbp_by_size_clean.csv')
    df.to_csv(out, index=False)
    print(f"  ✅ Saved: cbp_by_size_clean.csv ({len(df)} rows)")
    print(df.head(5).to_string())
except FileNotFoundError:
    print("  ⚠️  cbp_forsyth_by_size.csv not found — run Script 1 first")


print("\n✅ Script 3 complete. Cleaned files ready in data/cleaned/")
