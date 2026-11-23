CREATE TABLE Customer (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE);
CREATE TABLE "Order" (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES Customer(id), placed_on DATE);
CREATE TABLE Product (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE OrderLine (order_id INT, product_id INT, qty INT,
  PRIMARY KEY (order_id, product_id),
  FOREIGN KEY (order_id) REFERENCES "Order"(id),
  FOREIGN KEY (product_id) REFERENCES Product(id));
INSERT INTO Customer VALUES (1,'Ann','a@x'),(2,'Bo','b@x');
INSERT INTO "Order" VALUES (10,1,NULL),(11,1,NULL),(12,2,NULL);
INSERT INTO Product VALUES (5,'pen'),(6,'ink');
INSERT INTO OrderLine VALUES (10,5,1),(11,6,2);
