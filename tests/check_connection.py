import os

import pyodbc
from dotenv import load_dotenv

load_dotenv()  # read settings from .env

conn_str = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={os.environ['DB_SERVER']};"
    f"DATABASE={os.environ['DB_NAME']};"
    "Trusted_Connection=yes;"      # use your Windows login
    "TrustServerCertificate=yes;"  # local development only
)

conn = pyodbc.connect(conn_str, timeout=5)
try:
    row = conn.cursor().execute("SELECT DB_NAME(), @@VERSION").fetchone()
    print("Connected to:", row[0])
    print(row[1])
finally:
    conn.close()