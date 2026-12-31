from pathlib import Path
import pandas as pd

p = Path("AgriBridge_Datasets/Processed")

daily = pd.read_csv(p / "tumakuru_taluk_daily_rainfall_2015_2024.csv")
annual = pd.read_csv(p / "tumakuru_taluk_annual_rainy_days_dry_spells_2015_2024.csv")
monsoon = pd.read_csv(p / "tumakuru_taluk_monsoon_dry_spells_2015_2024.csv")

checks = {}

checks["Annual records"] = len(annual) == 100
checks["Monsoon records"] = len(monsoon) == 100
checks["Annual days valid"] = annual["daily_records"].isin([365, 366]).all()
checks["Annual rainy + dry days"] = (
    annual["rainy_days_2_5mm_or_more"] +
    annual["dry_days_below_2_5mm"] ==
    annual["daily_records"]
).all()
checks["Monsoon days"] = (monsoon["daily_records"] == 122).all()
checks["Monsoon rainy + dry days"] = (
    monsoon["rainy_days_2_5mm_or_more"] +
    monsoon["dry_days_below_2_5mm"] ==
    monsoon["daily_records"]
).all()
checks["No negative rainfall"] = (daily["taluk_average_rainfall_mm"] >= 0).all()
checks["No missing rainfall"] = daily["taluk_average_rainfall_mm"].notna().all()
checks["No duplicate daily records"] = not daily.duplicated(["taluk_code", "date"]).any()

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

print("\nOVERALL:", "PASS" if all(checks.values()) else "CHECK REQUIRED")
