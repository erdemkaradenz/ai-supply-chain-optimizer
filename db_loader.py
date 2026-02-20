import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG ={
    "dbname":os.getenv("DB_NAME"),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT")
}

def load_csv_to_db(csv_file, table_name):
    conn= None
    try:
        file_path= os.path.join(os.getcwd(), csv_file)

        if not os.path.exists(file_path):
            print(f"HATA: {csv_file} bulunamadı!")
            return

        print(f"{table_name} tablosuna veriler yükleniyor...")

        conn= psycopg2.connect(**DB_CONFIG)
        cur= conn.cursor()

        sql = f"COPY {table_name} FROM STDIN WITH CSV HEADER DELIMITER ','"

        with open(file_path, 'r', encoding='utf-8') as f:
            cur.copy_expert(sql, f)
        
        conn.commit()
        print(f"{table_name} yüklemesi BAŞARILI!")

    except Exception as e:
        print(f"HATA OLUŞTU ({table_name}): {e}")
        if conn:
            conn.rollback()
    
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    load_csv_to_db("raw_products.csv", "raw_products")
    load_csv_to_db("raw_orders.csv", "raw_orders")
    
    print("\nTüm yüklemeler tamamlandı! Veritabanı güvenli.")