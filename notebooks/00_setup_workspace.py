# Databricks notebook source
# This notebook creates the schema and defines shared paths used by the project.

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load the shared helper functions used across the pipeline.

# COMMAND ----------

# Create the schema and raw landing volume before any data is pulled.
create_schema_if_missing()
create_volume_if_missing(volume_name)

# COMMAND ----------

# Print the final paths so you can verify the workspace setup before moving on.
print(f"Catalog: {catalog}")
print(f"Schema: {schema}")
print(f"Volume: {volume_name}")
print(f"Raw base path: {raw_base_path}")
print(f"Bronze checkpoint path: {bronze_checkpoint_path}")
