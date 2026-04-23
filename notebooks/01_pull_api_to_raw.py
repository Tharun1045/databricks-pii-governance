# Databricks notebook source
# This notebook pulls data from a public API and stores raw JSON files in a Unity Catalog Volume.

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load shared table and schema helpers.

# COMMAND ----------

# Import only the libraries needed to call the API and timestamp the raw file.
import json
from datetime import datetime, timezone
from urllib.request import urlopen

# COMMAND ----------

# Define the raw landing path for this ingestion run using the shared configuration.
current_utc = datetime.now(timezone.utc)
run_date = current_utc.strftime("%Y-%m-%d")
run_timestamp = current_utc.strftime("%Y%m%dT%H%M%SZ")
raw_output_dir = f"{raw_base_path}/users_api/run_date={run_date}"
raw_output_file = f"{raw_output_dir}/users_{run_timestamp}.json"

# COMMAND ----------

# Fetch the raw API payload and persist it exactly as received for traceability.
with urlopen(api_url, timeout=30) as response:
    payload = json.loads(response.read().decode("utf-8"))

dbutils.fs.mkdirs(raw_output_dir)
dbutils.fs.put(raw_output_file, json.dumps(payload, indent=2), True)

print(f"Saved {len(payload)} records to {raw_output_file}")

# COMMAND ----------

# List the raw folder so you can confirm the JSON landed in the expected location.
display(dbutils.fs.ls(raw_output_dir))
