-- Inventory Spec Database Schema
-- MySQL 8.x with InnoDB engine and foreign key constraints

-- Create database
CREATE DATABASE IF NOT EXISTS inventory_spec
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE inventory_spec;

-- Users table for authentication
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'manager', 'admin') DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role)
) ENGINE=InnoDB;

-- Suppliers table
CREATE TABLE IF NOT EXISTS suppliers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_email (email),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB;

-- Product categories table
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Products table
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(50),
    quantity INT DEFAULT 0,
    unit_price DECIMAL(10,2) DEFAULT 0.00,
    reorder_level INT DEFAULT 10,
    supplier_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL,
    INDEX idx_sku (sku),
    INDEX idx_name (name),
    INDEX idx_category (category),
    INDEX idx_quantity (quantity),
    INDEX idx_supplier (supplier_id),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB;

-- Orders table
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    supplier_id INT NOT NULL,
    status ENUM('Pending', 'Confirmed', 'Shipped', 'Delivered', 'Cancelled') DEFAULT 'Pending',
    total_amount DECIMAL(10,2) DEFAULT 0.00,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE RESTRICT,
    INDEX idx_order_number (order_number),
    INDEX idx_supplier (supplier_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB;

-- Order items table
CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT,
    INDEX idx_order (order_id),
    INDEX idx_product (product_id)
) ENGINE=InnoDB;

-- Inventory transactions table
CREATE TABLE IF NOT EXISTS inventory_transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    transaction_type ENUM('IN', 'OUT', 'ADJUSTMENT') NOT NULL,
    quantity INT NOT NULL,
    reference_type ENUM('ORDER', 'SALE', 'ADJUSTMENT', 'RETURN') NOT NULL,
    reference_id INT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by INT,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_product (product_id),
    INDEX idx_transaction_type (transaction_type),
    INDEX idx_reference (reference_type, reference_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB;

-- Insert default data
INSERT IGNORE INTO users (username, email, password_hash, role) VALUES
('admin', 'admin@inventoryspec.com', SHA2('admin123', 256), 'admin'),
('manager', 'manager@inventoryspec.com', SHA2('manager123', 256), 'manager'),
('user', 'user@inventoryspec.com', SHA2('user123', 256), 'user');

INSERT IGNORE INTO suppliers (name, contact_person, email, phone, address) VALUES
('Tech Supplies Inc.', 'John Smith', 'john@techsupplies.com', '555-0101', '123 Tech St, Silicon Valley, CA'),
('Office Depot', 'Jane Doe', 'jane@officedepot.com', '555-0102', '456 Office Ave, Business District, NY'),
('Global Electronics', 'Mike Johnson', 'mike@globalelec.com', '555-0103', '789 Electronics Blvd, Tech City, TX');

INSERT IGNORE INTO products (sku, name, description, category, quantity, unit_price, reorder_level, supplier_id) VALUES
('LAPTOP-001', 'Dell Latitude Laptop', '15-inch business laptop with Intel i7 processor', 'Electronics', 25, 899.99, 5, 1),
('MOUSE-001', 'Wireless Optical Mouse', 'Ergonomic wireless mouse with precision tracking', 'Electronics', 50, 29.99, 10, 1),
('PAPER-001', 'A4 Printer Paper', '500 sheets of high-quality printer paper', 'Office Supplies', 100, 12.99, 20, 2),
('PEN-001', 'Blue Ballpoint Pens', 'Pack of 12 blue ballpoint pens', 'Office Supplies', 200, 8.99, 50, 2);

-- Create views for common queries
CREATE OR REPLACE VIEW v_product_summary AS
SELECT 
    p.id,
    p.sku,
    p.name,
    p.category,
    p.quantity,
    p.unit_price,
    p.reorder_level,
    (p.quantity * p.unit_price) as total_value,
    s.name as supplier_name,
    CASE 
        WHEN p.quantity = 0 THEN 'Out of Stock'
        WHEN p.quantity < p.reorder_level THEN 'Low Stock'
        ELSE 'In Stock'
    END as stock_status
FROM products p
LEFT JOIN suppliers s ON p.supplier_id = s.id
WHERE p.is_active = TRUE;

CREATE OR REPLACE VIEW v_low_stock_products AS
SELECT 
    p.*,
    s.name as supplier_name,
    s.contact_person,
    s.email,
    s.phone
FROM products p
LEFT JOIN suppliers s ON p.supplier_id = s.id
WHERE p.quantity <= p.reorder_level AND p.is_active = TRUE;

CREATE OR REPLACE VIEW v_order_summary AS
SELECT 
    o.id,
    o.order_number,
    o.status,
    o.total_amount,
    o.created_at,
    s.name as supplier_name,
    s.contact_person,
    s.email,
    s.phone,
    COUNT(oi.id) as item_count
FROM orders o
JOIN suppliers s ON o.supplier_id = s.id
LEFT JOIN order_items oi ON o.id = oi.order_id
GROUP BY o.id;

-- Create stored procedures
DELIMITER //

-- Procedure to add product with inventory transaction
CREATE PROCEDURE AddProduct(
    IN p_sku VARCHAR(50),
    IN p_name VARCHAR(200),
    IN p_description TEXT,
    IN p_category VARCHAR(50),
    IN p_quantity INT,
    IN p_unit_price DECIMAL(10,2),
    IN p_reorder_level INT,
    IN p_supplier_id INT,
    IN p_user_id INT
)
BEGIN
    DECLARE product_id INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    
    START TRANSACTION;
    
    -- Insert product
    INSERT INTO products (sku, name, description, category, quantity, unit_price, reorder_level, supplier_id)
    VALUES (p_sku, p_name, p_description, p_category, p_quantity, p_unit_price, p_reorder_level, p_supplier_id);
    
    SET product_id = LAST_INSERT_ID();
    
    -- Add inventory transaction if quantity > 0
    IF p_quantity > 0 THEN
        INSERT INTO inventory_transactions (product_id, transaction_type, quantity, reference_type, reference_id, created_by)
        VALUES (product_id, 'IN', p_quantity, 'ADJUSTMENT', product_id, p_user_id);
    END IF;
    
    COMMIT;
END //

-- Procedure to update product quantity
CREATE PROCEDURE UpdateProductQuantity(
    IN p_product_id INT,
    IN p_quantity_change INT,
    IN p_transaction_type ENUM('IN', 'OUT', 'ADJUSTMENT'),
    IN p_reference_type ENUM('ORDER', 'SALE', 'ADJUSTMENT', 'RETURN'),
    IN p_reference_id INT,
    IN p_notes TEXT,
    IN p_user_id INT
)
BEGIN
    DECLARE current_quantity INT;
    DECLARE new_quantity INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    
    START TRANSACTION;
    
    -- Get current quantity
    SELECT quantity INTO current_quantity FROM products WHERE id = p_product_id;
    
    -- Calculate new quantity
    IF p_transaction_type = 'IN' THEN
        SET new_quantity = current_quantity + p_quantity_change;
    ELSEIF p_transaction_type = 'OUT' THEN
        SET new_quantity = current_quantity - p_quantity_change;
    ELSE
        SET new_quantity = p_quantity_change;
    END IF;
    
    -- Update product quantity
    UPDATE products SET quantity = new_quantity, updated_at = CURRENT_TIMESTAMP WHERE id = p_product_id;
    
    -- Add inventory transaction
    INSERT INTO inventory_transactions (product_id, transaction_type, quantity, reference_type, reference_id, notes, created_by)
    VALUES (p_product_id, p_transaction_type, ABS(p_quantity_change), p_reference_type, p_reference_id, p_notes, p_user_id);
    
    COMMIT;
END //

-- Procedure to get low stock report
CREATE PROCEDURE GetLowStockReport()
BEGIN
    SELECT 
        p.sku,
        p.name,
        p.category,
        p.quantity,
        p.reorder_level,
        p.unit_price,
        (p.quantity * p.unit_price) as current_value,
        s.name as supplier_name,
        s.contact_person,
        s.email,
        s.phone
    FROM products p
    LEFT JOIN suppliers s ON p.supplier_id = s.id
    WHERE p.quantity <= p.reorder_level AND p.is_active = TRUE
    ORDER BY p.quantity ASC;
END //

-- Procedure to get inventory value summary
CREATE PROCEDURE GetInventoryValueSummary()
BEGIN
    SELECT 
        COUNT(*) as total_products,
        SUM(quantity) as total_quantity,
        SUM(quantity * unit_price) as total_value,
        AVG(unit_price) as avg_unit_price,
        COUNT(CASE WHEN quantity = 0 THEN 1 END) as out_of_stock,
        COUNT(CASE WHEN quantity < reorder_level THEN 1 END) as low_stock
    FROM products
    WHERE is_active = TRUE;
END //

DELIMITER ;

-- Create triggers
DELIMITER //

-- Trigger to update product updated_at timestamp
CREATE TRIGGER tr_products_update
BEFORE UPDATE ON products
FOR EACH ROW
SET NEW.updated_at = CURRENT_TIMESTAMP;

-- Trigger to update supplier updated_at timestamp
CREATE TRIGGER tr_suppliers_update
BEFORE UPDATE ON suppliers
FOR EACH ROW
SET NEW.updated_at = CURRENT_TIMESTAMP;

-- Trigger to update order updated_at timestamp
CREATE TRIGGER tr_orders_update
BEFORE UPDATE ON orders
FOR EACH ROW
SET NEW.updated_at = CURRENT_TIMESTAMP;

-- Trigger to validate product quantity
CREATE TRIGGER tr_products_quantity_check
BEFORE UPDATE ON products
FOR EACH ROW
BEGIN
    IF NEW.quantity < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Product quantity cannot be negative';
    END IF;
END //

DELIMITER ;

-- Create indexes for better performance
CREATE INDEX idx_products_category_quantity ON products(category, quantity);
CREATE INDEX idx_products_supplier_active ON products(supplier_id, is_active);
CREATE INDEX idx_orders_supplier_status ON orders(supplier_id, status);
CREATE INDEX idx_inventory_transactions_product_date ON inventory_transactions(product_id, created_at);
CREATE INDEX idx_users_role_active ON users(role, is_active);
