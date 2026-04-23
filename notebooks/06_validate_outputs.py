# Databricks notebook source
# This notebook validates the masked silver table and the safe gold table.

# COMMAND ----------

%run ./00_common_functions

# COMMAND ----------

# Load shared helpers so validation reads the same managed tables as the rest of the pipeline.

# COMMAND ----------

# Show who is running the notebook and whether that identity is in the approved group.
identity_df = spark.sql(
    """
    SELECT
      current_user() AS current_user,
      is_account_group_member('compliance_team') AS is_compliance_team_member
    """
)

# COMMAND ----------

# Read both the protected silver table and the safe gold summary for validation.
silver_df = read_table("silver_customers")
gold_df = read_table("gold_customer_summary")

# COMMAND ----------

# Display the current identity context before checking masked results.
display(identity_df)

# COMMAND ----------

# Validate that protected columns are masked or unmasked according to the current user's group membership.
display(silver_df.select("customer_id", "full_name", "email", "phone_number", "city", "country"))

# COMMAND ----------

# Display the gold summary to confirm the non-PII reporting layer remains usable.
display(gold_df)
