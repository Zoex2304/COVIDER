"""
Quick data verification script to check COVID-19 processed data quality
"""
import pandas as pd

# Load data
df = pd.read_csv('data/processed/covid_19_processed.csv')

print("=" * 60)
print("COVID-19 PROCESSED DATA VERIFICATION")
print("=" * 60)

# 1. Date Range
df['ObservationDate'] = pd.to_datetime(df['ObservationDate'])
print(f"\n1. DATE RANGE:")
print(f"   Start: {df['ObservationDate'].min()}")
print(f"   End:   {df['ObservationDate'].max()}")
print(f"   Duration: {(df['ObservationDate'].max() - df['ObservationDate'].min()).days} days")

# 2. Countries
unique_countries = df['Country/Region'].nunique()
print(f"\n2. COUNTRIES:")
print(f"   Total: {unique_countries} countries/regions")
print(f"   Top 5 by max cases:")
top_countries = df.groupby('Country/Region')['Confirmed'].max().nlargest(5)
for country, cases in top_countries.items():
    print(f"      {country}: {cases:,}")

# 3. Data Quality
print(f"\n3. DATA QUALITY:")
print(f"   Total rows: {len(df):,}")
print(f"   Missing values:")
for col in ['Confirmed', 'Deaths', 'Recovered']:
    missing = df[col].isna().sum()
    print(f"      {col}: {missing} ({missing/len(df)*100:.2f}%)")

# 4. US Data Check (for wave analysis)
us_data = df[df['Country/Region'] == 'US'].copy()
us_timeline = us_data.groupby('ObservationDate')['Confirmed'].sum()
us_daily = us_timeline.diff().fillna(0)

print(f"\n4. US EPIDEMIC PROFILE:")
print(f"   Total confirmed: {us_timeline.max():,}")
print(f"   Peak daily cases: {us_daily.max():,.0f}")
print(f"   Date of peak: {us_daily.idxmax()}")
print(f"   Days with >1000 cases: {(us_daily > 1000).sum()}")

# 5. Italy vs US timing
print(f"\n5. ITALY vs US TIMING:")
italy_data = df[df['Country/Region'] == 'Italy'].copy()
italy_timeline = italy_data.groupby('ObservationDate')['Confirmed'].sum()

# Find when each country hit 1000 cases
us_1k = us_timeline[us_timeline > 1000].index.min()
italy_1k = italy_timeline[italy_timeline > 1000].index.min()

if pd.notna(us_1k) and pd.notna(italy_1k):
    lag_days = (us_1k - italy_1k).days
    print(f"   Italy reached 1K cases: {italy_1k.date()}")
    print(f"   US reached 1K cases:    {us_1k.date()}")
    print(f"   Lag: {lag_days} days (Italy leads by {lag_days} days)")
else:
    print(f"   Insufficient data to calculate lag")

print("\n" + "=" * 60)