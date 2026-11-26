-- SQL*Loader Control File for FACT_EXPENSES
-- Usage (after adjusting paths if needed):
-- sqlldr userid=username/password@xe control=sql/sqlldr/fact_expenses.ctl log=fact_expenses.log

OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/processed/fact_expenses_clean.csv'
BADFILE 'fact_expenses.bad'
DISCARDFILE 'fact_expenses.dsc'
TRUNCATE
INTO TABLE FACT_EXPENSES
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    txn_id,
    date_key,
    txn_date DATE "YYYY-MM-DD",
    year_month,
    category_id,
    category_name FILLER,
    merchant,
    description,
    payment_mode,
    txn_type,
    amount,
    is_refund,
    is_uncategorised,
    is_month_end_txn,
    source_file
)
