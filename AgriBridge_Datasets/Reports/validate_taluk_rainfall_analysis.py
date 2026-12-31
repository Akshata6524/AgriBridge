from pathlib import Path
import pandas as pd

p = Path("AgriBridge_Datasets/Processed")

annual = pd.read_csv(p / "tumakuru_taluk_annual_rainfall_2015_2024.csv")
monthly = pd.read_csv(p / "tumakuru_taluk_monthly_rainfall_2015_2024.csv")
seasonal = pd.read_csv(p / "tumakuru_taluk_seasonal_rainfall_2015_2024.csv")

keys = ["taluk_code", "taluk_name", "year"]

a = annual.set_index(keys)["annual_rainfall_mm"].sort_index()
m = monthly.groupby(keys)["monthly_rainfall_mm"].sum().sort_index()
s = seasonal.groupby(keys)["seasonal_rainfall_mm"].sum().sort_index()

print("ANNUAL VS MONTHLY MAX DIFFERENCE:",
      (a - m).abs().max())

print("ANNUAL VS SEASONAL MAX DIFFERENCE:",
      (a - s).abs().max())

print("ANNUAL RECORDS:", len(annual))
print("MONTHLY RECORDS:", len(monthly))
print("SEASONAL RECORDS:", len(seasonal))

print("MONTHLY RECORDS PER TALUK-YEAR:",
      monthly.groupby(keys).size().value_counts().to_dict())

print("SEASONAL RECORDS PER TALUK-YEAR:",
      seasonal.groupby(keys).size().value_counts().to_dict())

print("\nRESULT:",
      "PASS" if (a.index.equals(m.index)
                 and a.index.equals(s.index)
                 and (a-m).abs().max() < 0.001
                 and (a-s).abs().max() < 0.001)
      else "CHECK REQUIRED")
