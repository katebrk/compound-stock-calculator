with source as (
    select * from {{ source('raw_source', 'stg_raw_dividends') }}
)

select
    -- Create a unique surrogate key for each row using DuckDB's md5 function
    md5(concat(ticker, '_', payment_date)) as dividend_id,
    upper(ticker) as ticker,
    cast(payment_date as date) as payment_date,
    cast(dividend_amount as decimal(10,4)) as dividend_amount
from source