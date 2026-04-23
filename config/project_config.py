# Databricks notebook source
# Central project configuration shared by all notebooks.

# COMMAND ----------

catalog = "main"
schema = "pii_governance"
volume_name = "raw_landing"

api_url = "https://jsonplaceholder.typicode.com/users"

raw_base_path = f"/Volumes/{catalog}/{schema}/{volume_name}/raw"
bronze_checkpoint_path = f"/Volumes/{catalog}/{schema}/{volume_name}/checkpoints/bronze"

# Update these principal names to match the groups in your Databricks account.
abac_target_principal = "users"
abac_exempt_principal = "compliance_team"
