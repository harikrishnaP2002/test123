-- Run in Turso dashboard: Database -> SQL console -> paste and execute
-- Or: python migrate_to_turso.py --token YOUR_TOKEN

CREATE TABLE IF NOT EXISTS shop_master (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    shop_name VARCHAR(200) NOT NULL,
    shop_place VARCHAR(200) NOT NULL,
    owner_name VARCHAR(200),
    phone_number VARCHAR(20),
    is_active BOOLEAN,
    created_at DATETIME,
    updated_at DATETIME
);

CREATE TABLE IF NOT EXISTS product_master (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    product_name VARCHAR(200) NOT NULL,
    product_code VARCHAR(50),
    product_description TEXT,
    product_category VARCHAR(100),
    unit_of_measure VARCHAR(20),
    is_active BOOLEAN,
    created_at DATETIME,
    updated_at DATETIME,
    UNIQUE (product_name),
    UNIQUE (product_code)
);

CREATE TABLE IF NOT EXISTS shop_product_link (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    shop_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    amount NUMERIC(10, 2),
    is_active BOOLEAN,
    created_at DATETIME,
    updated_at DATETIME,
    FOREIGN KEY(shop_id) REFERENCES shop_master (id),
    FOREIGN KEY(product_id) REFERENCES product_master (id),
    CONSTRAINT unique_shop_product UNIQUE (shop_id, product_id)
);

CREATE TABLE IF NOT EXISTS shop_product_price_link (
    id INTEGER NOT NULL PRIMARY KEY,
    shop_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    sale_date DATE NOT NULL,
    quantity_sold INTEGER,
    total_amount NUMERIC(10, 2),
    notes TEXT,
    created_at DATETIME,
    updated_at DATETIME,
    FOREIGN KEY(shop_id) REFERENCES shop_master (id),
    FOREIGN KEY(product_id) REFERENCES product_master (id)
);

CREATE TABLE IF NOT EXISTS log_master (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    table_name VARCHAR(100) NOT NULL,
    record_id INTEGER NOT NULL,
    action VARCHAR(20) NOT NULL,
    old_data TEXT,
    new_data TEXT,
    user VARCHAR(100),
    created_at DATETIME
);
