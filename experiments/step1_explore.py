import duckdb
from pathlib import Path
import os
database_path = Path(__file__).resolve().parents[1]/"data"
files = os.listdir(database_path)
counts = []

for file in files:
    if file.endswith(".csv"):
        query = (duckdb.sql(f"SELECT count(*) FROM '{database_path}/{file}'")).fetchall()[0][0]
        row = {
            "file": file,
            "row_count": query
        }
        counts.append(row)

print(counts)
duckdb.sql(f"describe '{database_path}/patients.csv'").show(max_rows=30)