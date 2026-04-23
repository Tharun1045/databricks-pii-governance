# Databricks notebook source
# Shared helper functions for the Databricks-only pipeline.

# COMMAND ----------

%run ../config/project_config

# COMMAND ----------

# Load the central project configuration so all notebooks use the same environment settings.

# COMMAND ----------

# Shared imports used by the helper functions below.
from pyspark.sql import DataFrame

# COMMAND ----------

# Build reusable helpers so each notebook can create, read, and overwrite tables consistently.
def fully_qualified_table(table_name: str) -> str:
    return f"{catalog}.{schema}.{table_name}"


def create_schema_if_missing() -> None:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")


def create_volume_if_missing(volume_name: str) -> None:
    spark.sql(
        f"CREATE VOLUME IF NOT EXISTS {catalog}.{schema}.{volume_name}"
    )


def overwrite_table(df: DataFrame, table_name: str) -> None:
    target = fully_qualified_table(table_name)
    (
        df.write.mode("overwrite")
        .option("overwriteSchema", "true")
        .format("delta")
        .saveAsTable(target)
    )
    print(f"Overwrote table: {target}")


def append_table(df: DataFrame, table_name: str) -> None:
    target = fully_qualified_table(table_name)
    df.write.mode("append").format("delta").saveAsTable(target)
    print(f"Appended to table: {target}")


def read_table(table_name: str) -> DataFrame:
    return spark.table(fully_qualified_table(table_name))


def run_sql(statement: str) -> None:
    spark.sql(statement)


def display_table(table_name: str) -> None:
    display(read_table(table_name))
