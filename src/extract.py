import argparse
import logging
import os
import time

import psycopg
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

API_URL = "https://api.open-meteo.com/v1/forecast"
LATITUDE = 48.584614
LONGITUDE = 7.750713
HOURLY_FIELDS = (
    "temperature_2m,apparent_temperature,cloud_cover,wind_speed_10m,precipitation"
)

INSERT_QUERY = """
    INSERT INTO meteo_raw (
        observed_at,
        temperature,
        apparent_temperature,
        cloud_cover,
        wind_speed,
        precipitation
    )
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (observed_at) DO NOTHING
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="Meteo Extract",
        description="Extract hourly weather data from Open-Meteo API",
    )
    parser.add_argument("--past-days", type=int, default=2)
    args = parser.parse_args()

    if args.past_days < 1:
        parser.error("--past-days must be at least 1")

    return args


def build_params(past_days: int) -> dict:
    return {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": HOURLY_FIELDS,
        "forecast_days": 0,
        "past_days": past_days,
        "timezone": "UTC",
    }


def fetch_meteo(params: dict, max_retries: int = 3) -> dict:
    logger.info("Requesting data from %s (past_days=%s)", API_URL, params["past_days"])

    for attempt in range(1, max_retries + 1):
        try:
            res = requests.get(API_URL, params=params, timeout=10)
            res.raise_for_status()
            return res.json()
        except requests.RequestException as exc:
            if attempt == max_retries:
                logger.error("Failed after %d attempts: %s", max_retries, exc)
                raise

            wait = 2 ** attempt
            logger.warning("Attempt %d failed (%s). Retrying in %ds...", attempt, exc, wait)
            time.sleep(wait)


def parse_hourly_rows(payload: dict) -> list[tuple]:
    measures = payload["hourly"]
    return list(
        zip(
            measures["time"],
            measures["temperature_2m"],
            measures["apparent_temperature"],
            measures["cloud_cover"],
            measures["wind_speed_10m"],
            measures["precipitation"],
            strict=True,
        )
    )


def get_connection() -> psycopg.Connection:
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def load_rows(rows: list[tuple]) -> int:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.executemany(INSERT_QUERY, rows)
            return cursor.rowcount


def main(past_days: int = 2) -> None:
    params = build_params(past_days)
    payload = fetch_meteo(params)
    rows = parse_hourly_rows(payload)
    logger.info("Fetched %d rows", len(rows))

    inserted = load_rows(rows)
    logger.info("Inserted %d rows", inserted)


if __name__ == "__main__":
    args = parse_args()
    main(past_days=args.past_days)
