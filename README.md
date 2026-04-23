# Databricks PII Governance

Databricks governance project that ingests raw API data into a Unity Catalog Volume, builds bronze-silver-gold Delta tables, and applies role-based PII masking for secure analytics.

## Project Overview

This project runs entirely from Databricks notebooks and demonstrates a professional governance-focused data pipeline:

- pull raw customer data from a public API
- store raw JSON files in a Unity Catalog Volume
- load raw files into bronze Delta tables
- clean and standardize data into silver
- publish analyst-safe gold summaries
- apply masking to PII columns such as name, email, and phone number
- validate protected and analytics-ready outputs

## Architecture

```text
Public API
  -> Unity Catalog Volume raw landing
  -> bronze_customers
  -> silver_customers
  -> gold_customer_summary
  -> masked analyst access / approved-user access
```

## Repository Layout

```text
config/
  project_config.py
docs/
  project_steps.md
notebooks/
  00_common_functions.py
  00_setup_workspace.py
  01_pull_api_to_raw.py
  02_raw_to_bronze.py
  03_bronze_to_silver.py
  04_silver_to_gold.py
  05_governance_and_masking.py
  06_validate_outputs.py
  07_abac_governed_tags_and_policies.py
```

## Notebook Flow

1. `00_setup_workspace.py`
2. `01_pull_api_to_raw.py`
3. `02_raw_to_bronze.py`
4. `03_bronze_to_silver.py`
5. `04_silver_to_gold.py`
6. `05_governance_and_masking.py`
7. `06_validate_outputs.py`
8. `07_abac_governed_tags_and_policies.py` (enterprise-scale extension)

## Governance Paths

This repo now shows two governance approaches:

### 1. Manual masking path

Use these notebooks:

1. `05_governance_and_masking.py`
2. `06_validate_outputs.py`

What it demonstrates:

- direct column masks attached to one table
- simple role-based masking logic
- a good proof of concept for understanding query-time masking

Best for:

- learning the masking concept
- simple demos
- explaining how Databricks column masking works

Limitation:

- you must manage masking column by column and table by table

### 2. ABAC + governed tags path

Use these notebooks:

1. `07_abac_governed_tags_and_policies.py`
2. `06_validate_outputs.py`

What it demonstrates:

- reusable masking UDFs
- governed tags on sensitive columns
- schema-level ABAC policies
- a scalable pattern for applying masking across tagged assets

Best for:

- enterprise-style governance
- scaling policies beyond one table
- showing how Unity Catalog governance can move beyond manual masking

Limitation:

- depends on workspace support, preview features, and account/admin permissions

## Databricks Features Highlighted

- Unity Catalog Volume raw landing
- Delta tables
- medallion architecture
- Unity Catalog-compatible schema layout
- notebook-driven orchestration
- column masking
- role-based access patterns
- governed tags
- ABAC policy scaffolding

## Data Source

The current project uses:

- JSONPlaceholder users API: `https://jsonplaceholder.typicode.com/users`

This gives a simple public source with common PII-like fields including:

- `name`
- `email`
- `phone`
- `address`

## How To Run

Import the notebooks into Databricks and run them in the order listed above. The detailed run guide is in [docs/project_steps.md](docs/project_steps.md).

## Portfolio Value

This project is designed to look stronger than a basic ETL demo because it combines:

- API ingestion
- layered lakehouse modeling
- PII-aware design
- governance and masking
- analyst-safe reporting outputs

## Validation Notes

This demo is strongest when validated with two personas:

- a non-approved user who sees `MASKED` values in protected columns
- an approved user in `compliance_team` who sees raw values

## Production Perspective

The manual masking notebook is useful for a focused proof of concept, but the ABAC
extension is closer to the Databricks-recommended production model:

- Unity Catalog Data Classification
- governed tags
- schema- or catalog-level ABAC policies

That combination is what helps organizations scale masking across many tables and
column-name variations such as `email`, `email_address`, or `primary_email`.

## Why This Approach

This approach is useful when teams need to work with shared datasets that contain
sensitive information, but most users should not see raw PII.

It helps solve:

- controlled access to sensitive columns
- safer analytics on shared datasets
- more consistent governance across multiple tables
- reduced manual policy management when using tags and ABAC

## Limitations

This approach is important, but it is not a complete security solution by itself.

- it does not replace encryption at rest or in transit
- it depends on Unity Catalog features, supported compute, and workspace permissions
- it relies on correct tagging and policy configuration
- masking protects visible output, but it does not remove all inference risk
- broad user access is still better directed to safe gold-layer datasets when possible

## LinkedIn Summary

Built a Databricks governance project that pulls raw API data into a Unity Catalog Volume, transforms it through bronze-silver-gold Delta layers, and applies role-based masking to protect PII while preserving analytics access.
