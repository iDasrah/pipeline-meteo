CREATE TABLE IF NOT EXISTS meteo_raw (
    observed_at TIMESTAMPTZ PRIMARY KEY,
    temperature NUMERIC(4, 1) NOT NULL
);
