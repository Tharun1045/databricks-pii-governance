# Databricks notebook source
# This notebook reads raw JSON files from the Unity Catalog Volume and lands them in bronze Delta tables.

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load shared helpers for table creation and display.

# COMMAND ----------

# Import Spark SQL functions used to flatten and annotate the raw JSON records.
from pyspark.sql import functions as F

# COMMAND ----------

# Point the bronze load to the raw files created by the ingestion notebook.
raw_input_path = f"{raw_base_path}/users_api/*/*.json"

# COMMAND ----------

# Read the raw JSON and attach ingestion metadata for lineage and auditability.
raw_api_df = (
    spark.read.option("multiline", True).json(raw_input_path)
    .withColumn("ingestion_ts", F.current_timestamp())
    .withColumn("source_file", F.col("_metadata.file_path"))
    .withColumn("source_system", F.lit("jsonplaceholder_users_api"))
)

# COMMAND ----------

# Flatten the nested API response into a customer-style bronze schema.
bronze_customers_df = (
    raw_api_df.select(
        F.col("id").cast("string").alias("customer_id"),
        F.col("name").alias("full_name"),
        F.col("email"),
        F.col("phone").alias("phone_number"),
        F.concat_ws(
            ", ",
            F.col("address.street"),
            F.col("address.suite"),
            F.col("address.city"),
            F.col("address.zipcode"),
        ).alias("address"),
        F.col("address.city").alias("city"),
        F.lit("USA").alias("country"),
        F.lit(None).cast("double").alias("order_amount"),
        F.current_date().alias("created_at"),
        F.col("ingestion_ts"),
        F.col("source_file"),
        F.col("source_system"),
        F.col("company.name").alias("company_name"),
        F.col("website"),
    )
)

# COMMAND ----------

# Persist the bronze dataset as a Delta table, replacing the schema if it changed.
overwrite_table(bronze_customers_df, "bronze_customers")

# COMMAND ----------

# Preview the bronze table to confirm the raw-to-bronze load worked.
display_table("bronze_customers")
