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

#Exploratory Data Analysis

# print(counts)
duckdb.sql(f"select distinct count(*) from '{database_path}/encounters.csv'").show()
# duckdb.sql(f"describe '{database_path}/organizations.csv'").show(max_rows=30)
# duckdb.sql(f"select count(*) from '{database_path}/providers.csv'").show(max_rows=30)
# duckdb.sql(f"""
#     select count(*) from (select distinct * from '{database_path}/medications.csv') 
# """).show()
# duckdb.sql(f"""
#     select count(distinct patient), code, start from '{database_path}/medications.csv' group by code, start
# """).show(max_rows=5)
# duckdb.sql(f"""
#     select count(*) from (select distinct patient, code, start from '{database_path}/conditions.csv')
# """).show()
# duckdb.sql(f"""select count(distinct patient) 
# from '{database_path}/conditions.csv'
# WHERE code in (90781000119102,1551000119108, 97331000119101,1501000119109, 422034002, 368581000119106) AND patient not in (
# select patient from
# '{database_path}/conditions.csv' where code = 44054006)
# """).show()
# duckdb.sql(f"select patient, code, start, encounter, stop, count(*) from '{database_path}/medications.csv' group by patient, code, start, encounter, stop having count(*)>1 limit 5").show()
# duckdb.sql(f"select * from '{database_path}/medications.csv' where patient = 'cc0c6937-5332-8a52-79dd-b01553aae979' and code = '197361' and encounter = '183bd535-64b1-9729-be5d-1fca9e69c1cb'").show()