CREATE
OR REPLACE VIEW mart.meteo_daily AS
WITH daily_stats AS (
    SELECT
        observed_date,
        COUNT(*) AS valid_hours_count,
        MIN(temperature_c) AS temp_min_c,
        MAX(temperature_c) AS temp_max_c,
        ROUND(AVG(temperature_c), 1) AS temp_avg_c,
        ROUND(AVG(apparent_temperature_c), 1) AS apparent_temp_avg_c,
        SUM(precipitation_mm) AS total_precipitation_mm,
        COUNT(*) FILTER (WHERE is_rainy) AS rainy_hours,
        MAX(wind_speed_kmh) AS max_wind_speed_kmh,
        ROUND(AVG(cloud_cover), 0) AS avg_cloud_cover
    FROM staging.stg_meteo_hourly
    WHERE is_valid
    GROUP BY observed_date
)
SELECT observed_date,
       valid_hours_count,
       temp_min_c,
       temp_max_c,
       temp_avg_c,
       apparent_temp_avg_c,
       temp_avg_c - LAG(temp_avg_c) OVER (ORDER BY observed_date) AS temp_diff_prev_day_c, total_precipitation_mm,
       rainy_hours,
       max_wind_speed_kmh,
       avg_cloud_cover
FROM daily_stats;
