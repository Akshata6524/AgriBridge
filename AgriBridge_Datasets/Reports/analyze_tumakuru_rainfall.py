from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "Processed" / "tumakuru_daily_rainfall_2015_2024.csv"
OUTPUT = BASE / "Processed"
REPORTS = BASE / "Reports"

df = pd.read_csv(INPUT, parse_dates=["date"])
df = df.sort_values("date").copy()

rain = "district_average_rainfall_mm"

if df[rain].isna().any():
    raise ValueError("Missing rainfall values found.")

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# Monthly rainfall totals for every year
monthly = (
    df.groupby(["year", "month"], as_index=False)
      .agg(
          rainfall_mm=(rain, "sum"),
          days=("date", "count")
      )
)

monthly.to_csv(
    OUTPUT / "tumakuru_monthly_rainfall_2015_2024.csv",
    index=False
)

# Calendar-month statistics across all ten years
month_stats = (
    monthly.groupby("month")["rainfall_mm"]
    .agg(
        mean_mm="mean",
        median_mm="median",
        minimum_mm="min",
        maximum_mm="max"
    )
    .reset_index()
)

month_stats.to_csv(
    OUTPUT / "tumakuru_monthly_rainfall_statistics_2015_2024.csv",
    index=False
)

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
    12: "Post-monsoon"
}

df["season"] = df["month"].map(season_map)

seasonal = (
    df.groupby(["year", "season"], as_index=False)
      .agg(
          rainfall_mm=(rain, "sum"),
          days=("date", "count")
      )
)

seasonal.to_csv(
    OUTPUT / "tumakuru_seasonal_rainfall_2015_2024.csv",
    index=False
)

season_stats = (
    seasonal.groupby("season")["rainfall_mm"]
    .agg(
        mean_mm="mean",
        median_mm="median",
        minimum_mm="min",
        maximum_mm="max"
    )
    .reset_index()
)

season_stats.to_csv(
    OUTPUT / "tumakuru_seasonal_rainfall_statistics_2015_2024.csv",
    index=False
)

# Generate a readable report
report = []
report.append("TUMAKURU DISTRICT RAINFALL SEASONAL ANALYSIS")
report.append("=" * 48)
report.append("Period: 2015-2024")
report.append("Source: IMD 0.25-degree daily gridded rainfall")
report.append("Values represent district-wide area-weighted rainfall.")
report.append("")

report.append("MONTHLY RAINFALL STATISTICS (mm)")
report.append(month_stats.round(2).to_string(index=False))
report.append("")

report.append("SEASONAL RAINFALL STATISTICS (mm)")
report.append(season_stats.round(2).to_string(index=False))
report.append("")

report.append("YEAR-WISE SEASONAL RAINFALL (mm)")
report.append(
    seasonal.pivot(
        index="year",
        columns="season",
        values="rainfall_mm"
    ).round(2).to_string()
)
report.append("")

report.append("Interpretation note:")
report.append(
    "These are meteorological seasons, not official crop-season "
    "classifications. Use crop calendars and local agronomic "
    "information separately when making crop recommendations."
)

report_path = REPORTS / "tumakuru_rainfall_seasonal_analysis_2015_2024.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("MONTHLY RAINFALL STATISTICS (mm)")
print(month_stats.round(2).to_string(index=False))

print("\nSEASONAL RAINFALL STATISTICS (mm)")
print(season_stats.round(2).to_string(index=False))

print("\nYEAR-WISE SEASONAL RAINFALL (mm)")
print(
    seasonal.pivot(
        index="year",
        columns="season",
        values="rainfall_mm"
    ).round(2).to_string()
)

print("\nFILES CREATED:")
print("1.", OUTPUT / "tumakuru_monthly_rainfall_2015_2024.csv")
print("2.", OUTPUT / "tumakuru_monthly_rainfall_statistics_2015_2024.csv")
print("3.", OUTPUT / "tumakuru_seasonal_rainfall_2015_2024.csv")
print("4.", OUTPUT / "tumakuru_seasonal_rainfall_statistics_2015_2024.csv")
print("5.", report_path)
