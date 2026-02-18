from __future__ import annotations
import json
from google.cloud import storage

def upload_json(project_id: str, bucket_name: str, object_name: str, payload: dict) -> str:
    client = storage.Client(project=project_id)
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(object_name)
    blob.upload_from_string(
        data=json.dumps(payload, ensure_ascii=False),
        content_type="application/json",
    )
    return f"gs://{bucket_name}/{object_name}"
