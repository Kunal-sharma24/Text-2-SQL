import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "ecommerce.db"


def seed_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.executescript(
        """
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            customer_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            city TEXT,
            country TEXT,
            created_at TEXT
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock_quantity INTEGER NOT NULL
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            order_date TEXT NOT NULL,
            order_status TEXT NOT NULL,
            order_amount REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
        """
    )

    customers = [
        (1, "Aarav Sharma", "aarav@example.com", "Kolkata", "India", "2025-01-10"),
        (2, "Priya Patel", "priya@example.com", "Mumbai", "India", "2025-02-14"),
        (3, "Rohan Verma", "rohan@example.com", "Delhi", "India", "2025-03-05"),
        (4, "Sneha Nair", "sneha@example.com", "Bengaluru", "India", "2025-04-20"),
        (5, "Vikram Singh", "vikram@example.com", "Pune", "India", "2025-05-12"),
    ]

    products = [
        (101, "Wireless Headphones", "Electronics", 299.99, 50),
        (102, "Mechanical Keyboard", "Electronics", 149.99, 80),
        (103, "Ergonomic Chair", "Furniture", 450.00, 20),
        (104, "Running Shoes", "Apparel", 120.00, 100),
        (105, "Stainless Steel Bottle", "Home", 35.00, 200),
    ]

    orders = [
        (1001, 1, "Aarav Sharma", "2026-01-15", "completed", 599.98),
        (1002, 1, "Aarav Sharma", "2026-02-20", "completed", 450.00),
        (1003, 2, "Priya Patel", "2026-03-10", "completed", 299.99),
        (1004, 2, "Priya Patel", "2026-04-05", "pending", 149.99),
        (1005, 3, "Rohan Verma", "2026-05-18", "completed", 1200.00),
        (1006, 4, "Sneha Nair", "2026-06-22", "completed", 240.00),
        (1007, 5, "Vikram Singh", "2026-07-30", "cancelled", 450.00),
        (1008, 1, "Aarav Sharma", "2026-08-12", "completed", 185.00),
    ]

    order_items = [
        (1, 1001, 101, 2, 299.99),
        (2, 1002, 103, 1, 450.00),
        (3, 1003, 101, 1, 299.99),
        (4, 1004, 102, 1, 149.99),
        (5, 1005, 103, 2, 450.00),
        (6, 1005, 102, 2, 150.00),
        (7, 1006, 104, 2, 120.00),
        (8, 1007, 103, 1, 450.00),
        (9, 1008, 102, 1, 149.99),
        (10, 1008, 105, 1, 35.01),
    ]

    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?)", customers)
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", products)
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", orders)
    cursor.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", order_items)

    conn.commit()
    conn.close()
    print(f"Seeded {DB_PATH} successfully ({len(orders)} orders).")


if __name__ == "__main__":
    seed_database()