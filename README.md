# 🚀 AI-Powered Supply Chain & Inventory Optimization System

## 📌 Project Overview
This project is an **End-to-End Data Engineering and Machine Learning pipeline** designed to solve a real-world supply chain problem: balancing stockout risks and overstocking costs. 

Instead of just predicting future sales, this system acts as a **Decision Support System (DSS)**. It cleans raw data, trains a Time-Series forecasting model (XGBoost), calculates statistical Safety Stocks, and pushes actionable insights to a two-way interactive Google Sheets Dashboard for management approval.

## 🎯 Business Value & Impact
* **Reduced Stockouts:** Utilizes statistical Safety Stock calculations (95% Service Level) based on demand standard deviation.
* **Automated Data Pipeline:** Eliminates manual Excel work by using a robust PostgreSQL ETL process.
* **Interactive Write-Back UI:** Allows managers to approve purchase orders via Google Sheets, which automatically triggers a write-back script to log approved orders back into the database.

## 🛠️ Tech Stack
* **Database:** PostgreSQL (CTEs, Window Functions, Views)
* **Language:** Python 3.x
* **Data Engineering & ML:** Pandas, NumPy, Scikit-Learn, XGBoost
* **Integration & Cloud:** SQLAlchemy, psycopg2, Google Sheets API (gspread)

## 📂 Project Architecture
1. `data_generator.py`: Simulates realistic, chaotic e-commerce transactional data (Orders & Products).
2. `db_loader.py`: Connects to PostgreSQL and loads raw CSV data into staging tables.
3. `sql_queries.sql`: Contains Advanced SQL scripts for deduplication, formatting, and generating rolling averages/lags.
4. `forecast_engine.py`: Fetches clean data, performs feature engineering, trains the XGBoost model, applies Supply Chain formulas, and exports the final decision table to Google Sheets.
5. `order_processor.py`: The **Write-Back Engine**. Scans Google Sheets for manager approvals (checkboxes) and inserts approved orders back into the PostgreSQL database.

## ⚙️ How to Run Locally

> **⚠️ Note:** Sensitive data such as database credentials and API keys are ignored via `.gitignore`. You must set them up manually to run this project.

**1. Clone the repository**
```bash
git clone [https://github.com/yourusername/supplychain_project.git](https://github.com/yourusername/supplychain_project.git)
cd supplychain_project
```

**2. Create a Virtual Environment & Install Dependencies**
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

**3. Setup Environment Variables**
Create a .env file in the root directory and add your PostgreSQL credentials:
```bash
DB_NAME=your_db_name
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

**4. Google Sheets API Setup**
Obtain a credentials.json file from Google Cloud Console (Service Account) with Google Drive and Google Sheets APIs enabled.

Place the credentials.json file in the root directory.

**5. Execute the Pipeline**
python data_generator.py     # Generates raw data
python db_loader.py          # Loads data to DB
# --> Run the 'sql_queries.sql' script in pgAdmin or DBeaver here <--
python forecast_engine.py    # Trains ML & pushes to Google Sheets
python order_processor.py    # Reads approvals and writes back to DB

## 📈 Dashboard Preview
![Supply Chain Dashboard](screenshots/dashboard.png)