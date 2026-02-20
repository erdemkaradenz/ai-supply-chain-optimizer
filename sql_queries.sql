
--Deduplication & Formatting

DROP TABLE IF EXISTS clean_orders CASCADE;

CREATE TABLE clean_orders AS
WITH Raw_Cleaned AS
(
SELECT
o.order_id,
-- 1. NULL Handling
COALESCE(o.customer_name, 'Gizli müşteri') AS customer_name,
o.product_id,
p.category,
-- 2. Data Type Formatting
CASE 
	WHEN o.order_date LIKE '%-%-%' AND LENGTH(SPLIT_PART(o.order_date, '-', 1)) = 2
		THEN TO_DATE(o.order_date, 'DD-MM-YYYY')
	ELSE 
		TO_DATE(o.order_date, 'YYYY-MM-DD')
	END AS order_date,
	
	o.quantity,
	-- 3. Logic Correction: Negatif fiyatları pozitife çevir (ABS)
	ABS(p.price) AS unit_price,
	ABS(p.cost) AS unit_cost,

	o.status,
	-- 4. DEDUPLICATION TEMİZLEME (Window Function)
        -- Aynı order_id'ye sahip satırları numaralandır. 
        -- Biz sadece 1 numaralı olanı (tekil) alacağız.
	ROW_NUMBER() OVER (PARTITION BY o.order_id ORDER BY o.status DESC) AS rn
FROM raw_orders o
LEFT JOIN raw_products p ON o.product_id = p.product_id	
)
-- Sadece tekil (unique) kayıtları alıp yeni tabloya basıyoruz
SELECT
	order_id, customer_name, product_id, category, order_date, quantity, unit_price, unit_cost, status,
	(quantity * unit_price) as total_revenue, --Ciro
	(quantity * (unit_price - unit_cost)) as total_profit --Kâr
FROM Raw_Cleaned
WHERE rn=1;

--Kontrol
SELECT * 
FROM clean_orders
LIMIT 10;

--Analitik Katman (Feature Engineering)
DROP VIEW IF EXISTS daily_product_sales CASCADE;

-- Önce veriyi GÜNLÜK bazda özetleyelim (Aggregation)
CREATE VIEW daily_product_sales AS
SELECT
	order_date,
	product_id,
	category,
	SUM(quantity) as daily_qty,
	SUM(total_revenue) as daily_revenue
FROM clean_orders
GROUP BY order_date, product_id, category;

-- Şimdi Window Functions ile "Feature" üretelim
DROP TABLE IF EXISTS model_input_table CASCADE;
CREATE TABLE model_input_table AS
SELECT
	order_date,
	product_id,
	category,
	daily_qty,
	
	-- FEATURE 1: Bir önceki günün satışı (Lag)
	LAG(daily_qty, 1) OVER (PARTITION BY product_id ORDER BY order_date) as prev_day_sales,

	-- FEATURE 2: 7 Günlük Hareketli Ortalama (Rolling Average)
	-- Anlık düşüşleri yumuşatır, trendi gösterir.
	ROUND(AVG(daily_qty)OVER (PARTITION BY product_id ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
	,2) as rolling_avg_7d,

	-- FEATURE 3: Kümülatif Toplam (Running Total)
	SUM(daily_revenue) OVER (PARTITION BY product_id ORDER BY order_date) as cumulative_revenue

FROM daily_product_sales
ORDER BY product_id, order_date;

-- Kontrol: Rolling Average dolmuş mu bakalım
SELECT * FROM model_input_table WHERE product_id='P001' ORDER BY order_date LIMIT 15;

--Python İçin Son Görünüm (Final View)
CREATE OR REPLACE VIEW view_model_input as 
SELECT
	order_date,
	product_id,
	category,
	daily_qty,
	COALESCE(prev_day_sales, 0) as prev_day_sales,
	rolling_avg_7d
FROM model_input_table
WHERE order_date<CURRENT_DATE
ORDER BY order_date ASC;

SELECT * FROM view_model_input LIMIT 5;
