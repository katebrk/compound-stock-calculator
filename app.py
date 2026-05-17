import os
import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dividend Snowball Calculator", layout="wide")

st.title("❄️ The 'Dividend Snowball' Compounding Calculator")
st.markdown(
    "This app reads directly from your local **dbt-transformed DuckDB warehouse**."
)


# 1. Database Connection Helper
def get_data():
    # Connect to your local database file
    conn = duckdb.connect("dividend_pipeline.duckdb")
    # Query your core dbt business mart
    query = "SELECT * FROM main.fct_dividend_history"
    df = conn.execute(query).df()
    conn.close()
    return df


df_history = get_data()

# 2. Sidebar Controls for User Inputs
st.sidebar.header("🕹️ Investment Parameters")
selected_ticker = st.sidebar.selectbox(
    "Select Ticker Symbol", options=df_history["ticker"].unique()
)
starting_capital = st.sidebar.number_input(
    "Starting Capital ($)", value=5000, step=500
)
monthly_contribution = st.sidebar.number_input(
    "Monthly Contribution ($)", value=200, step=50
)
years_to_track = st.sidebar.slider("Years to Project", min_value=5, max_value=30, value=20)

# Filter database metrics for our selected stock
ticker_meta = df_history[df_history["ticker"] == selected_ticker].iloc[0]
current_price = float(ticker_meta["current_price"])
annual_yield = float(ticker_meta["dividend_yield"])

# Calculate approximate annual dividend payout per share
annual_dividend_per_share = current_price * annual_yield

# 3. The Compounding Math Engine
# Let's track how the portfolio grows over time with dividend reinvestment
portfolio_data = []
total_shares = starting_capital / current_price
total_cash_invested = starting_capital

for year in range(1, years_to_track + 1):
    # Calculate manual contributions made this year
    annual_contribution = monthly_contribution * 12
    total_cash_invested += annual_contribution

    # Buy new shares with manual cash injection
    total_shares += annual_contribution / current_price

    # Calculate total dividend payout earned this year
    total_dividends_earned = total_shares * annual_dividend_per_share

    # Reinvest 100% of dividends immediately into more shares
    shares_bought_with_dividends = total_dividends_earned / current_price
    total_shares += shares_bought_with_dividends

    portfolio_value = total_shares * current_price

    portfolio_data.append(
        {
            "Year": year,
            "Total Portfolio Value": round(portfolio_value, 2),
            "Your Out-of-Pocket Cash": round(total_cash_invested, 2),
            "Annual Dividend Income": round(total_dividends_earned, 2),
        }
    )

df_projected = pd.DataFrame(portfolio_data)

# 4. App UI Layout - Top Metrics Cards
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label=f"Current {selected_ticker} Price", value=f"${current_price:,.2f}")
with col2:
    st.metric(label="Annual Dividend Yield", value=f"{annual_yield * 100:.2f}%")
with col3:
    final_dividend_income = df_projected.iloc[-1]["Annual Dividend Income"]
    st.metric(
        label=f"Year {years_to_track} Annual Passive Income",
        value=f"${final_dividend_income:,.2f}",
    )

st.markdown("---")

# 5. Visualizing the Growth Plotly Chart
st.subheader("📈 Total Portfolio Value vs. Your Cash Investment")
fig = px.line(
    df_projected,
    x="Year",
    y=["Total Portfolio Value", "Your Out-of-Pocket Cash"],
    labels={"value": "Total Balance ($)", "variable": "Category"},
    color_discrete_sequence=["#00CC96", "#636EFA"],
)
st.plotly_chart(fig, use_container_width=True)

# 6. Table View of the Raw Projections
with st.expander("📊 View Detailed Year-by-Year Breakdown Data"):
    st.dataframe(df_projected, use_container_width=True)