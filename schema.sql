DROP DATABASE IF EXISTS skincek;
CREATE DATABASE skincek CHARACTER SET utf8mb4;
USE skincek;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(60) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE scan_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  skin_type VARCHAR(40), score TINYINT,
  hydration TINYINT, oil TINYINT, acne TINYINT, glow TINYINT,
  photo_path VARCHAR(255),
  scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE TABLE products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100), category VARCHAR(40),
  skin_tags VARCHAR(80), price INT
);
CREATE TABLE routine_log (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL, step VARCHAR(60),
  period ENUM('pagi','malam'), log_date DATE,
  UNIQUE KEY uq (user_id, step, period, log_date),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
INSERT INTO products(name,category,skin_tags,price) VALUES
('Gentle Rose Cleanser','Cleanser','Kering,Normal,Berminyak',65000),
('Hydra Pink Toner','Toner','Kering,Normal',78000),
('Niacinamide 10% Serum','Serum','Berminyak,Jerawat',99000),
('Ceramide Cloud Cream','Moisturizer','Kering,Normal',112000),
('Matte Sunscreen SPF50','Sunscreen','Berminyak,Normal,Kering',89000),
('Salicylic Spot Gel','Jerawat','Jerawat,Berminyak',55000),
('Hyaluronic Dew Serum','Serum','Kering,Normal',105000),
('Clay Mask Strawberry','Masker','Berminyak,Jerawat',72000);
