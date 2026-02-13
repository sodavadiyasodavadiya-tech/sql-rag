-- ============================================
-- MySQL Database Setup for Multilingual Chatbot
-- ============================================

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS task6 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE task6;

-- ============================================
-- Chat History Table (Required)
-- ============================================
CREATE TABLE IF NOT EXISTS chat_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    user_id VARCHAR(255) DEFAULT 'anonymous',
    role ENUM('user', 'assistant') NOT NULL,
    message TEXT NOT NULL,
    detected_language VARCHAR(10),
    sql_query TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session_id (session_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Sample Tables for Testing
-- ============================================

-- Employees Table
CREATE TABLE IF NOT EXISTS employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    hire_date DATE NOT NULL,
    job_title VARCHAR(100),
    salary DECIMAL(10, 2),
    department VARCHAR(50),
    manager_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    supplier VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sales Table
CREATE TABLE IF NOT EXISTS sales (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    employee_id INT,
    quantity INT NOT NULL,
    sale_amount DECIMAL(10, 2) NOT NULL,
    sale_date DATE NOT NULL,
    customer_name VARCHAR(100),
    payment_method ENUM('Cash', 'Card', 'UPI', 'Net Banking') DEFAULT 'Cash',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Sample Data Insertion
-- ============================================

-- Insert sample employees
INSERT INTO employees (first_name, last_name, email, phone, hire_date, job_title, salary, department) VALUES
('Rajesh', 'Kumar', 'rajesh.kumar@company.com', '9876543210', '2020-01-15', 'Software Engineer', 75000.00, 'IT'),
('Priya', 'Sharma', 'priya.sharma@company.com', '9876543211', '2019-03-20', 'Senior Developer', 95000.00, 'IT'),
('Amit', 'Patel', 'amit.patel@company.com', '9876543212', '2021-06-10', 'Data Analyst', 65000.00, 'Analytics'),
('Sneha', 'Desai', 'sneha.desai@company.com', '9876543213', '2020-08-25', 'HR Manager', 80000.00, 'HR'),
('Vikram', 'Singh', 'vikram.singh@company.com', '9876543214', '2018-11-30', 'Sales Manager', 85000.00, 'Sales');

-- Insert sample products
INSERT INTO products (product_name, category, price, stock_quantity, supplier, description) VALUES
('Laptop Dell XPS 15', 'Electronics', 125000.00, 25, 'Dell India', 'High-performance laptop for professionals'),
('iPhone 14 Pro', 'Electronics', 135000.00, 15, 'Apple India', 'Latest iPhone with advanced camera'),
('Samsung Galaxy S23', 'Electronics', 89000.00, 30, 'Samsung India', 'Premium Android smartphone'),
('Office Chair Premium', 'Furniture', 15000.00, 50, 'Furniture World', 'Ergonomic office chair'),
('Wireless Mouse Logitech', 'Accessories', 1500.00, 100, 'Logitech', 'Wireless mouse with precision tracking'),
('Mechanical Keyboard', 'Accessories', 5500.00, 40, 'Corsair', 'RGB mechanical gaming keyboard'),
('Monitor 27 inch 4K', 'Electronics', 35000.00, 20, 'LG Electronics', '4K UHD monitor for professionals'),
('Desk Lamp LED', 'Furniture', 2500.00, 60, 'Philips', 'Adjustable LED desk lamp');

-- Insert sample sales
INSERT INTO sales (product_id, employee_id, quantity, sale_amount, sale_date, customer_name, payment_method) VALUES
(1, 5, 2, 250000.00, '2024-01-15', 'Tech Solutions Pvt Ltd', 'Net Banking'),
(2, 5, 1, 135000.00, '2024-01-20', 'Rahul Verma', 'Card'),
(3, 5, 3, 267000.00, '2024-02-05', 'Mobile Store', 'UPI'),
(4, 5, 5, 75000.00, '2024-02-10', 'Office Supplies Co', 'Net Banking'),
(5, 5, 10, 15000.00, '2024-02-15', 'Various Customers', 'Cash'),
(6, 5, 4, 22000.00, '2024-03-01', 'Gaming Zone', 'Card'),
(7, 5, 2, 70000.00, '2024-03-10', 'Design Studio', 'Net Banking'),
(8, 5, 8, 20000.00, '2024-03-15', 'Various Customers', 'UPI');

-- ============================================
-- Verify Installation
-- ============================================

-- Show all tables
SHOW TABLES;

-- Show table structures
DESCRIBE chat_history;
DESCRIBE employees;
DESCRIBE products;
DESCRIBE sales;

-- Show sample data counts
SELECT 'Employees' AS table_name, COUNT(*) AS record_count FROM employees
UNION ALL
SELECT 'Products', COUNT(*) FROM products
UNION ALL
SELECT 'Sales', COUNT(*) FROM sales;

-- ============================================
-- Useful Queries for Testing
-- ============================================

-- Total sales amount
-- SELECT SUM(sale_amount) AS total_sales FROM sales;

-- Products by category
-- SELECT category, COUNT(*) AS product_count FROM products GROUP BY category;

-- Employee count by department
-- SELECT department, COUNT(*) AS employee_count FROM employees GROUP BY department;

-- Top selling products
-- SELECT p.product_name, SUM(s.quantity) AS total_sold, SUM(s.sale_amount) AS revenue
-- FROM sales s
-- JOIN products p ON s.product_id = p.product_id
-- GROUP BY p.product_id
-- ORDER BY total_sold DESC;
