-- 1. Tables
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    city VARCHAR(60),
    country VARCHAR(60),
    signup_date DATE NOT NULL
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    category VARCHAR(60) NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,
    stock_quantity INT NOT NULL
);

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    order_date TIMESTAMP NOT NULL,
    status VARCHAR(30) NOT NULL CHECK (status IN ('completed', 'pending', 'cancelled', 'refunded')),
    total_amount NUMERIC(12, 2) NOT NULL
);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    product_id INT REFERENCES products(product_id),
    quantity INT NOT NULL,
    price_at_purchase NUMERIC(10, 2) NOT NULL
);

-- 2. Seed Data
INSERT INTO customers (full_name, email, city, country, signup_date) VALUES
('Aarav Sharma', 'aarav@example.com', 'Kolkata', 'India', '2025-11-12'),
('Priya Verma', 'priya@example.com', 'Bengaluru', 'India', '2026-01-05'),
('Liam Chen', 'liam@example.com', 'Singapore', 'Singapore', '2026-02-18'),
('Sophia Patel', 'sophia@example.com', 'Mumbai', 'India', '2026-03-22'),
('Noah Kim', 'noah@example.com', 'Seoul', 'South Korea', '2026-04-10'),
('Maya Roy', 'maya@example.com', 'Delhi', 'India', '2026-05-03');

INSERT INTO products (name, category, unit_price, stock_quantity) VALUES
('Wireless Noise-Canceling Headphones', 'Audio', 199.99, 45),
('Mechanical Keyboard RGB', 'Accessories', 89.50, 120),
('4K IPS Monitor 27"', 'Displays', 349.00, 30),
('USB-C Studio DAC', 'Audio', 59.99, 80),
('Ergonomic Laptop Stand', 'Accessories', 39.00, 150),
('Ultra-Fast NVMe SSD 2TB', 'Storage', 149.99, 60);

INSERT INTO orders (customer_id, order_date, status, total_amount) VALUES
(1, '2026-06-10 10:15:00', 'completed', 259.98),
(2, '2026-06-14 14:30:00', 'completed', 349.00),
(3, '2026-07-02 09:00:00', 'completed', 239.49),
(1, '2026-08-19 16:45:00', 'completed', 89.50),
(4, '2026-09-05 11:20:00', 'cancelled', 199.99),
(5, '2026-10-12 18:10:00', 'completed', 498.99),
(6, '2026-11-28 13:05:00', 'pending', 128.50),
(2, '2026-12-03 19:40:00', 'completed', 149.99);

INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase) VALUES
(1, 1, 1, 199.99),
(1, 4, 1, 59.99),
(2, 3, 1, 349.00),
(3, 2, 1, 89.50),
(3, 6, 1, 149.99),
(4, 2, 1, 89.50),
(5, 1, 1, 199.99),
(6, 3, 1, 349.00),
(6, 6, 1, 149.99),
(7, 2, 1, 89.50),
(7, 5, 1, 39.00),
(8, 6, 1, 149.99);

-- 3. Create Read-Only User for the AI Agent
CREATE ROLE readonly_agent WITH LOGIN PASSWORD 'readonly_secret_123';
GRANT CONNECT ON DATABASE ecommerce_analytics TO readonly_agent;
GRANT USAGE ON SCHEMA public TO readonly_agent;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_agent;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_agent;