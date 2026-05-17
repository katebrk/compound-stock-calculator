import duckdb

conn = duckdb.connect("dividend_pipeline.duckdb")

print("--- NEW DBT MODELS CREATED ---")
print(conn.execute("SHOW TABLES").df())

print("\n--- SAMPLE STG_COMPANIES ---")
print(conn.execute("SELECT * FROM main.stg_companies").df())

print("\n--- SAMPLE STG_DIVIDENDS ---")
print(conn.execute("SELECT * FROM main.stg_dividends LIMIT 5").df())