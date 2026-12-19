<?php
// Dashboard laporan SkinCek (baca-saja) — jalankan lewat XAMPP: htdocs/skincek/laporan.php
$db = new mysqli('127.0.0.1', 'root', '', 'skincek');   // ubah user/password bila perlu
if ($db->connect_errno) { die('Koneksi MySQL gagal: ' . htmlspecialchars($db->connect_error)); }
$db->set_charset('utf8mb4');
function one($db, $sql) { $r = $db->query($sql)->fetch_row(); return $r ? $r[0] : 0; }
$total  = one($db, 'SELECT COUNT(*) FROM trx_analisis');
$rata   = round(one($db, 'SELECT AVG(skor) FROM trx_analisis'));
$pengguna = one($db, "SELECT COUNT(*) FROM master_user WHERE role='user'");
$checkin  = one($db, 'SELECT COUNT(*) FROM trx_checkin');
$jenis = $db->query('SELECT j.nama, COUNT(a.id) n FROM master_jenis_kulit j LEFT JOIN trx_analisis a ON a.jenis_kulit_id=j.id GROUP BY j.id ORDER BY j.id')->fetch_all(MYSQLI_ASSOC);
$riwayat = $db->query('SELECT a.tanggal, u.nama pengguna, j.nama jenis, a.skor, IFNULL(a.catatan,"") catatan FROM trx_analisis a JOIN master_user u ON u.id=a.user_id JOIN master_jenis_kulit j ON j.id=a.jenis_kulit_id ORDER BY a.id DESC LIMIT 15')->fetch_all(MYSQLI_ASSOC);
$e = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');
?>
<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Laporan SkinCek</title><link rel="stylesheet" href="style.css"></head>
<body>
<header><h1>💧 Laporan SkinCek 💖</h1><p>Ringkasan data pemeriksaan kulit dari aplikasi desktop</p></header>
<main>
  <div class="cards">
    <div class="card"><b><?= $e($total) ?></b>Total pemeriksaan</div>
    <div class="card"><b><?= $e($rata) ?></b>Rata-rata skor kulit</div>
    <div class="card"><b><?= $e($pengguna) ?></b>Pengguna terdaftar</div>
    <div class="card"><b><?= $e($checkin) ?></b>Centang rutinitas</div>
  </div>
  <h2>📊 Jumlah pemeriksaan per jenis kulit</h2>
  <canvas id="chartJenis" width="1000" height="320"
    data-labels='<?= $e(json_encode(array_column($jenis, 'nama'))) ?>'
    data-values='<?= $e(json_encode(array_map('intval', array_column($jenis, 'n')))) ?>'></canvas>
  <h2>📋 15 pemeriksaan terakhir</h2>
  <table><tr><th>Tanggal</th><th>Pengguna</th><th>Jenis kulit</th><th>Skor</th><th>Catatan</th></tr>
  <?php foreach ($riwayat as $r): ?>
    <tr><td><?= $e($r['tanggal']) ?></td><td><?= $e($r['pengguna']) ?></td><td><?= $e($r['jenis']) ?></td>
    <td><div class="bar" style="width:<?= (int)$r['skor'] ?>%"></div><?= (int)$r['skor'] ?></td><td><?= $e($r['catatan']) ?></td></tr>
  <?php endforeach; ?></table>
</main>
<footer>SkinCek — dibuat dengan Python OOP + PySide6 + MySQL 💖</footer>
<script src="chart.js"></script></body></html>
