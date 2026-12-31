import pandas as pd
import numpy as np

old = pd.read_csv(
    "AgriBridge_Datasets/Processed/tumakuru_daily_rainfall_2022.csv"
)
new = pd.read_csv(
    "AgriBridge_Datasets/Processed/tumakuru_daily_rainfall_2022_2024.csv"
)

old["date"] = pd.to_datetime(old["date"])
new["date"] = pd.to_datetime(new["date"])

new_2022 = new[new["date"].dt.year == 2022]

comparison = old.merge(
    new_2022,
    on="date",
    suffixes=("_old", "_new"),
    validate="one_to_one"
)

difference = (
    comparison["district_average_rainfall_mm_old"]
    - comparison["district_average_rainfall_mm_new"]
).abs()

print("MATCHED DATES:", len(comparison))
print("MAXIMUM DAILY DIFFERENCE (mm):", difference.max())
print("IDENTICAL DAILY VALUES:", np.allclose(
    comparison["district_average_rainfall_mm_old"],
    comparison["district_average_rainfall_mm_new"],
    atol=0.000001
))
print("OLD ANNUAL TOTAL:", old["district_average_rainfall_mm"].sum())
print("NEW ANNUAL TOTAL:", new_2022["district_average_rainfall_mm"].sum())
