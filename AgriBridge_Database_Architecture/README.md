# AgriBridge — Step 2: Database & System Architecture

**Scope:** Tumakuru district, Karnataka (initial pilot), designed to expand district-wise later.  
**Status:** Architecture blueprint — not yet deployed and not populated with real agricultural records.

## Included files
- `01_architecture_and_design.md` — system layers, assumptions, workflows, privacy and implementation sequence.
- `02_schema.sql` — PostgreSQL/Supabase starter schema.
- `03_erd.mmd` — Mermaid ER diagram source.
- `04_data_dictionary.csv` — table/column purpose and units.
- `05_csv_templates/` — empty CSV templates with headers only.
- `06_validation_and_import_guide.md` — validation, provenance, import and testing guidance.

## Important limitations
1. This package does not contain real Tumakuru farm, soil, weather, crop-yield or farmer-cost records.
2. Groundwater categories and crop-area figures mentioned in the research are provisional source-reported facts. Load them only after checking the original report, assessment year, units and geographic level.
3. Crop requirements and suitability thresholds must be entered only after review against authoritative agronomic sources (ICAR, UAS Bengaluru, KVK and government publications).
4. A database schema does not prove data availability or recommendation accuracy.
5. The SQL has not been executed against your Supabase project. Back up existing data and test in a development project first.
6. The schema is deliberately modular. Do not store API keys, passwords, raw identity documents or unnecessary personal data in these tables.

## Suggested first implementation
1. Create a separate Supabase development project.
2. Review `02_schema.sql`; enable `pgcrypto` and run the script in a test environment.
3. Check tables and constraints.
4. Add verified administrative reference records (district, taluks, villages and agro-climatic zones) from official sources.
5. Import a small verified sample of public weather/crop/market data with source metadata.
6. Add real farmer/farm records only after consent and access controls are in place.
7. Test the API against this development database before connecting the existing React/FastAPI application.

## Supabase note
The schema uses UUIDs and PostgreSQL features supported by Supabase. `auth_user_id` is stored as a UUID without a hard foreign key to `auth.users`, so the SQL can also be reviewed outside Supabase. In a Supabase deployment, you may add a foreign key after confirming the desired account lifecycle. Row Level Security (RLS) policies should be configured before any real user data is exposed; see the privacy section in the architecture guide.

## Naming and units
Use SI/standard units consistently:
- Land area: hectares (`ha`); optionally store farmer-entered acres separately only at the UI boundary and convert to hectares.
- Rainfall: millimetres (`mm`).
- Temperature: degrees Celsius (`degC`).
- Soil pH: dimensionless.
- Soil nutrients: `mg/kg` unless the lab report specifies another method/unit.
- Yield: `kg/ha` or `tonne/ha`, with explicit unit field.
- Market prices: INR per quintal (`INR/quintal`) or the source's stated unit; never silently mix units.
- Water: cubic metres (`m3`) and irrigation depth (`mm`) where applicable.
- Costs and revenue: INR, with year/date and per-hectare/per-acre basis recorded.

All predicted values must be clearly marked as predictions and linked to a model version or rule-set version. Observed values must retain their source and observation date.
