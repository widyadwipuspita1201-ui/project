/*M!999999\- enable the sandbox mode */ 

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `skincek` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci */;

USE `skincek`;
DROP TABLE IF EXISTS `master_jenis_kulit`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `master_jenis_kulit` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(50) NOT NULL,
  `deskripsi` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nama` (`nama`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `master_jenis_kulit` DISABLE KEYS */;
INSERT INTO `master_jenis_kulit` VALUES
(1,'Normal','Seimbang, tidak terlalu berminyak maupun kering.'),
(2,'Kering','Terasa ketarik, mudah bersisik dan kusam.'),
(3,'Berminyak','Produksi sebum tinggi, mengkilap di seluruh wajah.'),
(4,'Kombinasi','Berminyak di T-zone, normal/kering di pipi.'),
(5,'Sensitif','Mudah kemerahan, perih, dan iritasi.');
/*!40000 ALTER TABLE `master_jenis_kulit` ENABLE KEYS */;
DROP TABLE IF EXISTS `master_masalah`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `master_masalah` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(50) NOT NULL,
  `bobot` int(11) NOT NULL DEFAULT 10,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nama` (`nama`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `master_masalah` DISABLE KEYS */;
INSERT INTO `master_masalah` VALUES
(1,'Jerawat',18),
(2,'Komedo',10),
(3,'Kulit kusam',8),
(4,'Flek hitam',12),
(5,'Kemerahan',10),
(6,'Kulit mengelupas',8);
/*!40000 ALTER TABLE `master_masalah` ENABLE KEYS */;
DROP TABLE IF EXISTS `master_produk`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `master_produk` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(100) NOT NULL,
  `kategori` varchar(30) NOT NULL,
  `jenis_kulit_id` int(11) DEFAULT NULL,
  `masalah_id` int(11) DEFAULT NULL,
  `harga` int(11) NOT NULL DEFAULT 0,
  `deskripsi` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `jenis_kulit_id` (`jenis_kulit_id`),
  KEY `masalah_id` (`masalah_id`),
  CONSTRAINT `master_produk_ibfk_1` FOREIGN KEY (`jenis_kulit_id`) REFERENCES `master_jenis_kulit` (`id`) ON DELETE SET NULL,
  CONSTRAINT `master_produk_ibfk_2` FOREIGN KEY (`masalah_id`) REFERENCES `master_masalah` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `master_produk` DISABLE KEYS */;
INSERT INTO `master_produk` VALUES
(1,'Gentle Gel Cleanser','Cleanser',NULL,NULL,55000,'Pembersih lembut untuk semua kulit.'),
(2,'Daily Sunscreen SPF 50','Sunscreen',NULL,NULL,85000,'Wajib dipakai setiap pagi.'),
(3,'Oil Control Toner','Toner',3,NULL,70000,'Mengontrol minyak berlebih.'),
(4,'Salicylic Acid Serum 2%','Serum',3,1,95000,'Membantu mengurai jerawat.'),
(5,'BHA Pore Cleanser','Cleanser',4,2,75000,'Mengangkat komedo di T-zone.'),
(6,'Hydrating Cream','Moisturizer',2,6,90000,'Melembapkan intens.'),
(7,'Hyaluronic Essence','Serum',2,NULL,120000,'Menjaga kelembapan kulit.'),
(8,'Vitamin C Brightening Serum','Serum',1,3,130000,'Mencerahkan kulit kusam.'),
(9,'Niacinamide 10% Serum','Serum',NULL,4,110000,'Memudarkan flek hitam.'),
(10,'Centella Soothing Cream','Moisturizer',5,5,105000,'Menenangkan kemerahan.'),
(11,'Fragrance-Free Toner','Toner',5,NULL,65000,'Toner bebas pewangi.'),
(12,'Clay Mask Purifying','Masker',4,1,80000,'Masker tanah liat mingguan.');
/*!40000 ALTER TABLE `master_produk` ENABLE KEYS */;
DROP TABLE IF EXISTS `master_rutinitas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `master_rutinitas` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(100) NOT NULL,
  `waktu` varchar(10) NOT NULL DEFAULT 'Pagi',
  `urutan` int(11) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `master_rutinitas` DISABLE KEYS */;
INSERT INTO `master_rutinitas` VALUES
(1,'Cuci muka dengan cleanser','Pagi',1),
(2,'Pakai toner','Pagi',2),
(3,'Serum / essence','Pagi',3),
(4,'Pelembap','Pagi',4),
(5,'Sunscreen SPF 30+','Pagi',5),
(6,'Hapus makeup / cleansing','Malam',1),
(7,'Cuci muka','Malam',2),
(8,'Serum treatment','Malam',3),
(9,'Pelembap malam','Malam',4);
/*!40000 ALTER TABLE `master_rutinitas` ENABLE KEYS */;
DROP TABLE IF EXISTS `master_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `master_user` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `password_hash` varchar(128) NOT NULL,
  `salt` varchar(32) NOT NULL,
  `role` varchar(10) NOT NULL DEFAULT 'user',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `master_user` DISABLE KEYS */;
INSERT INTO `master_user` VALUES
(1,'admin','Administrator','b12f72b915cdbbe09fc8ac7c97119b429d4c0f0d74df276f47c090084de4d582','d328a98ec2ce01aa','admin'),
(2,'siti','Siti Aulia','fd988f79fb4c9d9be055ef53c1357e0b173cbb648164f566f0513b9818e250b3','528cca3957fa9d55','user');
/*!40000 ALTER TABLE `master_user` ENABLE KEYS */;
DROP TABLE IF EXISTS `trx_analisis`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `trx_analisis` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `jenis_kulit_id` int(11) NOT NULL,
  `skor` int(11) NOT NULL,
  `catatan` varchar(255) DEFAULT NULL,
  `tanggal` varchar(19) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `jenis_kulit_id` (`jenis_kulit_id`),
  CONSTRAINT `trx_analisis_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `master_user` (`id`) ON DELETE CASCADE,
  CONSTRAINT `trx_analisis_ibfk_2` FOREIGN KEY (`jenis_kulit_id`) REFERENCES `master_jenis_kulit` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `trx_analisis` DISABLE KEYS */;
/*!40000 ALTER TABLE `trx_analisis` ENABLE KEYS */;
DROP TABLE IF EXISTS `trx_analisis_masalah`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `trx_analisis_masalah` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `analisis_id` int(11) NOT NULL,
  `masalah_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `analisis_id` (`analisis_id`),
  KEY `masalah_id` (`masalah_id`),
  CONSTRAINT `trx_analisis_masalah_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `trx_analisis` (`id`) ON DELETE CASCADE,
  CONSTRAINT `trx_analisis_masalah_ibfk_2` FOREIGN KEY (`masalah_id`) REFERENCES `master_masalah` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `trx_analisis_masalah` DISABLE KEYS */;
/*!40000 ALTER TABLE `trx_analisis_masalah` ENABLE KEYS */;
DROP TABLE IF EXISTS `trx_checkin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `trx_checkin` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `rutinitas_id` int(11) NOT NULL,
  `tanggal` varchar(10) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`,`rutinitas_id`,`tanggal`),
  KEY `rutinitas_id` (`rutinitas_id`),
  CONSTRAINT `trx_checkin_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `master_user` (`id`) ON DELETE CASCADE,
  CONSTRAINT `trx_checkin_ibfk_2` FOREIGN KEY (`rutinitas_id`) REFERENCES `master_rutinitas` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `trx_checkin` DISABLE KEYS */;
/*!40000 ALTER TABLE `trx_checkin` ENABLE KEYS */;
DROP TABLE IF EXISTS `trx_rekomendasi`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `trx_rekomendasi` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `analisis_id` int(11) NOT NULL,
  `produk_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `analisis_id` (`analisis_id`),
  KEY `produk_id` (`produk_id`),
  CONSTRAINT `trx_rekomendasi_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `trx_analisis` (`id`) ON DELETE CASCADE,
  CONSTRAINT `trx_rekomendasi_ibfk_2` FOREIGN KEY (`produk_id`) REFERENCES `master_produk` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40000 ALTER TABLE `trx_rekomendasi` DISABLE KEYS */;
/*!40000 ALTER TABLE `trx_rekomendasi` ENABLE KEYS */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

