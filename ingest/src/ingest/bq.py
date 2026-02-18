from __future__ import annotations
from typing import Iterable
from google.cloud import bigquery

def ensure_table(
    client: bigquery.Client,
    project_id: str,
    dataset: str,
    table: str,
    schema: list[bigquery.SchemaField],
    partition_field: str = "date",
) -> str:
    table_id = f"{project_id}.{dataset}.{table}"
    try:
        client.get_table(table_id)
        return table_id
    except Exception:
        pass

    ds_ref = bigquery.Dataset(f"{project_id}.{dataset}")
    client.get_dataset(ds_ref)

    t = bigquery.Table(table_id, schema=schema)
    t.time_partitioning = bigquery.TimePartitioning(
        type_=bigquery.TimePartitioningType.DAY,
        field=partition_field,
    )
    client.create_table(t)
    return table_id

def delete_date_partition(client: bigquery.Client, table_id: str, run_date: str) -> None:
    q = f"DELETE FROM `{table_id}` WHERE date = @run_date"
    job_config = bigquery.QueryJobConfig(
        query_parameters=[bigquery.ScalarQueryParameter("run_date", "DATE", run_date)]
    )
    client.query(q, job_config=job_config).result()

def load_rows_json(client: bigquery.Client, table_id: str, rows: Iterable[dict]) -> None:
    job = client.load_table_from_json(
        list(rows),
        destination=table_id,
        job_config=bigquery.LoadJobConfig(
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
        ),
    )
    job.result()
