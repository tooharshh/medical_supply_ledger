-- 10. ALTER ORDERS: Add order_status column
ALTER TABLE ORDERS
ADD COLUMN order_status ENUM('Pending', 'Fulfilled', 'Cancelled') NOT NULL DEFAULT 'Pending';
