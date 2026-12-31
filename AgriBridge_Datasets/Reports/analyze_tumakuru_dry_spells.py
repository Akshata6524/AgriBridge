from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "Processed" / "tumakuru_daily_rainfall_2015_2024.csv"
OUTPUT = BASE / "Processed"
REPORTS = BASE / "Reports"

df = pd.read_csv(INPUT, parse_dates=["date"])
df = df.sort_values("date").copy()

rain = "district_average_rainfall_mm"

if df[rain].isna().any() or (df[rain] < 0).any():
    raise ValueError("Invalid rainfall values found.")

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["dry_day"] = df[rain] < 2.5

def longest_dry_spell(group):
    longest = current = 0

    for is_dry in group["dry_day"]:
        if is_dry:
            current += 1
            longest = max(longest, current)
        else:
            current = 0

    return longest

annual_rows = []
monsoon_rows = []

for year, group in df.groupby("year"):
    annual_rows.append({
        "year": year,
        "total_days": len(group),
        "rainy_days_ge_2_5mm": int((group[rain] >= 2.5).sum()),
        "rainy_days_ge_10mm": int((group[rain] >= 10).sum()),
        "dry_days_lt_2_5mm": int((group[rain] < 2.5).sum()),
        "longest_dry_spell_days": longest_dry_spell(group)
    })

    monsoon = group[group["month"].between(6, 9)].copy()

    monsoon_rows.append({
        "year": year,
        "monsoon_days": len(monsoon),
        "rainy_days_ge_2_5mm": int((monsoon[rain] >= 2.5).sum()),
        "dry_days_lt_2_5mm": int((monsoon[rain] < 2.5).sum()),
        "longest_dry_spell_days": longest_dry_spell(monsoon)
    })

annual = pd.DataFrame(annual_rows)
monsoon = pd.DataFrame(monsoon_rows)

annual.to_csv(
    OUTPUT / "tumakuru_annual_rainy_days_dry_spells_2015_2024.csv",
    index=False
)

monsoon.to_csv(
    OUTPUT / "tumakuru_monsoon_dry_spells_2015_2024.csv",
    index=False
)

report = [
    "TUMAKURU RAINY DAYS AND DRY SPELL ANALYSIS",
    "=" * 48,
    "Period: 2015-2024",
    "Dry day: district-average daily rainfall below 2.5 mm.",
    "Rainy day: district-average daily rainfall at least 2.5 mm.",
    "These are district-average indicators, not station-level classifications.",
    "",
    "ANNUAL RESULTS",
    annual.to_string(index=False),
    "",
    "SOUTHWEST MONSOON RESULTS (JUNE-SEPTEMBER)",
    monsoon.to_string(index=False),
    ""
]

report_path = REPORTS / "tumakuru_rainy_days_dry_spells_2015_2024.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("ANNUAL RAINY DAYS AND DRY SPELLS")
print(annual.to_string(index=False))

print("\nSOUTHWEST MONSOON DRY SPELLS")
print(monsoon.to_string(index=False))

print("\nFILES CREATED:")
print(OUTPUT / "tumakuru_annual_rainy_days_dry_spells_2015_2024.csv")
print(OUTPUT / "tumakuru_monsoon_dry_spells_2015_2024.csv")
print(report_path)
