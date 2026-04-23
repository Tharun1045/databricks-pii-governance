# Databricks notebook source
# This notebook standardizes the bronze customer data into a silver table.

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load shared helpers for reading and writing managed tables.

# COMMAND ----------

# Import Spark functions used for quality checks and standardization.
from pyspark.sql import functions as F

# COMMAND ----------

# Read the raw bronze table as the starting point for silver transformations.
bronze_customers = read_table("bronze_customers")

# COMMAND ----------

# Deduplicate and standardize customer records while adding lightweight quality flags.
silver_customers = (
    bronze_customers.dropDuplicates(["customer_id"])
    .filter(F.col("customer_id").isNotNull())
    .filter(F.col("email").isNotNull())
    .withColumn("order_amount", F.coalesce(F.col("order_amount"), F.lit(0.0)))
    .withColumn("created_at", F.to_date("created_at"))
    .withColumn("pii_email_domain", F.split(F.col("email"), "@").getItem(1))
    .withColumn(
        "record_quality_status",
        F.when(F.col("email").contains("@"), F.lit("valid")).otherwise(F.lit("invalid")),
    )
)

# COMMAND ----------

# Persist the cleaned silver dataset for downstream analytics and governance.
overwrite_table(silver_customers, "silver_customers")

# COMMAND ----------

# Preview the silver table to validate the cleaned output and PII columns.
display_table("silver_customers")
