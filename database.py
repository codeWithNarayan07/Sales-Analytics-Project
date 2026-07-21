try:
    import pyodbc
    PYODBC_AVAILABLE = True
except ImportError:
    PYODBC_AVAILABLE = False

DB = dict(server="localhost\\SQLEXPRESS", database="SalesAnalysisDB")

CREATE_SALES = """
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='SalesData' AND xtype='U')
CREATE TABLE SalesData (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    OrderID NVARCHAR(50),
    OrderDate DATE,
    ShipDate DATE,
    ShipMode NVARCHAR(50),
    CustomerID NVARCHAR(50),
    CustomerName NVARCHAR(100),
    Segment NVARCHAR(50),
    City NVARCHAR(100),
    State NVARCHAR(100),
    Country NVARCHAR(100),
    Region NVARCHAR(50),
    ProductName NVARCHAR(255),
    Category NVARCHAR(100),
    SubCategory NVARCHAR(100),
    Sales DECIMAL(18,4),
    Quantity INT,
    Discount DECIMAL(5,4),
    Profit DECIMAL(18,4),
    ShippingCost DECIMAL(18,4),
    OrderPriority NVARCHAR(50)
)
"""

INSERT_SALES = """INSERT INTO SalesData
(OrderID, OrderDate, ShipDate, ShipMode, CustomerID, CustomerName,
 Segment, City, State, Country, Region, ProductName, Category,
 SubCategory, Sales, Quantity, Discount, Profit, ShippingCost, OrderPriority)
VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"""

def get_conn():
    if not PYODBC_AVAILABLE:
        raise RuntimeError("pyodbc not installed")
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={DB['server']};DATABASE={DB['database']};"
        "Trusted_Connection=yes;TrustServerCertificate=yes;"
    )

def ensure_table():
    try:
        conn = get_conn()
        conn.execute(CREATE_SALES)
        conn.commit()
        conn.close()
    except:
        pass