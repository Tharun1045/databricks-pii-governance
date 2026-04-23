# Databricks notebook source
# This notebook creates analyst-friendly gold tables from the silver customer data.

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load shared helpers for reading and writing curated tables.

# COMMAND ----------

# Import aggregation helpers for the gold summary.
from pyspark.sql import functions as F

# COMMAND ----------

# Read the silver table that already contains cleaned and standardized records.
silver_customers = read_table("silver_customers")

# COMMAND ----------

# Build a safe summary table that avoids raw PII and focuses on useful reporting dimensions.
gold_customer_summary = (
    silver_customers.groupBy("country", "city", "pii_email_domain")
    .agg(
        F.countDistinct("customer_id").alias("customer_count"),
        F.countDistinct("company_name").alias("distinct_company_count"),
        F.sum(F.when(F.col("record_quality_status") == "valid", 1).otherwise(0)).alias("valid_record_count"),
    )
    .orderBy(F.desc("customer_count"))
)

# COMMAND ----------

# Persist the gold summary as the preferred analyst-facing dataset.
overwrite_table(gold_customer_summary, "gold_customer_summary")

# COMMAND ----------

# Preview the gold table to confirm the final reporting layer.
display_table("gold_customer_summary")
