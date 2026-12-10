/* Menampilkan laporan kualitas foto di atas hasil deteksi. */
export function renderQuality(box, quality) {
  if (!box) return;
  if (!quality) { box.innerHTML = ''; return; }          // backend lama / mode demo
  const nilai = `<small>Ketajaman ${quality.sharpness} · Kecerahan ${quality.brightness} · Hijau ${(quality.green_ratio * 100).toFixed(0)}%</small>`;
  if (quality.ok) {
    box.innerHTML = `<div class="qual ok">✔ Kualitas foto baik<br>${nilai}</div>`;
    return;
  }
  const items = quality.issues.map(i => `<li>${i.message}</li>`).join('');
  box.innerHTML = `<div class="qual warn"><b>⚠ Perhatikan kualitas foto</b><ul>${items}</ul>${nilai}</div>`;
}
