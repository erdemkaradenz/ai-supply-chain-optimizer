import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from dotenv import load_dotenv
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import gspread
from oauth2client.service_account import ServiceAccountCredentials

load_dotenv()

def get_data_from_db():
    db_url=f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    engine = create_engine(db_url)

    query = "SELECT * FROM view_model_input"
    df=pd.read_sql(query, engine)

    print(f"Veri çekildi! Toplam satır:{len(df)}")
    return df

def feature_engineering(df):

    df['order_date'] = pd.to_datetime(df['order_date'])

    df['day_of_week'] = df['order_date'].dt.dayofweek
    df['is_weekend']= df['day_of_week'].apply(lambda x: 1 if x>=5 else 0)
    df['day_of_month'] = df['order_date'].dt.day
    df['month']= df['order_date'].dt.month

    df.fillna(0, inplace=True)

    print("Feature engineering tamamlandı!")
    return df

def train_and_optimize(df):
    features = ['prev_day_sales', 'rolling_avg_7d', 'is_weekend', 'day_of_week', 'day_of_month', 'month']
    X = df[features]
    y = df['daily_qty']

    X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=42, test_size=0.2)
    model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100, learning_rate=0.1)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    mae= mean_squared_error(y_test, predictions)

    print(f"Model eğitildi! Ortalama hata (MAE) :{mae:.2f} adet.")

    std_dev_df = df.groupby('product_id')['daily_qty'].std().reset_index()
    std_dev_df.rename(columns={'daily_qty': 'std_dev_demand'}, inplace=True)

    lastest_data = df.sort_values('order_date').groupby('product_id').tail(1).copy()

    lastest_features = lastest_data[features]
    lastest_data['predicted_demand_next_day'] = np.round(model.predict(lastest_features))

    lastest_data['predicted_demand_next_day'] = lastest_data['predicted_demand_next_day'].apply(lambda x: max(x, 0))

    results_df = pd.merge(lastest_data, std_dev_df, on='product_id', how='left')
    results_df['std_dev_demand'] = results_df['std_dev_demand'].fillna(0)

    # Z-Skoru: 1.65 (%95 Servis Seviyesi, yani %95 ihtimalle yok satmayacağız)
    # 7 Günlük Gelecek Tahmini = Yarının Tahmini * 7
    # Safety Stock = Z * Standart Sapma * Sqrt(Lead Time) -> Kurulum basitliği için sqrt() sildik.

    results_df['7_day_forecast']= results_df['predicted_demand_next_day'] * 7
    results_df['safety_stock'] = np.round(1.65 * results_df['std_dev_demand'])

    results_df['reorder_point'] = results_df['7_day_forecast'] + results_df['safety_stock']

    return results_df[['product_id', '7_day_forecast', 'safety_stock', 'reorder_point']]

def export_to_google_sheets(df, sheet_name="Supply Chain Dashboard"):
    
    scope = [
        "https://spreadsheets.google.com/feeds", 
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive.file", 
        "https://www.googleapis.com/auth/drive"
    ]
    
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
        client = gspread.authorize(creds)
        
        sheet = client.open(sheet_name).sheet1
        
        sheet.clear()
        
        data_to_export = [df.columns.values.tolist()] + df.values.tolist()
        
        sheet.update(data_to_export)
        
        print(f"Veriler '{sheet_name}' tablosuna yazıldı!")
        
    except FileNotFoundError:
        print("HATA: credentials.json dosyası bulunamadı!")
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"HATA: '{sheet_name}' adında bir tablo bulunamadı. İsmi doğru yazdığına ve Bot'a PAYLAŞIM izni verdiğine emin ol.")
    except Exception as e:
        print(f"BEKLENMEYEN HATA: {e}")

if __name__ == "__main__":
    raw_df = get_data_from_db()
    model_df = feature_engineering(raw_df)

    final_decision_df = train_and_optimize(model_df)

    export_to_google_sheets(final_decision_df, "Supply Chain Dashboard")

    print("Yapay Zeka + Optimizasyon Tablosu:")
    print(final_decision_df.head(10))