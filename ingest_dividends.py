import datetime
import dlt
import pandas as pd
import yfinance as yf

# 1. Define the high-quality dividend companies we want to analyze
TICKERS = ["O", "KO", "PEP", "JNJ", "MSFT"]


# 2. Create a dlt source to organize our data streams
@dlt.source
def market_data_source():

    # Resource A: Historical Dividends (Fact Data)
    # write_disposition="replace" ensures we overwrite the table with fresh data on each run
    @dlt.resource(name="stg_raw_dividends", write_disposition="replace")
    def fetch_dividends():
        for ticker in TICKERS:
            print(f"Fetching dividend history for {ticker}...")
            stock = yf.Ticker(ticker)
            divs = stock.dividends

            if not divs.empty:
                # Convert the pandas Series to a clean DataFrame
                df = divs.reset_index()
                df.columns = ["payment_date", "dividend_amount"]
                df["ticker"] = ticker

                # Convert timestamps to strings so they store cleanly
                df["payment_date"] = df["payment_date"].dt.strftime("%Y-%m-%d")

                # Yield each record as a dictionary for dlt to process
                yield df.to_dict(orient="records")

    # Resource B: Current Company Info (Dimension Data)
    @dlt.resource(name="stg_raw_companies", write_disposition="replace")
    def fetch_company_info():
        for ticker in TICKERS:
            print(f"Fetching company info for {ticker}...")
            stock = yf.Ticker(ticker)
            info = stock.info

            yield {
                "ticker": ticker,
                "company_name": info.get("longName"),
                "sector": info.get("sector"),
                "current_price": info.get("currentPrice"),
                "dividend_yield": info.get("dividendYield"),
                "extracted_at": datetime.datetime.utcnow().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
            }

    return fetch_dividends(), fetch_company_info()


# 3. Execution block
if __name__ == "__main__":
    # Configure the pipeline: set name, destination to duckdb, and dataset schema name
    pipeline = dlt.pipeline(
        pipeline_name="dividend_pipeline",
        destination="duckdb",
        dataset_name="raw_finance",
    )

    # Run the pipeline
    load_info = pipeline.run(market_data_source())

    # Print the loading summary to the console so you can see it succeeded
    print(load_info)