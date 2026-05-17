with dividends as (
    select * from {{ ref('stg_dividends') }}
),

companies as (
    select * from {{ ref('stg_companies') }}
)

select
    d.dividend_id,
    d.ticker,
    c.company_name,
    c.sector,
    d.payment_date,
    d.dividend_amount,
    c.current_price,
    c.dividend_yield
from dividends d
left join companies c on d.ticker = c.ticker