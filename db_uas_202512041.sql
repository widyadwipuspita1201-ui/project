-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: db_rezky_laundry
-- ------------------------------------------------------
-- Server version	10.4.32-MariaDB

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

--
-- Table structure for table `detail_transaksi`
--

DROP TABLE IF EXISTS `detail_transaksi`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `detail_transaksi` (
  `id_detail` int(11) NOT NULL AUTO_INCREMENT,
  `id_transaksi` int(11) NOT NULL,
  `id_layanan` int(11) NOT NULL,
  `berat_kg` decimal(8,2) NOT NULL,
  `harga_per_kg` decimal(10,2) NOT NULL,
  `subtotal` decimal(12,2) NOT NULL,
  PRIMARY KEY (`id_detail`),
  KEY `fk_detail_transaksi` (`id_transaksi`),
  KEY `fk_detail_layanan` (`id_layanan`),
  CONSTRAINT `fk_detail_layanan` FOREIGN KEY (`id_layanan`) REFERENCES `layanan` (`id_layanan`) ON UPDATE CASCADE,
  CONSTRAINT `fk_detail_transaksi` FOREIGN KEY (`id_transaksi`) REFERENCES `transaksi` (`id_transaksi`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `chk_berat_kg` CHECK (`berat_kg` > 0),
  CONSTRAINT `chk_harga_detail` CHECK (`harga_per_kg` > 0),
  CONSTRAINT `chk_subtotal` CHECK (`subtotal` >= 0)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `detail_transaksi`
--

LOCK TABLES `detail_transaksi` WRITE;
/*!40000 ALTER TABLE `detail_transaksi` DISABLE KEYS */;
INSERT INTO `detail_transaksi` VALUES (1,1,1,18.00,9000.00,162000.00),(2,2,1,16.00,8000.00,128000.00),(3,3,1,17.00,9000.00,153000.00),(4,4,1,5.00,9000.00,45000.00),(5,5,2,4.00,7000.00,28000.00),(6,6,2,8.00,7000.00,56000.00),(7,7,3,3.00,6000.00,18000.00),(8,8,1,7.00,9000.00,63000.00),(9,9,2,6.00,7000.00,42000.00),(10,10,3,6.00,6000.00,36000.00);
/*!40000 ALTER TABLE `detail_transaksi` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `karyawan`
--

DROP TABLE IF EXISTS `karyawan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `karyawan` (
  `id_karyawan` int(11) NOT NULL AUTO_INCREMENT,
  `nama_karyawan` varchar(100) NOT NULL,
  `no_hp` varchar(20) NOT NULL DEFAULT '-',
  `jabatan` varchar(50) NOT NULL,
  PRIMARY KEY (`id_karyawan`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `karyawan`
--

LOCK TABLES `karyawan` WRITE;
/*!40000 ALTER TABLE `karyawan` DISABLE KEYS */;
INSERT INTO `karyawan` VALUES (1,'Muhammad Rizky','-','Operator Laundry'),(2,'Nurul Hidayah','-','Operator Laundry'),(3,'Ahmad Fauzan','-','Operator Laundry'),(4,'Siti Rahmawati','-','Admin'),(5,'Dian Puspita','-','Operator Laundry'),(6,'Andi Firmansyah','-','Admin'),(7,'Fitriani','-','Operator Laundry'),(8,'Rudi Hartono','-','Kurir'),(9,'Putri Amelia','-','Operator Laundry'),(10,'Dewi Anggraini','-','Admin');
/*!40000 ALTER TABLE `karyawan` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `layanan`
--

DROP TABLE IF EXISTS `layanan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `layanan` (
  `id_layanan` int(11) NOT NULL AUTO_INCREMENT,
  `nama_layanan` varchar(50) NOT NULL,
  `harga_per_kg` decimal(10,2) NOT NULL,
  `keterangan` varchar(100) NOT NULL DEFAULT '-',
  PRIMARY KEY (`id_layanan`),
  UNIQUE KEY `uq_nama_layanan` (`nama_layanan`),
  CONSTRAINT `chk_harga_layanan` CHECK (`harga_per_kg` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `layanan`
--

LOCK TABLES `layanan` WRITE;
/*!40000 ALTER TABLE `layanan` DISABLE KEYS */;
INSERT INTO `layanan` VALUES (1,'Cuci Kering',9000.00,'Layanan cuci kering pakaian'),(2,'Cuci Setrika',7000.00,'Layanan cuci dan setrika pakaian'),(3,'Setrika Saja',6000.00,'Layanan setrika pakaian'),(4,'Cuci Express',9000.00,'Layanan cuci cepat'),(5,'Cuci Bed Cover',7000.00,'Layanan pencucian bed cover'),(6,'Cuci Selimut',6000.00,'Layanan pencucian selimut'),(7,'Cuci Sepatu',9000.00,'Layanan pencucian sepatu'),(8,'Cuci Karpet',7000.00,'Layanan pencucian karpet'),(9,'Cuci Boneka',6000.00,'Layanan pencucian boneka'),(10,'Laundry Satuan',9000.00,'Layanan laundry per satuan');
/*!40000 ALTER TABLE `layanan` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pelanggan`
--

DROP TABLE IF EXISTS `pelanggan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pelanggan` (
  `id_pelanggan` int(11) NOT NULL AUTO_INCREMENT,
  `nama_pelanggan` varchar(100) NOT NULL,
  `no_hp` varchar(20) NOT NULL DEFAULT '-',
  `alamat` text NOT NULL,
  PRIMARY KEY (`id_pelanggan`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pelanggan`
--

LOCK TABLES `pelanggan` WRITE;
/*!40000 ALTER TABLE `pelanggan` DISABLE KEYS */;
INSERT INTO `pelanggan` VALUES (1,'Andi Saputra','-','Tanjung Limau'),(2,'Siti Aminah','-','Tanjung Limau'),(3,'Rina Wati','-','Tanjung Limau'),(5,'Dewi Lestari','-','Jl. Thamrin, Tanjung Limau'),(6,'Budi Santoso','-','Tanjung Limau'),(7,'Nur Aisyah','-','Bontang Utara'),(8,'Ahmad Fauzi','-','Bontang Selatan'),(9,'Fitri Handayani','-','Gunung Elai'),(10,'Rizky Pratama','-','Lok Tuan'),(11,'Putri Maharani','-','Berbas'),(12,'Indah Permata','-','Api-Api'),(15,'Pelanggan Uji Video','-','Bontang');
/*!40000 ALTER TABLE `pelanggan` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pembayaran`
--

DROP TABLE IF EXISTS `pembayaran`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pembayaran` (
  `id_pembayaran` int(11) NOT NULL AUTO_INCREMENT,
  `id_transaksi` int(11) NOT NULL,
  `tanggal_bayar` date NOT NULL,
  `jumlah_bayar` decimal(12,2) NOT NULL,
  `metode_pembayaran` varchar(30) NOT NULL DEFAULT 'Tunai',
  PRIMARY KEY (`id_pembayaran`),
  KEY `id_transaksi` (`id_transaksi`),
  CONSTRAINT `pembayaran_ibfk_1` FOREIGN KEY (`id_transaksi`) REFERENCES `transaksi` (`id_transaksi`),
  CONSTRAINT `chk_jumlah_bayar` CHECK (`jumlah_bayar` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pembayaran`
--

LOCK TABLES `pembayaran` WRITE;
/*!40000 ALTER TABLE `pembayaran` DISABLE KEYS */;
INSERT INTO `pembayaran` VALUES (1,1,'2026-12-03',162000.00,'Tunai'),(2,2,'2026-12-04',128000.00,'Tunai'),(3,3,'2026-12-05',153000.00,'Tunai'),(4,4,'2026-12-06',45000.00,'Tunai'),(5,5,'2026-12-07',28000.00,'Transfer'),(6,6,'2026-12-08',56000.00,'Tunai'),(7,7,'2026-12-09',18000.00,'Tunai'),(8,8,'2026-12-10',63000.00,'Transfer'),(9,9,'2026-12-11',42000.00,'Tunai'),(10,10,'2026-12-12',36000.00,'Transfer');
/*!40000 ALTER TABLE `pembayaran` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pengantaran`
--

DROP TABLE IF EXISTS `pengantaran`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pengantaran` (
  `id_pengantaran` int(11) NOT NULL AUTO_INCREMENT,
  `id_transaksi` int(11) NOT NULL,
  `jenis_layanan` enum('Jemput','Antar') NOT NULL,
  `alamat_pengantaran` text NOT NULL,
  `status_pengantaran` enum('Menunggu','Dalam Perjalanan','Selesai') DEFAULT 'Menunggu',
  `biaya` decimal(10,2) NOT NULL DEFAULT 0.00,
  PRIMARY KEY (`id_pengantaran`),
  KEY `id_transaksi` (`id_transaksi`),
  CONSTRAINT `pengantaran_ibfk_1` FOREIGN KEY (`id_transaksi`) REFERENCES `transaksi` (`id_transaksi`),
  CONSTRAINT `chk_biaya_pengantaran` CHECK (`biaya` >= 0)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pengantaran`
--

LOCK TABLES `pengantaran` WRITE;
/*!40000 ALTER TABLE `pengantaran` DISABLE KEYS */;
INSERT INTO `pengantaran` VALUES (1,1,'Antar','Tanjung Limau','Selesai',0.00),(2,2,'Jemput','Tanjung Limau','Selesai',0.00),(3,3,'Antar','Tanjung Limau','Selesai',0.00),(4,4,'Jemput','Jl. Thamrin, Tanjung Limau','Selesai',0.00),(5,5,'Antar','Tanjung Limau','Selesai',0.00),(6,6,'Jemput','Bontang Utara','Selesai',0.00),(7,7,'Antar','Bontang Selatan','Selesai',0.00),(8,8,'Jemput','Gunung Elai','Dalam Perjalanan',0.00),(9,9,'Antar','Lok Tuan','Menunggu',0.00),(10,10,'Jemput','Berbas','Menunggu',0.00);
/*!40000 ALTER TABLE `pengantaran` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `transaksi`
--

DROP TABLE IF EXISTS `transaksi`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `transaksi` (
  `id_transaksi` int(11) NOT NULL AUTO_INCREMENT,
  `id_pelanggan` int(11) NOT NULL,
  `id_karyawan` int(11) NOT NULL,
  `tanggal_masuk` date NOT NULL,
  `tanggal_selesai` date NOT NULL DEFAULT '2000-01-01',
  `status_laundry` enum('Menunggu','Diproses','Selesai','Sudah Diambil') DEFAULT 'Menunggu',
  `total_biaya` decimal(12,2) NOT NULL DEFAULT 0.00,
  PRIMARY KEY (`id_transaksi`),
  KEY `fk_transaksi_pelanggan` (`id_pelanggan`),
  KEY `fk_transaksi_karyawan` (`id_karyawan`),
  CONSTRAINT `fk_transaksi_karyawan` FOREIGN KEY (`id_karyawan`) REFERENCES `karyawan` (`id_karyawan`) ON UPDATE CASCADE,
  CONSTRAINT `fk_transaksi_pelanggan` FOREIGN KEY (`id_pelanggan`) REFERENCES `pelanggan` (`id_pelanggan`) ON UPDATE CASCADE,
  CONSTRAINT `chk_total_biaya` CHECK (`total_biaya` >= 0)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `transaksi`
--

LOCK TABLES `transaksi` WRITE;
/*!40000 ALTER TABLE `transaksi` DISABLE KEYS */;
INSERT INTO `transaksi` VALUES (1,1,1,'2026-12-01','2026-12-03','Sudah Diambil',162000.00),(2,2,1,'2026-12-02','2026-12-04','Selesai',128000.00),(3,3,1,'2026-12-03','2026-12-05','Selesai',153000.00),(4,5,1,'2026-12-04','2026-12-06','Sudah Diambil',45000.00),(5,6,2,'2026-12-05','2026-12-07','Sudah Diambil',28000.00),(6,7,3,'2026-12-06','2026-12-08','Selesai',56000.00),(7,8,4,'2026-12-07','2026-12-09','Selesai',18000.00),(8,9,5,'2026-12-08','2026-12-10','Diproses',63000.00),(9,10,6,'2026-12-09','2026-12-11','Menunggu',42000.00),(10,11,7,'2026-12-10','2026-12-12','Menunggu',36000.00);
/*!40000 ALTER TABLE `transaksi` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Temporary table structure for view `v_rekap_pembayaran`
--

DROP TABLE IF EXISTS `v_rekap_pembayaran`;
/*!50001 DROP VIEW IF EXISTS `v_rekap_pembayaran`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8;
/*!50001 CREATE VIEW `v_rekap_pembayaran` AS SELECT
 1 AS `id_transaksi`,
  1 AS `nama_pelanggan`,
  1 AS `total_biaya`,
  1 AS `total_dibayar`,
  1 AS `sisa_tagihan`,
  1 AS `status_bayar` */;
SET character_set_client = @saved_cs_client;

--
-- Dumping routines for database 'db_rezky_laundry'
--

--
-- Final view structure for view `v_rekap_pembayaran`
--

/*!50001 DROP VIEW IF EXISTS `v_rekap_pembayaran`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_rekap_pembayaran` AS select `t`.`id_transaksi` AS `id_transaksi`,`p`.`nama_pelanggan` AS `nama_pelanggan`,`t`.`total_biaya` AS `total_biaya`,coalesce(sum(`pb`.`jumlah_bayar`),0) AS `total_dibayar`,`t`.`total_biaya` - coalesce(sum(`pb`.`jumlah_bayar`),0) AS `sisa_tagihan`,case when coalesce(sum(`pb`.`jumlah_bayar`),0) >= `t`.`total_biaya` then 'Lunas' else 'Belum Lunas' end AS `status_bayar` from ((`transaksi` `t` join `pelanggan` `p` on(`t`.`id_pelanggan` = `p`.`id_pelanggan`)) left join `pembayaran` `pb` on(`t`.`id_transaksi` = `pb`.`id_transaksi`)) group by `t`.`id_transaksi`,`p`.`nama_pelanggan`,`t`.`total_biaya` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-27 13:46:33
