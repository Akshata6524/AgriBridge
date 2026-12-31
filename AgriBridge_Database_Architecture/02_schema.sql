-- 02 — AgriBridge PostgreSQL / Supabase starter schema
-- Architecture only. Review and test in a separate development database.
-- No real farmer or agricultural records are inserted.

create extension if not exists pgcrypto;

-- ---------- Reference geography ----------
create table if not exists districts (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  state_name text not null default 'Karnataka',
  country_name text not null default 'India',
  official_code text,
  source_id uuid,
  valid_from date,
  valid_to date,
  created_at timestamptz not null default now(),
  unique(name, state_name, country_name)
);

create table if not exists agro_climatic_zones (
  id uuid primary key default gen_random_uuid(),
  zone_name text not null unique,
  zone_code text,
  description text,
  classification_source_id uuid,
  valid_from date,
  valid_to date
);

create table if not exists taluks (
  id uuid primary key default gen_random_uuid(),
  district_id uuid not null references districts(id),
  name text not null,
  official_code text,
  agro_climatic_zone_id uuid references agro_climatic_zones(id),
  source_id uuid,
  valid_from date,
  valid_to date,
  unique(district_id, name)
);

create table if not exists villages (
  id uuid primary key default gen_random_uuid(),
  taluk_id uuid not null references taluks(id),
  village_name text not null,
  village_code text,
  hobli_name text,
  latitude double precision,
  longitude double precision,
  source_id uuid,
  valid_from date,
  valid_to date,
  unique(taluk_id, village_name)
);

-- ---------- Data provenance ----------
create table if not exists data_sources (
  id uuid primary key default gen_random_uuid(),
  organization text not null,
  dataset_name text not null,
  source_url text,
  license_or_terms text,
  geographic_resolution text,
  temporal_coverage text,
  retrieval_method text,
  verification_status text not null default 'unverified'
    check (verification_status in ('unverified','documented','download_tested','verified','restricted','unavailable')),
  last_verified_at timestamptz,
  notes text,
  created_at timestamptz not null default now()
);

create table if not exists data_import_batches (
  id uuid primary key default gen_random_uuid(),
  source_id uuid references data_sources(id),
  file_name text,
  file_checksum text,
  imported_at timestamptz not null default now(),
  observation_period_start date,
  observation_period_end date,
  geographic_resolution text,
  row_count bigint,
  status text not null default 'started'
    check (status in ('started','succeeded','partially_succeeded','failed','rejected')),
  validation_summary jsonb not null default '{}'::jsonb,
  error_summary text,
  imported_by uuid,
  notes text
);

-- Add provenance FKs after source registry exists.
alter table districts
  add constraint districts_source_fk foreign key (source_id) references data_sources(id);
alter table agro_climatic_zones
  add constraint zones_source_fk foreign key (classification_source_id) references data_sources(id);
alter table taluks
  add constraint taluks_source_fk foreign key (source_id) references data_sources(id);
alter table villages
  add constraint villages_source_fk foreign key (source_id) references data_sources(id);

-- ---------- Farmer, farm and consent ----------
create table if not exists farmers (
  id uuid primary key default gen_random_uuid(),
  auth_user_id uuid unique,
  display_name text,
  preferred_language text,
  phone_number text,
  contact_verified boolean not null default false,
  account_status text not null default 'active'
    check (account_status in ('active','disabled','deletion_requested','deleted')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists farmer_consents (
  id uuid primary key default gen_random_uuid(),
  farmer_id uuid not null references farmers(id),
  purpose_code text not null,
  notice_version text not null,
  consent_status text not null
    check (consent_status in ('granted','withdrawn','not_required','pending')),
  captured_at timestamptz,
  withdrawn_at timestamptz,
  capture_method text,
  evidence_reference text,
  created_at timestamptz not null default now()
);

create table if not exists farms (
  id uuid primary key default gen_random_uuid(),
  farmer_id uuid not null references farmers(id),
  village_id uuid references villages(id),
  farm_name text,
  area_ha numeric(12,4) not null check (area_ha > 0),
  latitude double precision,
  longitude double precision,
  boundary_geojson jsonb,
  soil_type_farmer_reported text,
  irrigation_status text
    check (irrigation_status in ('rainfed','partially_irrigated','irrigated','unknown')),
  farm_elevation_m numeric(8,2),
  location_accuracy_m numeric(10,2),
  active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists farms_farmer_idx on farms(farmer_id);
create index if not exists farms_village_idx on farms(village_id);

-- Optional PostGIS enhancement (run separately after enabling PostGIS):
-- alter table farms add column boundary geometry(MultiPolygon, 4326);
-- create index farms_boundary_gix on farms using gist(boundary);

-- ---------- Soil observations ----------
create table if not exists soil_samples (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id),
  sample_code text,
  sampled_on date not null,
  depth_top_cm numeric(8,2),
  depth_bottom_cm numeric(8,2),
  laboratory_name text,
  laboratory_report_reference text,
  test_method text,
  source_id uuid references data_sources(id),
  import_batch_id uuid references data_import_batches(id),
  quality_status text not null default 'unverified'
    check (quality_status in ('unverified','valid','suspect','rejected','corrected')),
  notes text,
  created_at timestamptz not null default now(),
  check (depth_top_cm is null or depth_top_cm >= 0),
  check (depth_bottom_cm is null or depth_bottom_cm > coalesce(depth_top_cm,0))
);

create table if not exists soil_measurements (
  id uuid primary key default gen_random_uuid(),
  soil_sample_id uuid not null references soil_samples(id) on delete cascade,
  parameter_code text not null,
  value_numeric numeric(18,6),
  value_text text,
  unit text not null,
  method text,
  interpretation text,
  check (value_numeric is not null or value_text is not null)
);

create index if not exists soil_sample_farm_date_idx on soil_samples(farm_id, sampled_on desc);
create index if not exists soil_measurements_parameter_idx on soil_measurements(parameter_code);

-- ---------- Weather, groundwater and farm water ----------
create table if not exists weather_observations (
  id uuid primary key default gen_random_uuid(),
  source_id uuid references data_sources(id),
  import_batch_id uuid references data_import_batches(id),
  taluk_id uuid references taluks(id),
  village_id uuid references villages(id),
  station_code text,
  grid_code text,
  observed_at timestamptz not null,
  period_hours integer,
  variable_code text not null,
  value_numeric numeric(18,6) not null,
  unit text not null,
  spatial_resolution text not null,
  latitude double precision,
  longitude double precision,
  quality_status text not null default 'unverified'
    check (quality_status in ('unverified','valid','suspect','rejected','corrected')),
  created_at timestamptz not null default now()
);

create index if not exists weather_taluk_time_idx on weather_observations(taluk_id, observed_at);
create index if not exists weather_variable_time_idx on weather_observations(variable_code, observed_at);

create table if not exists groundwater_assessments (
  id uuid primary key default gen_random_uuid(),
  taluk_id uuid not null references taluks(id),
  source_id uuid references data_sources(id),
  import_batch_id uuid references data_import_batches(id),
  assessment_year integer not null,
  assessment_unit_name text,
  category text not null
    check (category in ('safe','semi_critical','critical','over_exploited','saline','other','unknown')),
  extraction_stage_percent numeric(8,3),
  published_on date,
  notes text,
  unique(taluk_id, assessment_year, source_id)
);

create table if not exists farm_water_sources (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id),
  source_type text not null
    check (source_type in ('borewell','open_well','canal','tank','rainwater_harvesting','river','purchased','other','unknown')),
  reliability text
    check (reliability in ('year_round','seasonal','intermittent','unreliable','unknown')),
  available_volume_m3_per_season numeric(14,3),
  pumping_capacity_litre_per_min numeric(14,3),
  irrigation_method text,
  last_verified_on date,
  evidence_type text,
  notes text,
  created_at timestamptz not null default now()
);

-- ---------- Satellite observations ----------
create table if not exists satellite_observations (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid references farms(id),
  taluk_id uuid references taluks(id),
  source_id uuid references data_sources(id),
  import_batch_id uuid references data_import_batches(id),
  platform text not null,
  sensor text,
  product_id text,
  acquired_on timestamptz not null,
  processing_level text,
  spatial_resolution_m numeric(8,2),
  cloud_percentage numeric(5,2) check (cloud_percentage between 0 and 100),
  feature_code text not null,
  feature_value numeric(18,8),
  unit text,
  algorithm_version text,
  quality_status text not null default 'unverified'
    check (quality_status in ('unverified','valid','suspect','rejected','corrected')),
  notes text
);

create index if not exists satellite_farm_date_idx on satellite_observations(farm_id, acquired_on desc);

-- ---------- Crop knowledge base ----------
create table if not exists crops (
  id uuid primary key default gen_random_uuid(),
  crop_name text not null unique,
  scientific_name text,
  crop_group text,
  lifecycle_type text
    check (lifecycle_type in ('annual','biennial','perennial','tree_crop','other')),
  active boolean not null default true,
  notes text
);

create table if not exists crop_varieties (
  id uuid primary key default gen_random_uuid(),
  crop_id uuid not null references crops(id),
  variety_name text not null,
  recommended_region text,
  duration_days_min integer,
  duration_days_max integer,
  source_id uuid references data_sources(id),
  evidence_status text not null default 'unverified'
    check (evidence_status in ('unverified','documented','expert_reviewed','approved','retired')),
  notes text,
  unique(crop_id, variety_name),
  check (duration_days_min is null or duration_days_min >= 0),
  check (duration_days_max is null or duration_days_max >= duration_days_min)
);

create table if not exists crop_requirements (
  id uuid primary key default gen_random_uuid(),
  crop_id uuid not null references crops(id),
  variety_id uuid references crop_varieties(id),
  season_code text,
  agro_climatic_zone_id uuid references agro_climatic_zones(id),
  parameter_code text not null,
  min_value numeric(18,6),
  max_value numeric(18,6),
  optimum_min numeric(18,6),
  optimum_max numeric(18,6),
  unit text not null,
  geographic_scope text,
  source_id uuid not null references data_sources(id),
  source_page_or_section text,
  effective_from date,
  effective_to date,
  review_status text not null default 'pending'
    check (review_status in ('pending','reviewed','approved','rejected','superseded')),
  reviewed_by uuid,
  reviewed_at timestamptz,
  notes text,
  check (min_value is null or max_value is null or min_value <= max_value),
  check (optimum_min is null or optimum_max is null or optimum_min <= optimum_max)
);

create table if not exists suitability_rules (
  id uuid primary key default gen_random_uuid(),
  rule_code text not null,
  crop_id uuid not null references crops(id),
  variety_id uuid references crop_varieties(id),
  season_code text,
  agro_climatic_zone_id uuid references agro_climatic_zones(id),
  parameter_code text not null,
  operator text not null
    check (operator in ('<','<=','=','>=','>','between','in','missing_check')),
  threshold_json jsonb not null,
  severity text not null
    check (severity in ('hard_exclusion','major_limitation','moderate_limitation','preference')),
  score_effect numeric(8,3),
  source_id uuid not null references data_sources(id),
  source_page_or_section text,
  rule_version text not null,
  status text not null default 'draft'
    check (status in ('draft','reviewed','active','retired')),
  approved_by uuid,
  approved_at timestamptz,
  created_at timestamptz not null default now(),
  unique(rule_code, rule_version)
);

-- ---------- Cultivation, yield and harvest outcomes ----------
create table if not exists cultivation_records (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id),
  crop_id uuid not null references crops(id),
  variety_id uuid references crop_varieties(id),
  season_code text not null,
  sowing_date date,
  planting_area_ha numeric(12,4) check (planting_area_ha is null or planting_area_ha > 0),
  harvest_start_date date,
  harvest_end_date date,
  irrigation_status text,
  practices_json jsonb not null default '{}'::jsonb,
  record_evidence text,
  created_at timestamptz not null default now()
);

create table if not exists yield_observations (
  id uuid primary key default gen_random_uuid(),
  cultivation_record_id uuid not null references cultivation_records(id),
  harvested_on date,
  total_production numeric(16,3) not null check (total_production >= 0),
  production_unit text not null,
  harvested_area_ha numeric(12,4),
  marketable_production numeric(16,3),
  marketable_unit text,
  yield_per_ha numeric(16,4),
  source_type text not null
    check (source_type in ('farmer_reported','verified_receipt','official_statistic','field_measurement','estimated')),
  source_id uuid references data_sources(id),
  import_batch_id uuid references data_import_batches(id),
  quality_status text not null default 'unverified'
    check (quality_status in ('unverified','valid','suspect','rejected','corrected')),
  notes text
);

-- ---------- Markets and prices ----------
create table if not exists markets (
  id uuid primary key default gen_random_uuid(),
  market_name text not null,
  district_name text,
  state_name text not null default 'Karnataka',
  market_code text,
  latitude double precision,
  longitude double precision,
  source_id uuid references data_sources(id),
  unique(market_name, district_name, state_name)
);

create table if not exists market_price_observations (
  id uuid primary key default gen_random_uuid(),
  market_id uuid not null references markets(id),
  crop_id uuid references crops(id),
  commodity_name_source text not null,
  observed_on date not null,
  variety_or_grade text,
  min_price numeric(16,3),
  max_price numeric(16,3),
  modal_price numeric(16,3),
  price_unit text not null,
  arrivals_quantity numeric(18,3),
  arrivals_unit text,
  source_id uuid references data_sources(id),
  import_batch_id uuid references data_import_batches(id),
  price_type text not null default 'wholesale'
    check (price_type in ('wholesale','farm_gate','retail','unknown')),
  quality_status text not null default 'unverified'
    check (quality_status in ('unverified','valid','suspect','rejected','corrected')),
  check (min_price is null or max_price is null or min_price <= max_price)
);

create index if not exists market_prices_crop_date_idx on market_price_observations(crop_id, observed_on);
create index if not exists market_prices_market_date_idx on market_price_observations(market_id, observed_on);

-- ---------- Costs and economics ----------
create table if not exists cost_categories (
  id uuid primary key default gen_random_uuid(),
  category_code text not null unique,
  category_name text not null,
  description text
);

create table if not exists cultivation_costs (
  id uuid primary key default gen_random_uuid(),
  cultivation_record_id uuid references cultivation_records(id),
  farm_id uuid not null references farms(id),
  crop_id uuid not null references crops(id),
  cost_category_id uuid not null references cost_categories(id),
  incurred_on date,
  amount_inr numeric(16,2) not null check (amount_inr >= 0),
  quantity numeric(16,4),
  quantity_unit text,
  cost_basis text not null
    check (cost_basis in ('whole_farm','per_ha','per_acre','per_operation','per_unit_output')),
  evidence_type text not null
    check (evidence_type in ('receipt','farmer_reported','survey','published_estimate','expert_estimate','other')),
  source_id uuid references data_sources(id),
  notes text
);

-- ---------- Model and recommendation governance ----------
create table if not exists model_versions (
  id uuid primary key default gen_random_uuid(),
  component_name text not null,
  version_label text not null,
  model_type text not null
    check (model_type in ('rules','classification','regression','time_series','ranking','calculation_engine')),
  training_data_description text,
  training_period_start date,
  training_period_end date,
  validation_method text,
  metrics_json jsonb not null default '{}'::jsonb,
  artifact_reference text,
  status text not null default 'development'
    check (status in ('development','validated','production','retired')),
  created_at timestamptz not null default now(),
  unique(component_name, version_label)
);

create table if not exists recommendation_runs (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id),
  requested_by uuid,
  requested_at timestamptz not null default now(),
  season_code text not null,
  target_year integer,
  input_snapshot jsonb not null,
  data_quality_summary jsonb not null default '{}'::jsonb,
  rule_version text,
  model_version_id uuid references model_versions(id),
  overall_status text not null default 'completed'
    check (overall_status in ('completed','insufficient_data','failed','review_required')),
  outcome_summary text,
  created_at timestamptz not null default now()
);

create table if not exists recommendation_items (
  id uuid primary key default gen_random_uuid(),
  recommendation_run_id uuid not null references recommendation_runs(id) on delete cascade,
  crop_id uuid not null references crops(id),
  variety_id uuid references crop_varieties(id),
  rank_position integer,
  eligibility_status text not null
    check (eligibility_status in ('eligible','conditional','excluded','insufficient_evidence')),
  suitability_score numeric(8,3),
  water_status text,
  estimated_water_need_m3 numeric(16,3),
  yield_estimate_min numeric(16,3),
  yield_estimate_max numeric(16,3),
  yield_unit text,
  price_estimate_min_inr numeric(16,3),
  price_estimate_max_inr numeric(16,3),
  price_unit text,
  cost_estimate_min_inr numeric(16,2),
  cost_estimate_max_inr numeric(16,2),
  net_return_min_inr numeric(16,2),
  net_return_max_inr numeric(16,2),
  risk_level text,
  confidence_label text,
  explanation_json jsonb not null default '{}'::jsonb,
  missing_data_json jsonb not null default '[]'::jsonb,
  check (rank_position is null or rank_position > 0),
  check (yield_estimate_min is null or yield_estimate_max is null or yield_estimate_min <= yield_estimate_max),
  check (net_return_min_inr is null or net_return_max_inr is null or net_return_min_inr <= net_return_max_inr)
);

create index if not exists recommendation_farm_date_idx on recommendation_runs(farm_id, requested_at desc);

create table if not exists farmer_feedback (
  id uuid primary key default gen_random_uuid(),
  recommendation_run_id uuid not null references recommendation_runs(id),
  farmer_id uuid not null references farmers(id),
  feedback_type text not null,
  rating integer check (rating between 1 and 5),
  comments text,
  created_at timestamptz not null default now()
);

create table if not exists harvest_outcomes (
  id uuid primary key default gen_random_uuid(),
  cultivation_record_id uuid not null references cultivation_records(id),
  farmer_id uuid not null references farmers(id),
  actual_yield numeric(16,3),
  yield_unit text,
  actual_sale_price_inr numeric(16,3),
  sale_price_unit text,
  actual_total_cost_inr numeric(16,2),
  sale_date date,
  buyer_type text,
  evidence_reference text,
  verification_status text not null default 'unverified'
    check (verification_status in ('unverified','farmer_confirmed','document_verified','expert_verified','rejected')),
  notes text,
  created_at timestamptz not null default now()
);

-- ---------- Helpful updated_at trigger ----------
create or replace function set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists farmers_set_updated_at on farmers;
create trigger farmers_set_updated_at before update on farmers
for each row execute function set_updated_at();

drop trigger if exists farms_set_updated_at on farms;
create trigger farms_set_updated_at before update on farms
for each row execute function set_updated_at();

-- ---------- Initial lookup values ----------
insert into cost_categories(category_code, category_name, description) values
 ('SEED', 'Seed or planting material', 'Seed, seedlings, saplings or planting material'),
 ('LAND_PREP', 'Land preparation', 'Ploughing, bed preparation and related work'),
 ('FERTILIZER', 'Fertilizer and nutrients', 'Fertilizers, manure and micronutrients'),
 ('LABOUR', 'Labour', 'Paid labour and hired operations'),
 ('IRRIGATION', 'Irrigation and water', 'Pumping, water purchase and irrigation operations'),
 ('ENERGY', 'Power and fuel', 'Electricity, diesel and fuel'),
 ('CROP_PROTECTION', 'Crop protection', 'Pesticides, fungicides and other protection'),
 ('MACHINERY', 'Machinery and equipment', 'Rental, machinery and equipment'),
 ('HARVEST', 'Harvesting', 'Harvest labour and harvest operations'),
 ('PACKING', 'Packaging and grading', 'Packing, grading and sorting'),
 ('TRANSPORT', 'Transport', 'Transport to market or buyer'),
 ('STORAGE', 'Storage', 'Storage and post-harvest costs'),
 ('OTHER', 'Other', 'Other documented cultivation expenses')
on conflict (category_code) do nothing;

-- No reference geography, farmers, farms, crop thresholds or observations are inserted.
-- Configure RLS policies before exposing tables to clients.
