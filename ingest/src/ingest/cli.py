from __future__ import annotations
import argparse
from google.cloud import bigquery

from ingest.utils import utc_now_iso, parse_date
from ingest.gcs import upload_json
from ingest import velib, weather
from ingest.bq import ensure_table, delete_date_partition, load_rows_json

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True, help="YYYY-MM-DD")
    p.add_argument("--project", required=True)
    p.add_argument("--dataset", required=True)
    p.add_argument("--bucket", required=True)
    args = p.parse_args()

    run_date = str(parse_date(args.date))
    fetched_at = utc_now_iso()

    bq_client = bigquery.Client(project=args.project)

    velib_info = velib.fetch_station_information()
    velib_status = velib.fetch_station_status()
    meteo = weather.fetch_daily_paris(run_date)

    upload_json(args.project, args.bucket, f"source=velib/feed=station_information/date={run_date}/raw.json", velib_info)
    upload_json(args.project, args.bucket, f"source=velib/feed=station_status/date={run_date}/raw.json", velib_status)
    upload_json(args.project, args.bucket, f"source=weather/feed=daily/date={run_date}/raw.json", meteo)

    

    info_schema = [
        bigquery.SchemaField("date", "DATE", mode="REQUIRED"),
        bigquery.SchemaField("fetched_at", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("station_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("name", "STRING"),
        bigquery.SchemaField("lat", "FLOAT"),
        bigquery.SchemaField("lon", "FLOAT"),
        bigquery.SchemaField("capacity", "INTEGER"),
        bigquery.SchemaField("raw_payload", "JSON"),
    ]
    status_schema = [
        bigquery.SchemaField("date", "DATE", mode="REQUIRED"),
        bigquery.SchemaField("fetched_at", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("station_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("last_reported", "TIMESTAMP"),
        bigquery.SchemaField("num_bikes_available", "INTEGER"),
        bigquery.SchemaField("num_docks_available", "INTEGER"),
        bigquery.SchemaField("is_installed", "INTEGER"),
        bigquery.SchemaField("is_renting", "INTEGER"),
        bigquery.SchemaField("is_returning", "INTEGER"),
        bigquery.SchemaField("raw_payload", "JSON"),
    ]
    weather_schema = [
        bigquery.SchemaField("date", "DATE", mode="REQUIRED"),
        bigquery.SchemaField("fetched_at", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("temperature_2m_max", "FLOAT"),
        bigquery.SchemaField("temperature_2m_min", "FLOAT"),
        bigquery.SchemaField("precipitation_sum", "FLOAT"),
        bigquery.SchemaField("rain_sum", "FLOAT"),
        bigquery.SchemaField("snowfall_sum", "FLOAT"),
        bigquery.SchemaField("windspeed_10m_max", "FLOAT"),
        bigquery.SchemaField("raw_payload", "JSON"),
    ]

    t_info = ensure_table(bq_client, args.project, args.dataset, "raw_velib_station_information", info_schema)
    t_status = ensure_table(bq_client, args.project, args.dataset, "raw_velib_station_status", status_schema)
    t_weather = ensure_table(bq_client, args.project, args.dataset, "raw_weather_daily", weather_schema)

    for t in (t_info, t_status, t_weather):
        delete_date_partition(bq_client, t, run_date)

    stations_info = velib_info["data"]["stations"]
    info_rows = [{
        "date": run_date,
        "fetched_at": fetched_at,
        "station_id": s.get("station_id"),
        "name": s.get("name"),
        "lat": s.get("lat"),
        "lon": s.get("lon"),
        "capacity": s.get("capacity"),
        "raw_payload": s,
    } for s in stations_info]

    stations_status = velib_status["data"]["stations"]
    status_rows = [{
        "date": run_date,
        "fetched_at": fetched_at,
        "station_id": s.get("station_id"),
        "last_reported": s.get("last_reported"),
        "num_bikes_available": s.get("num_bikes_available"),
        "num_docks_available": s.get("num_docks_available"),
        "is_installed": s.get("is_installed"),
        "is_renting": s.get("is_renting"),
        "is_returning": s.get("is_returning"),
        "raw_payload": s,
    } for s in stations_status]

    daily = meteo.get("daily", {})
    weather_row = {
        "date": run_date,
        "fetched_at": fetched_at,
        "temperature_2m_max": (daily.get("temperature_2m_max") or [None])[0],
        "temperature_2m_min": (daily.get("temperature_2m_min") or [None])[0],
        "precipitation_sum": (daily.get("precipitation_sum") or [None])[0],
        "rain_sum": (daily.get("rain_sum") or [None])[0],
        "snowfall_sum": (daily.get("snowfall_sum") or [None])[0],
        "windspeed_10m_max": (daily.get("windspeed_10m_max") or [None])[0],
        "raw_payload": meteo,
    }

    load_rows_json(bq_client, t_info, info_rows)
    load_rows_json(bq_client, t_status, status_rows)
    load_rows_json(bq_client, t_weather, [weather_row])

    print(f"OK: loaded {len(info_rows)} station_information rows")
    print(f"OK: loaded {len(status_rows)} station_status rows")
    print("OK: loaded 1 weather_daily row")

if __name__ == "__main__":
    main()
