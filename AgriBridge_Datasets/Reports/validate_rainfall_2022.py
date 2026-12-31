import pandas as pd

path = "AgriBridge_Datasets/Processed/tumakuru_daily_rainfall_2022.csv"
df = pd.read_csv(path)

df["date"] = pd.to_datetime(df["date"])

print("DATE RANGE:", df["date"].min().date(), "to", df["date"].max().date())
print("UNIQUE DATES:", df["date"].nunique())
print("MISSING RAINFALL:", df["district_average_rainfall_mm"].isna().sum())
print("NEGATIVE RAINFALL:", (df["district_average_rainfall_mm"] < 0).sum())
print("MINIMUM DAILY RAINFALL:", df["district_average_rainfall_mm"].min())
print("MAXIMUM DAILY RAINFALL:", df["district_average_rainfall_mm"].max())
print("ANNUAL TOTAL:", round(df["district_average_rainfall_mm"].sum(), 2), "mm")

print("\nMONTHLY TOTALS:")
print(df.groupby(df["date"].dt.month)["district_average_rainfall_mm"].sum().round(2))

print("\nVALID AREA PERCENTAGE:")
print(df["valid_area_percentage"].describe())
