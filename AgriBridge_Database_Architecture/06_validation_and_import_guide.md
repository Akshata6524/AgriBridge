# 06 — Validation, import and testing guide

## Before importing
- Verify the source organization, exact dataset title, URL, licence/terms and publication date.
- Confirm geographic level: district, taluk, hobli, village, station, grid or farm.
- Confirm time period, observation frequency and units.
- Keep an untouched copy of the original downloaded file.
- Calculate a checksum and register the import in `data_import_batches`.
- Never assume a file's column names or units; inspect its documentation.

## Import rules
1. Load raw data into a staging area first (not directly into production tables).
2. Preserve original source values and original units.
3. Normalize units only in a documented transformation.
4. Map administrative names using verified codes where available; do not fuzzy-match ambiguous place names silently.
5. Keep null values null. Zero is a real measurement and must not represent missing data.
6. Record rejected rows and reasons.
7. Store the source ID, import batch ID, observation date and spatial resolution.
8. Make imports repeatable and idempotent (use stable source keys/checksums to prevent duplicates).

## Recommended controlled vocabularies
- Soil parameters: `PH`, `EC`, `OC`, `N`, `P`, `K`, `TEXTURE`, `DEPTH`, `DRAINAGE`.
- Weather variables: `RAIN`, `TMAX`, `TMIN`, `RH`, `WIND`, `SOLAR_RADIATION`, `ETO`.
- Satellite features: `NDVI`, `EVI`, `SAVI`, `NDMI`, `NDWI`, `MSAVI`, `VV`, `VH`.
- Spatial resolution: `station`, `grid`, `district_aggregate`, `taluk_aggregate`, `village_aggregate`, `farm_measurement`, `farm_estimate`.
- Evidence status: `unverified`, `documented`, `download_tested`, `verified`, `suspect`, `rejected`.

## Unit checks
- Rainfall: mm per stated period.
- Temperature: degC.
- Relative humidity: percent (0–100).
- Soil pH: dimensionless.
- Soil nutrients: preserve lab-reported units and extraction method.
- Price: INR per stated mass unit; do not mix INR/kg and INR/quintal.
- Arrival quantity: preserve source unit.
- Area: hectares in normalized database.
- Yield: explicit quantity unit per explicit area basis.
- Water: m3 per defined period or mm depth.

## Initial tests
- Duplicate source record test.
- Missing source/date/unit test.
- Geographic foreign-key test.
- Negative rainfall/area/price/cost checks.
- Weather value and timestamp sanity checks (flag unusual values for review; do not auto-delete).
- Soil measurement unit/method consistency test.
- Market min <= modal <= max where all three exist (flag, do not blindly reject if source semantics differ).
- Yield derived calculation test only when harvested area and production unit are compatible.
- Recommendation must not rank a crop as eligible if a hard-exclusion rule is triggered.
- Recommendation must return insufficient-evidence when essential inputs are missing.
- Cross-farmer authorization test using two separate test accounts.
- Consent withdrawal test.
- Historical recommendation reproducibility test using stored input and rule/model versions.

## Supabase security checklist
- Enable RLS on all tables containing user-linked data before client exposure.
- Create policies based on authenticated user identity and farm ownership.
- Test that User A cannot read/update User B's farmer, farm, soil, recommendation, cost or harvest records.
- Staff access must be scoped to assigned farms and role.
- Never put service-role keys in React/Vite environment variables exposed to the browser.
- Keep secrets in backend environment variables or managed secrets.
- Test backup restoration and account deletion/retention workflows.

## CSV templates
Files in `05_csv_templates/` contain headers only. They are not datasets and contain no fabricated records.
