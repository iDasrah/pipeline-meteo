import requests
import psycopg
import os
from dotenv import load_dotenv

load_dotenv()

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 48.584614,
    "longitude": 7.750713,
    "hourly": "temperature_2m,apparent_temperature,cloud_cover,wind_speed_10m,"
              "precipitation",
    "timezone": "UTC",
}

res = requests.get(url, params=params, timeout=10)
res.raise_for_status()
measures = res.json()["hourly"]
rows = zip(
    measures["time"],
    measures["temperature_2m"],
    measures["apparent_temperature"],
    measures["cloud_cover"],
    measures["wind_speed_10m"],
    measures["precipitation"],
    strict=True
)

with psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
) as conn:
    with conn.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO meteo_raw (observed_at, temperature, apparent_temperature, cloud_cover, wind_speed, precipitation)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (observed_at) DO NOTHING
            """,
            rows,
        )

        print(f"OK : {cursor.rowcount} rows inserted")