import pandas as pd
from pathlib import Path

source = Path("AgriBridge_Datasets/Raw/horizontal_crop_vertical_year_report.xls")
output = Path("AgriBridge_Datasets/Processed/tumakuru_crop_statistics.csv")

# Read the original HTML report with its three-level headings
df = pd.read_html(source, header=[0, 1, 2])[0]

# Convert the wide table into a clean long-format dataset
records = []

for _, row in df.iterrows():
    state = str(row.iloc[0]).replace("1. ", "").strip()
    district = str(row.iloc[1]).replace("1. ", "").strip()
    year = str(row.iloc[2]).strip()

    for col in df.columns[3:]:
        crop, season, measurement = col

        records.append({
            "state": state,
            "district": district,
            "year": year,
            "crop": crop,
            "season": season,
            "measurement": measurement,
            "value": row[col]
        })

clean = pd.DataFrame(records)

# Save without changing the original report
output.parent.mkdir(parents=True, exist_ok=True)
clean.to_csv(output, index=False)

print("CLEANING COMPLETE")
print("Output:", output)
print("Rows:", len(clean))
print("Columns:", list(clean.columns))
print("\nYear range:")
print(clean["year"].drop_duplicates().to_list())

print("\nCrop count:", clean["crop"].nunique())
print("Crop names:", sorted(clean["crop"].unique()))

print("\nMeasurement types:")
print(clean["measurement"].value_counts().to_string())

print("\nMissing values:")
print(clean["value"].isna().sum())

print("\nSample records:")
print(clean.head(12).to_string(index=False))
