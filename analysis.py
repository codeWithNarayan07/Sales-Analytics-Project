import pandas as pd
import pyodbc
import numpy as np

# ================= DATABASE CONNECTION =================

try:
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost\\SQLEXPRESS;"
        "DATABASE=SalesAnalysisDB;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    print("✅ Connected to SQL Server successfully!")

except Exception as e:
    print("❌ Connection failed:", e)
    exit()

# ================= FETCH DATA =================

query = "SELECT * FROM SalesData"

try:
    df = pd.read_sql(query, conn)

    print("\n✅ Data fetched successfully!\n")

except Exception as e:
    print("❌ Error fetching data:", e)
    conn.close()
    exit()

# ================= CLOSE CONNECTION =================

conn.close()

# ================= ANALYSIS =================

print("\n📊 BASIC INFO")
print(df.info())

print("\n📌 FIRST 5 ROWS")
print(df.head())

print("\n📌 LAST 5 ROWS")
print(df.tail())

print("\n❌ Missing Values")
print(df.isnull().sum())

print("\n📈 Statistical Summary")
print(df.describe())

# ================= EXTRA ANALYSIS =================

if "Sales" in df.columns:
    print("\n💰 Total Sales")
    print(df["Sales"].sum())

if "Profit" in df.columns:
    print("\n📈 Total Profit")
    print(df["Profit"].sum())

if "Category" in df.columns:
    print("\n📊 Sales by Category")
    print(df.groupby("Category")["Sales"].sum())