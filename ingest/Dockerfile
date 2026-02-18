FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml /app/
RUN pip install --no-cache-dir -U pip && pip install --no-cache-dir .

COPY src/ /app/src/
ENV PYTHONPATH=/app/src

ENTRYPOINT ["python", "-m", "ingest.cli"]
