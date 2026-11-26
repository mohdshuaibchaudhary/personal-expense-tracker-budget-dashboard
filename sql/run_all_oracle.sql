-- ============================================================================
-- run_all_oracle.sql
-- Master script to run all Oracle DDL, Data Load, Views, and PL/SQL scripts
-- Usage in SQL*Plus / SQLcl / SQL Developer:
--   @sql/run_all_oracle.sql
-- ============================================================================

PROMPT Step 1: Creating tables and constraints...
@01_ddl_tables.sql

PROMPT Step 2: Loading cleaned Star Schema seed data...
@02_load_seed_data.sql

PROMPT Step 3: Creating analytical views and running verification queries...
@03_queries_and_views.sql

PROMPT Step 4: Compiling and running PL/SQL budget breach check...
@04_plsql_budget_check.sql

PROMPT Done! All Oracle objects created, loaded, and checked.
