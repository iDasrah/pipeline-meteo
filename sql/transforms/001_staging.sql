CREATE
OR REPLACE VIEW staging.stg_meteo_hourly AS
SELECT observed_at,
       observed_at::date AS observed_date, temperature AS temperature_c,
       apparent_temperature               AS apparent_temperature_c,
       cloud_cover,
       wind_speed                         AS wind_speed_kmh,
       precipitation                      AS precipitation_mm,
       COALESCE(precipitation > 0, false) AS is_rainy,
       COALESCE(
               temperature BETWEEN -50 AND 55
                   AND apparent_temperature BETWEEN -60 AND 65
                   AND cloud_cover BETWEEN 0 AND 100
                   AND wind_speed BETWEEN 0 AND 250
                   AND precipitation >= 0,
               false
       )                                  AS is_valid
FROM public.meteo_raw;
