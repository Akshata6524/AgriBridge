from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "Processed" / "tumakuru_taluk_daily_rainfall_2015_2024.csv"
OUT = ROOT / "Processed"

df = pd.read_csv(INPUT, parse_dates=["date"])

rain = "taluk_average_rainfall_mm"

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# Meteorological seasons
season_map = {
    1: "Winter",
    2: "Winter",
    3: "Pre-monsoon",
    4: "Pre-monsoon",
    5: "Pre-monsoon",
    6: "Southwest monsoon",
    7: "Southwest monsoon",
    8: "Southwest monsoon",
    9: "Southwest monsoon",
    10: "Post-monsoon",
    11: "Post-monsoon",
    12: "Post-monsoon",
}

df["season"] = df["month"].map(season_map)

# 1. Annual rainfall
annual = (
    df.groupby(["taluk_code", "taluk_name", "year"], as_index=False)
      .agg(
          annual_rainfall_mm=(rain, "sum"),
          rainy_days_2_5mm=(rain, lambda x: (x >= 2.5).sum()),
          heavy_rain_days_10mm=(rain, lambda x: (x >= 10).sum()),
          daily_records=(rain, "count")
      )
)

annual.to_csv(
    OUT / "tumakuru_taluk_annual_rainfall_2015_2024.csv",
    index=False
)

# 2. Monthly rainfall
monthly = (
    df.groupby(
        ["taluk_code", "taluk_name", "year", "month"],
        as_index=False
    )
    .agg(
        monthly_rainfall_mm=(rain, "sum"),
        rainy_days_2_5mm=(rain, lambda x: (x >= 2.5).sum()),
        daily_records=(rain, "count")
    )
)

monthly.to_csv(
    OUT / "tumakuru_taluk_monthly_rainfall_2015_2024.csv",
    index=False
)

# 3. Ten-year monthly statistics
monthly_stats = (
    monthly.groupby(
        ["taluk_code", "taluk_name", "month"],
        as_index=False
    )
    .agg(
        mean_monthly_rainfall_mm=("monthly_rainfall_mm", "mean"),
        min_monthly_rainfall_mm=("monthly_rainfall_mm", "min"),
        max_monthly_rainfall_mm=("monthly_rainfall_mm", "max"),
        std_monthly_rainfall_mm=("monthly_rainfall_mm", "std")
    )
)

monthly_stats.to_csv(
    OUT / "tumakuru_taluk_monthly_rainfall_statistics_2015_2024.csv",
    index=False
)

# 4. Seasonal rainfall
seasonal = (
    df.groupby(
        ["taluk_code", "taluk_name", "year", "season"],
        as_index=False
    )
    .agg(
        seasonal_rainfall_mm=(rain, "sum"),
        rainy_days_2_5mm=(rain, lambda x: (x >= 2.5).sum()),
        daily_records=(rain, "count")
    )
)

seasonal.to_csv(
    OUT / "tumakuru_taluk_seasonal_rainfall_2015_2024.csv",
    index=False
)

# Summary report
report = []

report.append("TUMAKURU TALUK-WISE RAINFALL ANALYSIS")
report.append("Period: 2015-2024")
report.append("Rainfall unit: mm")
report.append("")

report.append("ANNUAL RAINFALL BY TALUK")
report.append(annual.to_string(index=False))
report.append("")

report.append("AVERAGE ANNUAL RAINFALL BY TALUK")
average = (
    annual.groupby("taluk_name")["annual_rainfall_mm"]
    .mean()
    .sort_values(ascending=False)
)
report.append(average.to_string())
report.append("")

report.append("AVERAGE SEASONAL RAINFALL BY TALUK")
season_avg = (
    seasonal.groupby(["taluk_name", "season"])["seasonal_rainfall_mm"]
    .mean()
    .unstack()
)
report.append(season_avg.to_string())
report.append("")

report.append("LIMITATIONS")
report.append("- Taluk averages are not farm-level rainfall measurements.")
report.append("- Grid-cell overlap uses approximate 0.25-degree footprints.")
report.append("- Seasonal groups are meteorological, not crop-specific calendars.")
report.append("- Ten years are insufficient to establish official climate normals.")

report_path = ROOT / "Reports" / "tumakuru_taluk_rainfall_analysis_2015_2024.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("ANALYSIS COMPLETED")
print("Annual records:", len(annual))
print("Monthly records:", len(monthly))
print("Monthly statistics records:", len(monthly_stats))
print("Seasonal records:", len(seasonal))
print("\nAVERAGE ANNUAL RAINFALL BY TALUK:")
print(average.round(2).to_string())
print("\nFILES CREATED:")
print("1.", OUT / "tumakuru_taluk_annual_rainfall_2015_2024.csv")
print("2.", OUT / "tumakuru_taluk_monthly_rainfall_2015_2024.csv")
print("3.", OUT / "tumakuru_taluk_monthly_rainfall_statistics_2015_2024.csv")
print("4.", OUT / "tumakuru_taluk_seasonal_rainfall_2015_2024.csv")
print("5.", report_path)
