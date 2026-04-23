-- ==========================================
-- USEFUL QUERIES FOR MEDICAL SUPPLY LEDGER
-- ==========================================

USE medical_supply_ledger;

-- ==========================================
-- 1. INVENTORY & STOCK QUERIES
-- ==========================================

-- Calculate current stock for all medicines
SELECT 
    m.medicine_id,
    m.medicine_name,
    m.category,
    m.price AS selling_price,
    COALESCE(SUM(pd.quantity), 0) AS total_purchased,
    COALESCE(SUM(sd.quantity), 0) AS total_sold,
    COALESCE(SUM(pd.quantity), 0) - COALESCE(SUM(sd.quantity), 0) AS current_stock
FROM MEDICINES m
LEFT JOIN PURCHASE_DETAILS pd ON m.medicine_id = pd.medicine_id
LEFT JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
GROUP BY m.medicine_id, m.medicine_name, m.category, m.price
ORDER BY current_stock ASC;

-- Low stock alert (stock < 50 units)
SELECT 
    m.medicine_name,
    m.category,
    COALESCE(SUM(pd.quantity), 0) - COALESCE(SUM(sd.quantity), 0) AS current_stock
FROM MEDICINES m
LEFT JOIN PURCHASE_DETAILS pd ON m.medicine_id = pd.medicine_id
LEFT JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
GROUP BY m.medicine_id, m.medicine_name, m.category
HAVING current_stock < 50
ORDER BY current_stock ASC;

-- Medicines expiring in next 90 days
SELECT 
    medicine_name,
    category,
    price,
    expiry_date,
    DATEDIFF(expiry_date, CURDATE()) AS days_until_expiry
FROM MEDICINES
WHERE expiry_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL 90 DAY)
ORDER BY expiry_date;

-- Expired medicines (should be removed from inventory)
SELECT 
    m.medicine_name,
    m.expiry_date,
    COALESCE(SUM(pd.quantity), 0) - COALESCE(SUM(sd.quantity), 0) AS stock_remaining
FROM MEDICINES m
LEFT JOIN PURCHASE_DETAILS pd ON m.medicine_id = pd.medicine_id
LEFT JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
WHERE m.expiry_date < CURDATE()
GROUP BY m.medicine_id, m.medicine_name, m.expiry_date
HAVING stock_remaining > 0;

-- ==========================================
-- 2. SALES ANALYSIS QUERIES
-- ==========================================

-- Top 10 best-selling medicines by quantity
SELECT 
    m.medicine_name,
    m.category,
    SUM(sd.quantity) AS total_quantity_sold,
    SUM(sd.quantity * sd.price) AS total_revenue,
    ROUND(AVG(sd.price), 2) AS avg_selling_price
FROM SALES_DETAILS sd
JOIN MEDICINES m ON sd.medicine_id = m.medicine_id
GROUP BY m.medicine_id, m.medicine_name, m.category
ORDER BY total_quantity_sold DESC
LIMIT 10;

-- Top 10 medicines by revenue
SELECT 
    m.medicine_name,
    m.category,
    SUM(sd.quantity) AS total_sold,
    SUM(sd.quantity * sd.price) AS total_revenue
FROM SALES_DETAILS sd
JOIN MEDICINES m ON sd.medicine_id = m.medicine_id
GROUP BY m.medicine_id, m.medicine_name, m.category
ORDER BY total_revenue DESC
LIMIT 10;

-- Monthly sales summary
SELECT 
    DATE_FORMAT(sale_date, '%Y-%m') AS month,
    COUNT(DISTINCT sale_id) AS total_sales,
    SUM(sd.quantity * sd.price) AS total_revenue,
    SUM(sd.quantity) AS total_items_sold,
    ROUND(AVG(sd.quantity * sd.price), 2) AS avg_sale_value
FROM SALES s
JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
GROUP BY DATE_FORMAT(sale_date, '%Y-%m')
ORDER BY month;

-- Daily sales for current month
SELECT 
    DATE(sale_date) AS sale_date,
    COUNT(DISTINCT s.sale_id) AS num_transactions,
    SUM(sd.quantity * sd.price) AS daily_revenue,
    SUM(sd.quantity) AS items_sold
FROM SALES s
JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
WHERE MONTH(sale_date) = MONTH(CURDATE())
AND YEAR(sale_date) = YEAR(CURDATE())
GROUP BY DATE(sale_date)
ORDER BY sale_date DESC;

-- ==========================================
-- 3. CUSTOMER ANALYSIS QUERIES
-- ==========================================

-- Top 10 customers by total spending
SELECT 
    c.customer_id,
    c.name,
    c.phone,
    COUNT(DISTINCT s.sale_id) AS total_purchases,
    SUM(sd.quantity * sd.price) AS total_spent,
    ROUND(AVG(sd.quantity * sd.price), 2) AS avg_transaction_value
FROM CUSTOMER c
JOIN SALES s ON c.customer_id = s.customer_id
JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
GROUP BY c.customer_id, c.name, c.phone
ORDER BY total_spent DESC
LIMIT 10;

-- Customer purchase frequency
SELECT 
    c.customer_id,
    c.name,
    COUNT(DISTINCT s.sale_id) AS num_purchases,
    MIN(s.sale_date) AS first_purchase,
    MAX(s.sale_date) AS last_purchase,
    DATEDIFF(MAX(s.sale_date), MIN(s.sale_date)) AS customer_lifetime_days
FROM CUSTOMER c
JOIN SALES s ON c.customer_id = s.customer_id
GROUP BY c.customer_id, c.name
HAVING num_purchases > 1
ORDER BY num_purchases DESC;

-- ==========================================
-- 4. SUPPLIER & PURCHASE ANALYSIS
-- ==========================================

-- Supplier performance summary
SELECT 
    sup.supplier_id,
    sup.supplier_name,
    sup.phone,
    COUNT(DISTINCT p.purchase_id) AS total_purchase_orders,
    SUM(pd.quantity) AS total_items_supplied,
    SUM(pd.quantity * pd.cost_price) AS total_purchase_value,
    ROUND(AVG(pd.cost_price), 2) AS avg_item_cost
FROM SUPPLIER sup
JOIN PURCHASE p ON sup.supplier_id = p.supplier_id
JOIN PURCHASE_DETAILS pd ON p.purchase_id = pd.purchase_id
GROUP BY sup.supplier_id, sup.supplier_name, sup.phone
ORDER BY total_purchase_value DESC;

-- Most expensive suppliers (by average cost)
SELECT 
    sup.supplier_name,
    COUNT(DISTINCT m.medicine_id) AS medicines_supplied,
    ROUND(AVG(pd.cost_price), 2) AS avg_cost_price
FROM SUPPLIER sup
JOIN PURCHASE p ON sup.supplier_id = p.supplier_id
JOIN PURCHASE_DETAILS pd ON p.purchase_id = pd.purchase_id
JOIN MEDICINES m ON pd.medicine_id = m.medicine_id
GROUP BY sup.supplier_id, sup.supplier_name
ORDER BY avg_cost_price DESC;

-- Recent purchases (last 30 days)
SELECT 
    p.purchase_id,
    sup.supplier_name,
    p.purchase_date,
    COUNT(pd.purchase_detail_id) AS items_in_order,
    SUM(pd.quantity * pd.cost_price) AS order_total
FROM PURCHASE p
JOIN SUPPLIER sup ON p.supplier_id = sup.supplier_id
JOIN PURCHASE_DETAILS pd ON p.purchase_id = pd.purchase_id
WHERE p.purchase_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
GROUP BY p.purchase_id, sup.supplier_name, p.purchase_date
ORDER BY p.purchase_date DESC;

-- ==========================================
-- 5. PROFITABILITY ANALYSIS
-- ==========================================

-- Medicine profitability analysis
SELECT 
    m.medicine_name,
    m.category,
    COUNT(DISTINCT s.sale_id) AS times_sold,
    SUM(sd.quantity) AS total_units_sold,
    ROUND(AVG(pd.cost_price), 2) AS avg_cost_price,
    ROUND(AVG(sd.price), 2) AS avg_selling_price,
    ROUND(AVG(sd.price) - AVG(pd.cost_price), 2) AS avg_profit_per_unit,
    ROUND(((AVG(sd.price) - AVG(pd.cost_price)) / AVG(pd.cost_price)) * 100, 2) AS profit_margin_percent,
    ROUND(SUM(sd.quantity * sd.price) - SUM(sd.quantity * pd.cost_price), 2) AS total_profit
FROM MEDICINES m
JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
JOIN SALES s ON sd.sale_id = s.sale_id
JOIN PURCHASE_DETAILS pd ON m.medicine_id = pd.medicine_id
GROUP BY m.medicine_id, m.medicine_name, m.category
ORDER BY total_profit DESC;

-- Overall business profitability summary
SELECT 
    SUM(sd.quantity * sd.price) AS total_revenue,
    SUM(pd.quantity * pd.cost_price) AS total_cost,
    SUM(sd.quantity * sd.price) - SUM(pd.quantity * pd.cost_price) AS total_profit,
    ROUND(((SUM(sd.quantity * sd.price) - SUM(pd.quantity * pd.cost_price)) / SUM(pd.quantity * pd.cost_price)) * 100, 2) AS overall_profit_margin_percent
FROM SALES_DETAILS sd
JOIN PURCHASE_DETAILS pd ON sd.medicine_id = pd.medicine_id;

-- ==========================================
-- 6. CATEGORY ANALYSIS
-- ==========================================

-- Sales by medicine category
SELECT 
    m.category,
    COUNT(DISTINCT m.medicine_id) AS num_medicines,
    SUM(sd.quantity) AS total_units_sold,
    SUM(sd.quantity * sd.price) AS total_revenue,
    ROUND(AVG(sd.price), 2) AS avg_selling_price
FROM MEDICINES m
JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
GROUP BY m.category
ORDER BY total_revenue DESC;

-- Stock by category
SELECT 
    m.category,
    COUNT(DISTINCT m.medicine_id) AS num_medicines,
    COALESCE(SUM(pd.quantity), 0) - COALESCE(SUM(sd.quantity), 0) AS total_stock
FROM MEDICINES m
LEFT JOIN PURCHASE_DETAILS pd ON m.medicine_id = pd.medicine_id
LEFT JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
GROUP BY m.category
ORDER BY total_stock DESC;

-- ==========================================
-- 7. TRANSACTION DETAILS
-- ==========================================

-- Detailed view of a specific sale (replace SALE_ID with actual value)
SELECT 
    s.sale_id,
    c.name AS customer_name,
    c.phone AS customer_phone,
    s.sale_date,
    m.medicine_name,
    sd.quantity,
    sd.price AS unit_price,
    sd.quantity * sd.price AS line_total
FROM SALES s
JOIN CUSTOMER c ON s.customer_id = c.customer_id
JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
JOIN MEDICINES m ON sd.medicine_id = m.medicine_id
WHERE s.sale_id = 1;  -- Change this value

-- Detailed view of a specific purchase (replace PURCHASE_ID with actual value)
SELECT 
    p.purchase_id,
    sup.supplier_name,
    sup.phone AS supplier_phone,
    p.purchase_date,
    m.medicine_name,
    pd.quantity,
    pd.cost_price AS unit_cost,
    pd.quantity * pd.cost_price AS line_total
FROM PURCHASE p
JOIN SUPPLIER sup ON p.supplier_id = sup.supplier_id
JOIN PURCHASE_DETAILS pd ON p.purchase_id = pd.purchase_id
JOIN MEDICINES m ON pd.medicine_id = m.medicine_id
WHERE p.purchase_id = 1;  -- Change this value

-- ==========================================
-- 8. USEFUL VIEWS (Create for easy access)
-- ==========================================

-- Create view for current stock levels
CREATE OR REPLACE VIEW v_current_stock AS
SELECT 
    m.medicine_id,
    m.medicine_name,
    m.category,
    m.price,
    m.expiry_date,
    COALESCE(SUM(pd.quantity), 0) AS total_purchased,
    COALESCE(SUM(sd.quantity), 0) AS total_sold,
    COALESCE(SUM(pd.quantity), 0) - COALESCE(SUM(sd.quantity), 0) AS current_stock,
    DATEDIFF(m.expiry_date, CURDATE()) AS days_until_expiry
FROM MEDICINES m
LEFT JOIN PURCHASE_DETAILS pd ON m.medicine_id = pd.medicine_id
LEFT JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
GROUP BY m.medicine_id, m.medicine_name, m.category, m.price, m.expiry_date;

-- Use the view
SELECT * FROM v_current_stock WHERE current_stock < 50;

-- ==========================================
-- END OF QUERIES
-- ==========================================
