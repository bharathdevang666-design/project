-- Schema and indices (Postgres-style) for Order Management System
-- Tables: customers, products, orders, order_items, payments

CREATE TABLE customers (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE,
  name TEXT,
  external_id TEXT,
  created_at TIMESTAMP DEFAULT now()
);
CREATE UNIQUE INDEX customers_email_uidx ON customers (email);
CREATE INDEX customers_created_at_idx ON customers (created_at DESC);
CREATE INDEX customers_external_id_idx ON customers (external_id);

CREATE TABLE products (
  id TEXT PRIMARY KEY,
  sku TEXT UNIQUE,
  name TEXT,
  category_id TEXT,
  price NUMERIC,
  inventory INT
);
CREATE UNIQUE INDEX products_sku_uidx ON products (sku);
CREATE INDEX products_category_price_idx ON products (category_id, price);
-- For text search use pg_trgm or full-text search:
-- CREATE INDEX products_name_trgm_idx ON products USING gin (name gin_trgm_ops);

CREATE TABLE orders (
  id TEXT PRIMARY KEY,
  order_number TEXT UNIQUE,
  customer_id TEXT REFERENCES customers(id),
  status TEXT,
  total_amount NUMERIC,
  created_at TIMESTAMP DEFAULT now()
);
CREATE INDEX orders_customer_id_created_idx ON orders (customer_id, created_at DESC);
CREATE INDEX orders_status_idx ON orders (status);
CREATE UNIQUE INDEX orders_order_number_uidx ON orders (order_number);

CREATE TABLE order_items (
  id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES orders(id),
  product_id TEXT REFERENCES products(id),
  quantity INT,
  unit_price NUMERIC
);
CREATE INDEX order_items_order_id_idx ON order_items (order_id);
CREATE INDEX order_items_product_id_idx ON order_items (product_id);
CREATE INDEX order_items_order_product_idx ON order_items (order_id, product_id);

CREATE TABLE payments (
  id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES orders(id),
  transaction_id TEXT UNIQUE,
  status TEXT,
  amount NUMERIC,
  paid_at TIMESTAMP
);
CREATE INDEX payments_order_id_idx ON payments (order_id);
CREATE INDEX payments_status_idx ON payments (status);
CREATE UNIQUE INDEX payments_transaction_uidx ON payments (transaction_id);
