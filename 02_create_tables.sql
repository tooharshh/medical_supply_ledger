-- 02_create_tables.sql
USE medical_supply_ledger;

-- 1. PHARMACY
CREATE TABLE PHARMACY (
    pharmacy_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    password VARCHAR(255) NOT NULL
);

-- 2. SUPPLIER
CREATE TABLE SUPPLIER (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT
);

-- 3. MEDICINES
-- stock_quantity is derived (Total Purchased - Total Sold), so it is not stored here to maintain 3NF.
CREATE TABLE MEDICINES (
    medicine_id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10, 2) NOT NULL, -- Selling Price
    expiry_date DATE
);

-- 4. CUSTOMER
CREATE TABLE CUSTOMER (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20)
);

-- 5. SALES
-- total_amount is derived from SALES_DETAILS, not stored.
CREATE TABLE SALES (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES CUSTOMER(customer_id)
);

-- 6. SALES_DETAILS
CREATE TABLE SALES_DETAILS (
    sale_detail_id INT AUTO_INCREMENT PRIMARY KEY,
    sale_id INT NOT NULL,
    medicine_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL, -- Price at the time of sale
    FOREIGN KEY (sale_id) REFERENCES SALES(sale_id),
    FOREIGN KEY (medicine_id) REFERENCES MEDICINES(medicine_id)
);

-- 7. PURCHASE
-- total_amount is derived from PURCHASE_DETAILS, not stored.
CREATE TABLE PURCHASE (
    purchase_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_id INT,
    purchase_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES SUPPLIER(supplier_id)
);

-- 8. PURCHASE_DETAILS
CREATE TABLE PURCHASE_DETAILS (
    purchase_detail_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_id INT NOT NULL,
    medicine_id INT NOT NULL,
    quantity INT NOT NULL,
    cost_price DECIMAL(10, 2) NOT NULL, -- Buying Price
    FOREIGN KEY (purchase_id) REFERENCES PURCHASE(purchase_id),
    FOREIGN KEY (medicine_id) REFERENCES MEDICINES(medicine_id)
);

-- ==========================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- ==========================================

-- Index on frequently queried fields
CREATE INDEX idx_medicine_category ON MEDICINES(category);
CREATE INDEX idx_medicine_expiry ON MEDICINES(expiry_date);
CREATE INDEX idx_sales_date ON SALES(sale_date);
CREATE INDEX idx_purchase_date ON PURCHASE(purchase_date);
CREATE INDEX idx_customer_phone ON CUSTOMER(phone);
CREATE INDEX idx_supplier_name ON SUPPLIER(supplier_name);

-- Composite indexes for common join operations
CREATE INDEX idx_sales_details_medicine ON SALES_DETAILS(medicine_id, sale_id);
CREATE INDEX idx_purchase_details_medicine ON PURCHASE_DETAILS(medicine_id, purchase_id);
