with source as (
    -- The source() function builds the lineage link back to sources.yml
    select * from {{ source('raw_source', 'stg_raw_companies') }}
)

select
    upper(ticker) as ticker,
    company_name,
    sector,
    cast(current_price as decimal(10,2)) as current_price,
    cast(dividend_yield as decimal(10,4)) as dividend_yield,
    cast(extracted_at as timestamp) as extracted_at
from source