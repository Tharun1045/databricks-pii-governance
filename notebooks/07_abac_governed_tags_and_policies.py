# Databricks notebook source
# This notebook upgrades the project from manual table-level masking to a more scalable
# governed-tags-and-ABAC model. It is intended for Unity Catalog workspaces that support:
# - governed tags
# - ABAC policies
# - supported compute for ABAC (for example Runtime 16.4+ or serverless)

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load shared helpers and the central project configuration.

# COMMAND ----------

# Preview the key configuration values used in this enterprise governance step.
print(f"Catalog: {catalog}")
print(f"Schema: {schema}")
print(f"ABAC target principal: {abac_target_principal}")
print(f"ABAC exempt principal: {abac_exempt_principal}")

# COMMAND ----------

# Create one reusable masking UDF for string-based PII columns.
# In the ABAC model, access control is driven by the policy scope and principals,
# so the UDF itself can stay simple and only return a redacted placeholder.
run_sql(
    f"""
    CREATE OR REPLACE FUNCTION {catalog}.{schema}.common_mask_string(value STRING)
    RETURN CASE
      WHEN value IS NULL THEN NULL
      ELSE 'MASKED'
    END
    """
)

# COMMAND ----------

# Remove the direct manual masks from the silver table before applying ABAC policies.
# This avoids multiple-mask conflicts when both direct column masks and ABAC masks
# target the same column.
run_sql(f"ALTER TABLE {catalog}.{schema}.silver_customers ALTER COLUMN email DROP MASK")
run_sql(f"ALTER TABLE {catalog}.{schema}.silver_customers ALTER COLUMN phone_number DROP MASK")
run_sql(f"ALTER TABLE {catalog}.{schema}.silver_customers ALTER COLUMN full_name DROP MASK")

# COMMAND ----------

# Create a governed tag that can be applied consistently across columns and tables.
# This requires account-level privileges in Databricks. If your workspace already has
# a governed tag for PII, adapt the key and allowed values instead of creating a new one.
run_sql(
    """
    CREATE GOVERNED TAG IF NOT EXISTS pii_type
    DESCRIPTION 'PII category used for ABAC masking policies'
    VALUES ('name', 'email', 'phone')
    """
)

# COMMAND ----------

# Apply the governed tag to the sensitive columns in the silver table.
# This is the reusable attribute that the ABAC policy will target.
run_sql(f"SET TAG ON COLUMN {catalog}.{schema}.silver_customers.full_name pii_type = 'name'")
run_sql(f"SET TAG ON COLUMN {catalog}.{schema}.silver_customers.email pii_type = 'email'")
run_sql(f"SET TAG ON COLUMN {catalog}.{schema}.silver_customers.phone_number pii_type = 'phone'")

# COMMAND ----------

# Inspect available governed tags so you can confirm the tag exists and is visible.
spark.sql("SHOW GOVERNED TAGS").show(truncate=False)

# COMMAND ----------

# If your workspace has Unity Catalog Data Classification enabled and auto-tagging applied,
# the policy below can also match Databricks classification tags such as:
# - class.name
# - class.email_address
# - class.phone_number
#
# The OR conditions let this policy work with either:
# - your custom governed tag fallback (`pii_type`)
# - Databricks classification tags where available
run_sql(
    f"""
    CREATE OR REPLACE POLICY pii_mask_policy
    ON SCHEMA {catalog}.{schema}
    COMMENT 'Mask tagged PII columns for standard users while exempting approved investigators'
    COLUMN MASK {catalog}.{schema}.common_mask_string ON COLUMN sensitive_col
    TO `{abac_target_principal}`
    EXCEPT `{abac_exempt_principal}`
    FOR TABLES
    MATCH COLUMNS
      has_tag_value('pii_type', 'name')
      OR has_tag_value('pii_type', 'email')
      OR has_tag_value('pii_type', 'phone')
      OR has_tag('class.name')
      OR has_tag('class.email_address')
      OR has_tag('class.phone_number') AS sensitive_col
    """
)

# COMMAND ----------

# Review the current column tags on the silver table.
spark.sql(
    f"""
    SELECT column_name, tag_name, tag_value
    FROM {catalog}.information_schema.column_tags
    WHERE table_schema = '{schema}'
      AND table_name = 'silver_customers'
    ORDER BY column_name, tag_name
    """
).show(truncate=False)

# COMMAND ----------

# If Data Classification has been run in this workspace, inspect the results that can
# feed enterprise governance workflows and ABAC policy decisions.
try:
    spark.sql(
        f"""
        SELECT *
        FROM system.data_classification.results
        WHERE table_full_name = '{catalog}.{schema}.silver_customers'
        """
    ).show(truncate=False)
except Exception as exc:
    print(f"Data Classification results are not available in this workspace or for this table: {exc}")

# COMMAND ----------

# Final note:
# - Manual masking in notebook 05 is good for a simple demo.
# - This notebook shows the scalable pattern Databricks recommends for production:
#   governed tags + schema-level ABAC policy + optional Data Classification integration.
print("Governed tags and ABAC policy setup completed. Validate behavior with approved and non-approved users.")
