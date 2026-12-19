// Grafik batang animasi (canvas murni, tanpa library) — data dibaca dari atribut data-* pada <canvas>
(function () {
  const c = document.getElementById('chartJenis');
  if (!c) return;
  const labels = JSON.parse(c.dataset.labels), vals = JSON.parse(c.dataset.values);
  const ctx = c.getContext('2d'), W = c.width, H = c.height, max = Math.max(1, ...vals);
  let t = 0;
  function draw() {
    t = Math.min(1, t + 0.04);
    ctx.clearRect(0, 0, W, H);
    const bw = W / labels.length;
    labels.forEach((l, i) => {
      const h = (H - 70) * (vals[i] / max) * t, x = i * bw + bw * 0.2, y = H - 40 - h;
      const g = ctx.createLinearGradient(0, y, 0, H - 40);
      g.addColorStop(0, '#ff5c9a'); g.addColorStop(1, '#ffa6cf');
      ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(x, y, bw * 0.6, h, 12); ctx.fill();
      ctx.fillStyle = '#4a2040'; ctx.font = '16px Poppins, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(l, x + bw * 0.3, H - 15); ctx.fillText(Math.round(vals[i] * t), x + bw * 0.3, y - 8);
    });
    if (t < 1) requestAnimationFrame(draw);
  }
  draw();
})();
