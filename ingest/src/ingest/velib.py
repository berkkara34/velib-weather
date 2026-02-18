from __future__ import annotations
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

GBFS_ROOT = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/gbfs.json"

@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=20))
def get_json(url: str) -> dict:
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r.json()

def get_feed_urls() -> dict[str, str]:
    root = get_json(GBFS_ROOT)
    feeds = root["data"]["en"]["feeds"]
    return {f["name"]: f["url"] for f in feeds}

def fetch_station_information() -> dict:
    urls = get_feed_urls()
    return get_json(urls["station_information"])

def fetch_station_status() -> dict:
    urls = get_feed_urls()
    return get_json(urls["station_status"])
