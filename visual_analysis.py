# visual_analysis.py

import pandas as pd
import pyodbc
import matplotlib.pyplot as plt
import seaborn as sns

# ==============================
# DATABASE CONNECTION
# ==============================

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

# ==============================
# FETCH DATA
# ==============================

query = "SELECT * FROM SalesData"

try:
    df = pd.read_sql(query, conn)
    print("✅ Data fetched successfully!")

except Exception as e:
    print("❌ Error fetching data:", e)
    exit()

conn.close()

# ==============================
# DATA PREPROCESSING
# ==============================

df["OrderDate"] = pd.to_datetime(df["OrderDate"])

sns.set_style("darkgrid")

# =========================================================
# 1. SALES BY CATEGORY (BAR CHART)
# =========================================================

plt.figure(figsize=(8, 5))
category_sales = df.groupby("Category")["Sales"].sum()
category_sales.plot(kind="bar", color=["#00FFFF", "#FF00FF", "#FFD700"])

plt.title("Sales by Category")
plt.xlabel("Category")
plt.ylabel("Total Sales")

plt.tight_layout()
plt.show()

# =========================================================
# 2. PROFIT BY CATEGORY
# =========================================================

plt.figure(figsize=(8, 5))
category_profit = df.groupby("Category")["Profit"].sum()

category_profit.plot(
    kind="bar",
    color=["#00FF7F", "#FF4500", "#9370DB"]
)

plt.title("Profit by Category")
plt.xlabel("Category")
plt.ylabel("Profit")

plt.tight_layout()
plt.show()

# =========================================================
# 3. SALES TREND OVER TIME (LINE CHART)
# =========================================================

plt.figure(figsize=(10, 5))

sales_trend = df.groupby("OrderDate")["Sales"].sum()

plt.plot(
    sales_trend.index,
    sales_trend.values,
    marker="o",
    linewidth=3,
    color="cyan"
)

plt.title("Sales Trend Over Time")
plt.xlabel("Date")
plt.ylabel("Sales")

plt.xticks(rotation=45)

plt.tight_layout()
plt.show()

# =========================================================
# 4. REGION WISE SALES
# =========================================================

plt.figure(figsize=(10, 6))

region_sales = df.groupby("Region")["Sales"].sum()

region_sales.sort_values().plot(
    kind="barh",
    color="orange"
)

plt.title("Region Wise Sales")
plt.xlabel("Sales")

plt.tight_layout()
plt.show()

# =========================================================
# 5. DONUT CHART (CATEGORY DISTRIBUTION)
# =========================================================

plt.figure(figsize=(7, 7))

sizes = df.groupby("Category")["Sales"].sum()

colors = ["#00FFFF", "#FF00FF", "#FFD700"]

plt.pie(
    sizes,
    labels=sizes.index,
    autopct="%1.1f%%",
    colors=colors,
    wedgeprops={"width": 0.4}
)

plt.title("Category Sales Distribution (Donut Chart)")

plt.tight_layout()
plt.show()

# =========================================================
# 6. HEATMAP
# =========================================================

plt.figure(figsize=(8, 5))

numeric_df = df.select_dtypes(include=["float64", "int64"])

sns.heatmap(
    numeric_df.corr(),
    annot=True,
    cmap="coolwarm"
)

plt.title("Correlation Heatmap")

plt.tight_layout()
plt.show()

# =========================================================
# 7. SALES DISTRIBUTION (HISTOGRAM)
# =========================================================

plt.figure(figsize=(8, 5))

sns.histplot(
    df["Sales"],
    bins=10,
    kde=True,
    color="purple"
)

plt.title("Sales Distribution")

plt.tight_layout()
plt.show()

# =========================================================
# 8. TOP CUSTOMERS BY SALES
# =========================================================

plt.figure(figsize=(10, 5))

top_customers = (
    df.groupby("CustomerName")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

top_customers.plot(
    kind="bar",
    color="lime"
)

plt.title("Top 5 Customers by Sales")
plt.xlabel("Customer")
plt.ylabel("Sales")

plt.xticks(rotation=20)

plt.tight_layout()
plt.show()

# =========================================================
# 9. SUBCATEGORY SALES
# =========================================================

plt.figure(figsize=(10, 5))

subcategory_sales = (
    df.groupby("SubCategory")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

subcategory_sales.plot(
    kind="bar",
    color="deepskyblue"
)

plt.title("Top SubCategories by Sales")
plt.xlabel("SubCategory")
plt.ylabel("Sales")

plt.xticks(rotation=45)

plt.tight_layout()
plt.show()

# =========================================================
# 10. SALES VS PROFIT (SCATTER PLOT)
# =========================================================

plt.figure(figsize=(8, 5))

sns.scatterplot(
    x="Sales",
    y="Profit",
    hue="Category",
    data=df,
    s=120
)

plt.title("Sales vs Profit")

plt.tight_layout()
plt.show()

# =========================================================
# FINAL MESSAGE
# =========================================================

print("\n✅ 10 Visualizations Generated Successfully!")