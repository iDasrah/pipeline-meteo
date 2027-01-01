import requests
import psycopg
import os
from dotenv import load_dotenv

load_dotenv()

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 48.584614,
    "longitude": 7.750713,
    "current": "temperature_2m",
}

res = requests.get(url, params=params, timeout=10)
res.raise_for_status()
measure = res.json()["current"]

with psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", 5432),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
) as conn:
    conn.execute(
        """
        insert into meteo_raw (observed_at, temperature)
        values (%s, %s) on conflict (observed_at) do nothing
        """,
        (measure["time"], measure["temperature_2m"]),
    )

print(f"OK : {measure['time']} -> {measure['temperature_2m']} °C")
