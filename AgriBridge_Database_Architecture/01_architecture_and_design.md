# 01 — AgriBridge system architecture and database design

## 1. Purpose and scope

AgriBridge is an agricultural decision-support system, not a single crop-classification model. The first deployment scope is Tumakuru district, Karnataka. The design supports ten taluks and later expansion to other districts without changing the core model.

The system should produce explainable recommendations by combining:
1. Verified farm and soil information.
2. Agro-climatic and seasonal context.
3. Available water and irrigation reliability.
4. Crop/variety requirements and agronomic constraints.
5. Yield estimates (only when evidence supports them).
6. Harvest-window market outlook.
7. Cultivation costs, transport and risk.
8. Data quality and uncertainty.

Agricultural suitability and economic profitability are separate outputs. A high estimated profit must never override a critical agronomic or water constraint.

## 2. High-level architecture

```mermaid
flowchart TD
  A[Farmer / Extension Officer] --> B[React + Vite UI]
  B --> C[FastAPI backend]
  C --> D[Authentication + authorization]
  C --> E[Farm & profile service]
  C --> F[Data ingestion service]
  C --> G[Recommendation orchestrator]
  F --> H[(PostgreSQL / Supabase)]
  E --> H
  G --> I[Agronomic suitability rules]
  G --> J[Seasonal water budget]
  G --> K[Yield estimation]
  G --> L[Harvest-window market forecast]
  G --> M[Cost, profit & risk engine]
  I --> N[Explainable ranked recommendations]
  J --> N
  K --> N
  L --> N
  M --> N
  N --> H
  H --> O[Audit, monitoring & feedback]
  P[IMD / KSNDMC / DES / AGMARKNET / Soil Lab / Satellite] --> F
```

### Layer responsibilities

| Layer | Responsibility | Must not do |
|---|---|---|
| React frontend | Capture farm details, show results and explanations | Hold secret API keys or make authoritative calculations |
| FastAPI | Authentication checks, validation, orchestration and APIs | Trust unvalidated client inputs |
| PostgreSQL/Supabase | Store normalized records, provenance and history | Treat missing values as zero |
| Ingestion | Import source files/APIs, validate, log and version imports | Claim an import succeeded when it failed |
| Agronomic rules | Filter/rank crops using sourced requirements | Invent universal thresholds |
| Water budget | Estimate seasonal crop water demand and available supply | Treat district rainfall as farm-level water |
| Yield/price models | Estimate outcomes when training data is adequate | Present unsupported estimates as facts |
| Profit/risk | Calculate scenarios from explicit assumptions | Guarantee profit |
| Monitoring | Track data/model versions, feedback and drift | Retrain automatically on unverified feedback |

## 3. Core data domains

### A. Administrative geography
- Districts, taluks, hoblis/villages and agro-climatic zones.
- Administrative names and codes must come from an official, dated reference.
- Preserve historical names/boundaries if the administrative structure changes.
- A farm may be linked to a village and taluk, but a village-level climate average must not be presented as a farm measurement.

### B. Farmer, farm and consent
- Keep farmer identity/contact details separate from farm/agronomic data.
- Use an internal UUID as the primary identifier.
- Store only necessary contact details.
- Record consent purpose, notice version, timestamp, status and withdrawal.
- Do not store Aadhaar numbers, bank credentials or identity-document images in the agricultural database unless there is a separately justified, legally reviewed requirement.

### C. Soil and water
- Soil observations are tied to a sample date, sample depth, laboratory, method, unit and report.
- Do not merge results from different depths/methods without a documented conversion.
- Water sources are farm-specific; groundwater assessment category is a taluk/assessment-unit observation and is not a farm borewell test.
- Record irrigation source, reliability and available seasonal quantity separately.

### D. Weather and satellite
- Weather records retain station/grid identifier, coordinates or grid cell, observation period, source and units.
- Store source resolution: station, grid, taluk aggregate or farm estimate.
- Satellite observations retain platform, sensor, acquisition date, cloud percentage, processing level and spatial resolution.
- Vegetation indices are observations/features, not direct proof of crop identity or yield.

### E. Crop knowledge
- Crop and variety catalogues are separate.
- Crop requirements are source-specific and season/variety-specific where evidence allows.
- Every suitability rule stores source, effective date, geographic applicability, units, threshold and reviewer status.
- A rule cannot become active until reviewed and approved.

### F. Production, market and economics
- Historical cultivation and harvest outcomes must be farmer/farm/season-specific where collected.
- Market records retain market, commodity, date, min/max/modal price, arrivals and source units.
- Market price is not automatically farm-gate price. Record transport, commission, handling and quality deductions separately.
- Costs record amount, unit basis, crop, season, date and evidence type (farmer receipt, survey, published estimate, etc.).

### G. Recommendations and model governance
- Store each recommendation run, input snapshot, rule-set version, model version and timestamp.
- Store each candidate crop's suitability, water status, yield estimate, price estimate, cost estimate, profit range, risk and explanation.
- Keep observed, estimated and predicted values distinct.
- Preserve historical recommendations so the system can explain what it recommended at the time.

## 4. Recommendation workflow

1. Validate farmer consent and user access.
2. Validate farm location, area, season and required inputs.
3. Check input data quality and freshness.
4. Load applicable crop/variety requirements and their source references.
5. Apply critical exclusion rules (for example, season mismatch or water requirement exceeding verified supply).
6. Calculate suitability dimensions and list missing evidence.
7. Estimate crop water demand using a documented method where required inputs exist (for example, ETo × Kc with effective rainfall and soil-water assumptions).
8. Estimate yield only if a validated model or defensible local evidence exists; otherwise return “not estimated”.
9. Forecast harvest-window price only if market history and a validated backtest support it; otherwise show historical reference prices with clear dates.
10. Calculate cost and net return only from explicit, dated cost assumptions.
11. Rank eligible crops with transparent weights and uncertainty.
12. Return up to three recommendations only if sufficient evidence exists. Otherwise return a “not enough evidence” outcome and explain what data is missing.
13. Save the run, candidate explanations and source references.
14. Collect actual sowing, input, harvest, yield and sale outcomes with consent.

## 5. Suggested API boundaries

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/farms` | Create/update farm profile |
| GET | `/api/v1/farms/{farm_id}` | Retrieve farm details after authorization |
| POST | `/api/v1/farms/{farm_id}/soil-samples` | Record a soil test |
| GET | `/api/v1/farms/{farm_id}/soil-samples` | Retrieve soil history |
| POST | `/api/v1/farms/{farm_id}/water-sources` | Record irrigation/water source |
| POST | `/api/v1/recommendations` | Request recommendation |
| GET | `/api/v1/recommendations/{run_id}` | Retrieve recommendation and explanation |
| POST | `/api/v1/recommendations/{run_id}/feedback` | Record feedback |
| POST | `/api/v1/harvest-outcomes` | Record actual harvest outcome |
| GET | `/api/v1/markets/prices` | Retrieve dated market price observations |
| GET | `/api/v1/reference/taluks` | Retrieve verified taluk reference list |

These are design suggestions, not implemented endpoints.

## 6. Initial database entities

- `districts`, `taluks`, `villages`, `agro_climatic_zones`
- `farmers`, `farms`, `farmer_consents`
- `data_sources`, `data_import_batches`
- `soil_samples`, `soil_measurements`
- `weather_observations`, `groundwater_assessments`, `farm_water_sources`
- `satellite_observations`
- `crops`, `crop_varieties`, `crop_requirements`, `suitability_rules`
- `cultivation_records`, `yield_observations`
- `markets`, `market_price_observations`
- `cost_categories`, `cultivation_costs`
- `model_versions`, `recommendation_runs`, `recommendation_items`
- `farmer_feedback`, `harvest_outcomes`

See `02_schema.sql` for the starter SQL and `04_data_dictionary.csv` for field descriptions.

## 7. Data provenance and quality rules

Every imported observation should be traceable to:
- source organization and dataset name;
- source URL or file reference;
- retrieval/import timestamp;
- source publication/observation date;
- geographic resolution;
- measurement unit;
- processing/transformation version;
- import batch ID;
- quality status and reviewer notes.

Suggested quality states: `unverified`, `valid`, `suspect`, `rejected`, `corrected`. Do not overwrite original raw values when correcting data; retain the raw import and store normalized values separately.

## 8. Privacy and security design

This is a design baseline, not legal advice. Obtain qualified legal review before production.

- Collect only data necessary for the stated agricultural service.
- Provide a clear notice describing purposes, categories of data, sharing, retention and user rights.
- Capture consent where required and retain evidence of the notice/consent version.
- Make withdrawal and correction workflows possible.
- Use role-based access: farmer, extension officer, agronomist/reviewer, data administrator and system administrator.
- Enforce authorization in the backend and database; hiding a UI element is not security.
- Enable Row Level Security (RLS) for user-linked data before exposing Supabase tables to clients.
- Farmers should access only their own farms and records unless explicit, scoped sharing is recorded.
- Extension officers should access only assigned farms and only for authorized purposes.
- Encrypt traffic (TLS), restrict database credentials, rotate secrets and keep secrets server-side.
- Avoid storing Aadhaar, bank account details, passwords, identity-document images or unrelated sensitive data.
- Define retention and deletion rules; keep only legally/operationally necessary audit records.
- Log access to sensitive records without logging unnecessary personal data.
- Maintain backups and test restoration.
- Review the Digital Personal Data Protection Act and applicable commencement rules with a qualified professional before launch. Do not rely on a single date summary as a substitute for checking the notified rules and commencement notifications.

### Supabase implementation note
The SQL creates tables but intentionally does not apply blanket RLS policies. Correct policies depend on whether users are farmers, staff or administrators and how assignments/sharing work. Before production:
1. Enable RLS on all user-linked tables.
2. Add policies using `auth.uid()` and verified ownership/assignment relationships.
3. Test cross-user access with at least two test accounts.
4. Keep service-role credentials only on trusted server environments.

## 9. Reference data loading strategy

Do not hard-code the reported taluk list, groundwater categories, rainfall normals or crop area figures as unquestioned facts.

Load reference data only after checking:
- official source and document title;
- assessment/publication year;
- geographic unit;
- unit and definition;
- conflicting values;
- reviewer and verification date.

The database supports this through `data_sources`, `data_import_batches` and dated observation tables.

## 10. Implementation sequence

1. Review the SQL in a separate development database.
2. Create administrative reference tables and load verified district/taluk/zone records.
3. Add data-source registry and import-batch tracking.
4. Add farmer/farm/consent tables and test ownership/security.
5. Add soil, weather, water and satellite observations.
6. Add crop catalogue and reviewed agronomic requirements.
7. Add cultivation, yield, market and cost records.
8. Add recommendation run/item history.
9. Implement API services and unit tests.
10. Connect the frontend only after backend authorization tests pass.

## 11. Acceptance criteria for this architecture stage

- All tables have primary keys and required relationships.
- Measurements have explicit units.
- Observations retain source, date and spatial resolution.
- Missing values are not silently converted to zero.
- Historical records are appendable/time-stamped.
- Recommendations preserve rule/model versions and explanations.
- Farmer data has a consent and access-control design.
- The schema can represent all ten Tumakuru taluks without assuming all data is available.
- No fake records are included.
- SQL has been tested in a development database before being called deployable.

**Current status:** Architecture drafted. Database deployment, data imports, RLS policies, API implementation and tests remain pending.
