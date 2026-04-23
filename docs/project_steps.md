# Step-by-Step Process

## 1. Set up the workspace

- shared configuration lives in `config/project_config.py`
- import all notebooks into the same Databricks folder
- run `notebooks/00_setup_workspace.py`
- confirm that `main.pii_governance` exists

## 2. Pull raw API data into a Unity Catalog Volume

- run `notebooks/01_pull_api_to_raw.py`
- confirm a JSON file was written under `/Volumes/main/pii_governance/raw_landing/raw/users_api/`

## 3. Load raw files into bronze

- run `notebooks/02_raw_to_bronze.py`
- verify the `bronze_customers` table was created

## 4. Build the silver table

- run `notebooks/03_bronze_to_silver.py`
- validate cleaned and deduplicated customer data

## 5. Build the gold table

- run `notebooks/04_silver_to_gold.py`
- use the gold table for analyst-safe dashboards based on customer distribution and company/domain coverage

## 6. Apply governance

- run `notebooks/05_governance_and_masking.py`
- ensure the masking functions were created
- confirm masks were applied to `full_name`, `email`, and `phone_number`

## 7. Validate access behavior

- run `notebooks/06_validate_outputs.py`
- check the current user and whether they are in `compliance_team`
- ensure analysts see masked values
- ensure compliance users see raw values if the `compliance_team` group exists in your workspace

## 8. Extend it later

- replace the API with a Kaggle raw file landing flow
- add incremental loads
- enable Unity Catalog Data Classification and auto-tagging where your workspace supports it
- run `notebooks/07_abac_governed_tags_and_policies.py` to move toward governed tags + ABAC
