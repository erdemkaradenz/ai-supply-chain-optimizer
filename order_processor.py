import gspread
from oauth2client.service_account import ServiceAccountCredentials
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def process_approved_orders():
    
    scope = [
        "https://spreadsheets.google.com/feeds", 
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive.file", 
        "https://www.googleapis.com/auth/drive"
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
    client = gspread.authorize(creds)
    sheet = client.open("Supply Chain Dashboard").sheet1
    
    data = sheet.get_all_records()
    
    approved_items = []
    row_numbers_to_update = []
    
    for index, row in enumerate(data):
        status = str(row.get('Sipariş Onayı', '')).strip().upper()
        
        if status in ['TRUE', 'DOĞRU']:
            approved_items.append(row)
            row_numbers_to_update.append(index + 2) 
            
    if not approved_items:
        print("Yeni onaylanmış sipariş bulunamadı. Kimse kutucuk işaretlememiş.")
        return

    print(f"{len(approved_items)} adet onaylı sipariş bulundu! Veritabanına işleniyor...")

    conn = None
    try:
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT")
        )
        cur = conn.cursor()
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS approved_orders (
                id SERIAL PRIMARY KEY,
                product_id VARCHAR(50),
                order_qty INT,
                approval_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        for item in approved_items:
            cur.execute(
                "INSERT INTO approved_orders (product_id, order_qty) VALUES (%s, %s)",
                (item['product_id'], int(item['reorder_point']))
            )
        
        conn.commit()
        print("Veritabanına başarıyla kaydedildi!")
        
        for row_num in row_numbers_to_update:
            sheet.update_cell(row_num, 5, 'İŞLENDİ')
        
        print("Sheets üzerindeki kutucuklar 'İŞLENDİ' olarak güncellendi.")
        
    except Exception as e:
        print(f"Veritabanı Hatası: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    process_approved_orders()