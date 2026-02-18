from __future__ import annotations
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

ARCHIVE_ENDPOINT = "https://archive-api.open-meteo.com/v1/archive"

@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=20))
def get_json(url: str, params: dict) -> dict:
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def fetch_daily_paris(run_date: str) -> dict:
    params = {
        "latitude": 48.8566,
        "longitude": 2.3522,
        "start_date": run_date,
        "end_date": run_date,
        "daily": ",".join([
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "rain_sum",
            "snowfall_sum",
            "windspeed_10m_max",
        ]),
        "timezone": "Europe/Paris",
    }
    return get_json(ARCHIVE_ENDPOINT, params)
