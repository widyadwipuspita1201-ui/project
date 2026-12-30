CREATE DATABASE IF NOT EXISTS rezky_laundry_app;
USE rezky_laundry_app;
CREATE TABLE pengguna (id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(40) NOT NULL UNIQUE, salt CHAR(32) NOT NULL, sandi CHAR(64) NOT NULL);
CREATE TABLE pelanggan (id INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(80) NOT NULL, telepon VARCHAR(20) NOT NULL, alamat VARCHAR(150));
CREATE TABLE layanan (id INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(60) NOT NULL, harga INT NOT NULL, satuan VARCHAR(10) NOT NULL DEFAULT 'kg');
CREATE TABLE transaksi (id INT AUTO_INCREMENT PRIMARY KEY, pelanggan_id INT NOT NULL, tanggal DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  total INT NOT NULL, status ENUM('Menunggu','Diproses','Selesai','Sudah Diambil') NOT NULL DEFAULT 'Menunggu',
  FOREIGN KEY (pelanggan_id) REFERENCES pelanggan(id));
CREATE TABLE detail_transaksi (id INT AUTO_INCREMENT PRIMARY KEY, transaksi_id INT NOT NULL, layanan_id INT NOT NULL,
  jumlah DECIMAL(8,2) NOT NULL, harga INT NOT NULL, subtotal INT NOT NULL,
  FOREIGN KEY (transaksi_id) REFERENCES transaksi(id), FOREIGN KEY (layanan_id) REFERENCES layanan(id));
CREATE TABLE pembayaran (id INT AUTO_INCREMENT PRIMARY KEY, transaksi_id INT NOT NULL, jumlah INT NOT NULL, metode VARCHAR(20) NOT NULL,
  tanggal DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (transaksi_id) REFERENCES transaksi(id));
CREATE TABLE pengaturan (id INT PRIMARY KEY, nama_usaha VARCHAR(80), alamat VARCHAR(150), telepon VARCHAR(20));
INSERT INTO pengaturan VALUES (1,'Rezky Laundry','','');
INSERT INTO layanan (nama,harga) VALUES ('Cuci Setrika',7000),('Setrika',5000),('Cuci Lipat',6000);
