# 📊 Sales Performance & Business Insights

## 🔍 Project Overview
Sales Performance & Business Insights is a full-stack desktop-based Data Analytics application developed using Python, Tkinter, SQL Server, Pandas, Matplotlib, Seaborn, and Power BI.

The project is designed to:
- Analyze sales performance
- Generate business insights
- Visualize trends and KPIs
- Store and manage sales data efficiently

The application integrates:
- 🖥️ Tkinter GUI for frontend interaction
- 🗄️ SQL Server (SSMS) for backend database management
- 📊 Power BI for interactive dashboards and reporting
- 📈 Pandas, Matplotlib & Seaborn for analytics and visualization

---

# 🚀 Features

## 🔐 Authentication System
- User Login
- User Registration
- Session-based access

## 📥 Data Management
- Add new sales records
- Store records directly into SQL Server
- View complete dataset inside application

## 📊 Dashboard & Analytics
- KPI Cards
- Sales Trend Analysis
- Region-wise Performance
- Category & SubCategory Analysis
- Profit Analysis
- Customer Insights

## 📈 Data Visualization
- Bar Charts
- Line Charts
- Scatter Plots
- Histograms
- Heatmaps
- Donut Charts
- Correlation Analysis

## 🔎 Data Analysis
- Missing value detection
- Statistical summary
- Sales aggregation
- Profit insights
- Region-wise sales analysis

## 🌐 Power BI Integration
- Interactive dashboards
- Business reporting
- Visual insights

---

# 🏗️ Project Structure

```plaintext
Sales-Analytics-Project/
│
├── app/
│   ├── main.py
│   ├── ui.py
│   ├── database.py
│   ├── utils.py
│   ├── analysis.py
│   ├── visual_analysis.py
│   ├── sales_analysis.ipynb
│   ├── visual_analysis.ipynb
│   └── users.json
│
├── data/
│   └── Global_Superstore2.xlsx
│
├── powerbi/
│   └── dashboard.pbix
│
├── screenshots/
│
├── requirements.txt
└── README.md

⚙️ Technologies Used
💻 Programming Language
Python
🖥️ Frontend
Tkinter
🗄️ Database
SQL Server Management Studio (SSMS)
🔗 Database Connectivity
pyodbc
📊 Data Analysis
Pandas
NumPy
📈 Data Visualization
Matplotlib
Seaborn
📉 Business Intelligence
Power BI

📊 Dataset Information

Dataset Used:

Global Superstore Dataset

Approximate Records:

51,000+ rows

Important Fields:

Order ID
Customer Name
Region
Category
SubCategory
Sales
Profit
Shipping Cost
Order Priority

📈 Visualizations Included
Sales by Category
Profit by Category
Monthly Sales Trend
Region-wise Sales
Donut Chart
Correlation Heatmap
Sales Distribution Histogram
Top Customers Analysis
Scatter Plot (Sales vs Profit)
Profit by SubCategory

🧠 Business Insights Generated
Region-wise sales performance
Top performing categories
Profitability analysis
Customer purchasing trends
Correlation between sales and profit
Sales distribution patterns

▶️ How to Run the Project
1️⃣ Clone the Repository
git clone <your-repository-link>
cd Sales-Analytics-Project
2️⃣ Install Required Libraries
pip install -r requirements.txt
3️⃣ Configure SQL Server

Update SQL connection details inside:

app/database.py

Example:

SERVER=localhost\\SQLEXPRESS
DATABASE=SalesAnalysisDB
4️⃣ Run Tkinter Application
cd app
python main.py
5️⃣ Run Data Analysis Script
python analysis.py
6️⃣ Run Visualization Script
python visual_analysis.py
7️⃣ Run Jupyter Notebook
jupyter notebook

Open:

sales_analysis.ipynb
visual_analysis.ipynb
📊 Power BI Dashboard

Open:

powerbi/dashboard.pbix

Refresh dataset connection to SQL Server.

🎯 Project Workflow
Tkinter UI
     ↓
SQL Server Database
     ↓
Python Data Analysis
     ↓
Matplotlib & Seaborn Visualization
     ↓
Power BI Dashboard
👨‍💻 Developed By

Narayan Ammannavar

📌 Conclusion

This project demonstrates a complete end-to-end Sales Analytics workflow including:

Desktop application development
Database integration
Data analysis
Visualization
Business intelligence reporting

The system helps transform raw sales data into meaningful business insights through interactive dashboards and analytical techniques.