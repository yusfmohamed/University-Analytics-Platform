import os

import pyodbc
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={os.environ['DB_SERVER']};"
        f"DATABASE={os.environ['DB_NAME']};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"  # local development only
    )