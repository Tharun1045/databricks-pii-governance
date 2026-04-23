# Databricks notebook source
# This notebook applies governance rules for PII masking using Python and spark.sql.

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load shared helpers so the masking logic can execute SQL consistently.
# These helpers also load the shared project configuration for catalog and schema values.

# COMMAND ----------

# Governance goal:
# We want the `silver_customers` table to remain usable for analysis,
# but direct identifiers should not be visible to most users.
# Databricks column masks solve this by changing what users see at query time.
#
# In this demo:
# - users in `compliance_team` can see the original value
# - everyone else sees `MASKED`
#
# This first function protects the email column.
run_sql(
    f"""
    CREATE OR REPLACE FUNCTION {catalog}.{schema}.mask_email(value STRING)
    RETURN CASE
      WHEN is_account_group_member('compliance_team') THEN value
      WHEN value IS NULL THEN NULL
      ELSE 'MASKED'
    END
    """
)

# COMMAND ----------

# Apply the same rule to phone numbers.
# This keeps contact information hidden from non-approved users while still
# allowing a tightly controlled group to investigate real values when needed.
run_sql(
    f"""
    CREATE OR REPLACE FUNCTION {catalog}.{schema}.mask_phone(value STRING)
    RETURN CASE
      WHEN is_account_group_member('compliance_team') THEN value
      WHEN value IS NULL THEN NULL
      ELSE 'MASKED'
    END
    """
)

# COMMAND ----------

# Apply the same pattern to names because full names are also direct identifiers.
# Keeping the policy consistent across identifier columns makes the masking
# easier to explain, test, and extend later.
run_sql(
    f"""
    CREATE OR REPLACE FUNCTION {catalog}.{schema}.mask_name(value STRING)
    RETURN CASE
      WHEN is_account_group_member('compliance_team') THEN value
      WHEN value IS NULL THEN NULL
      ELSE 'MASKED'
    END
    """
)

# COMMAND ----------

# Attach the masking functions to the sensitive columns in `silver_customers`.
# After this step:
# - approved users query the same table and see raw values
# - non-approved users query the same table and see `MASKED`
# The table itself is still accessible, but the protected columns are governed at read time.
run_sql(f"ALTER TABLE {catalog}.{schema}.silver_customers ALTER COLUMN email SET MASK {catalog}.{schema}.mask_email")
run_sql(f"ALTER TABLE {catalog}.{schema}.silver_customers ALTER COLUMN phone_number SET MASK {catalog}.{schema}.mask_phone")
run_sql(f"ALTER TABLE {catalog}.{schema}.silver_customers ALTER COLUMN full_name SET MASK {catalog}.{schema}.mask_name")

# COMMAND ----------

# Show the objects in the target schema after the policy changes are applied.
# This is a lightweight confirmation that the notebook ran against the intended schema.
spark.sql(f"SHOW TABLES IN {catalog}.{schema}").show(truncate=False)

# COMMAND ----------

# Final note:
# This notebook demonstrates query-time protection, not encryption or full table denial.
# In a larger production setup, teams often combine this with ABAC, governed tags,
# narrower raw/silver access, and audit logging.
print("Masking functions created and applied to silver_customers.")
