from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "Processed" / "tumakuru_taluk_daily_rainfall_2015_2024.csv"
OUT = ROOT / "Processed"
REPORTS = ROOT / "Reports"

df = pd.read_csv(INPUT, parse_dates=["date"])
rain = "taluk_average_rainfall_mm"

df = df.sort_values(["taluk_code", "date"]).copy()
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

DRY_THRESHOLD = 2.5
RAINY_THRESHOLD = 2.5
HIGH_RAIN_THRESHOLD = 10.0

def longest_spell(values, condition):
    longest = 0
    current = 0

    for value in values:
        if condition(value):
            current += 1
            longest = max(longest, current)
        else:
            current = 0

    return longest

# 1. Annual rainy days and dry spells
annual_rows = []

for (code, name, year), group in df.groupby(
    ["taluk_code", "taluk_name", "year"]
):
    values = group[rain].tolist()

    annual_rows.append({
        "taluk_code": code,
        "taluk_name": name,
        "year": year,
        "total_rainfall_mm": sum(values),
        "rainy_days_2_5mm_or_more": sum(
            v >= RAINY_THRESHOLD for v in values
        ),
        "dry_days_below_2_5mm": sum(
            v < DRY_THRESHOLD for v in values
        ),
        "days_10mm_or_more": sum(
            v >= HIGH_RAIN_THRESHOLD for v in values
        ),
        "longest_dry_spell_days": longest_spell(
            values, lambda v: v < DRY_THRESHOLD
        ),
        "daily_records": len(values)
    })

annual = pd.DataFrame(annual_rows)

annual.to_csv(
    OUT / "tumakuru_taluk_annual_rainy_days_dry_spells_2015_2024.csv",
    index=False
)

# 2. Southwest monsoon dry spells (June-September)
monsoon = df[df["month"].between(6, 9)].copy()

monsoon_rows = []

for (code, name, year), group in monsoon.groupby(
    ["taluk_code", "taluk_name", "year"]
):
    values = group.sort_values("date")[rain].tolist()

    monsoon_rows.append({
        "taluk_code": code,
        "taluk_name": name,
        "year": year,
        "monsoon_rainfall_mm": sum(values),
        "rainy_days_2_5mm_or_more": sum(
            v >= RAINY_THRESHOLD for v in values
        ),
        "dry_days_below_2_5mm": sum(
            v < DRY_THRESHOLD for v in values
        ),
        "longest_monsoon_dry_spell_days": longest_spell(
            values, lambda v: v < DRY_THRESHOLD
        ),
        "daily_records": len(values)
    })

monsoon_result = pd.DataFrame(monsoon_rows)

monsoon_result.to_csv(
    OUT / "tumakuru_taluk_monsoon_dry_spells_2015_2024.csv",
    index=False
)

# 3. Summary report
annual_summary = (
    annual.groupby("taluk_name")
    .agg(
        mean_annual_rainfall_mm=("total_rainfall_mm", "mean"),
        mean_rainy_days=("rainy_days_2_5mm_or_more", "mean"),
        mean_dry_days=("dry_days_below_2_5mm", "mean"),
        mean_longest_dry_spell_days=("longest_dry_spell_days", "mean"),
        maximum_dry_spell_days=("longest_dry_spell_days", "max")
    )
    .sort_values("mean_annual_rainfall_mm", ascending=False)
)

monsoon_summary = (
    monsoon_result.groupby("taluk_name")
    .agg(
        mean_monsoon_rainfall_mm=("monsoon_rainfall_mm", "mean"),
        mean_monsoon_dry_spell_days=(
            "longest_monsoon_dry_spell_days", "mean"
        ),
        maximum_monsoon_dry_spell_days=(
            "longest_monsoon_dry_spell_days", "max"
        )
    )
)

report = [
    "TUMAKURU TALUK-WISE RAINY DAYS AND DRY SPELL ANALYSIS",
    "Period: 2015-2024",
    "Dry day: rainfall < 2.5 mm",
    "Rainy day: rainfall >= 2.5 mm",
    "Higher-intensity rainfall day: rainfall >= 10 mm",
    "Southwest monsoon: June-September",
    "",
    "ANNUAL SUMMARY BY TALUK",
    annual_summary.to_string(),
    "",
    "SOUTHWEST MONSOON SUMMARY BY TALUK",
    monsoon_summary.to_string(),
    "",
    "ANNUAL RESULTS",
    annual.to_string(index=False),
    "",
    "MONSOON RESULTS",
    monsoon_result.to_string(index=False),
    "",
    "LIMITATIONS",
    "- Rainfall values represent taluk spatial averages, not farm measurements.",
    "- A taluk-average dry day does not prove that every location was dry.",
    "- Dry spells are calculated within each calendar year or monsoon period.",
    "- The 2.5 mm threshold is an analytical threshold, not a universal crop-water threshold.",
    "- These statistics alone do not establish crop suitability."
]

report_path = REPORTS / "tumakuru_taluk_rainy_days_dry_spells_2015_2024.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("ANALYSIS COMPLETED")
print("Annual records:", len(annual))
print("Monsoon records:", len(monsoon_result))

print("\nANNUAL SUMMARY:")
print(annual_summary.round(2).to_string())

print("\nMONSOON SUMMARY:")
print(monsoon_summary.round(2).to_string())

print("\nFILES CREATED:")
print(OUT / "tumakuru_taluk_annual_rainy_days_dry_spells_2015_2024.csv")
print(OUT / "tumakuru_taluk_monsoon_dry_spells_2015_2024.csv")
print(report_path)
