/* Menampilkan heatmap Grad-CAM: bagian foto yang paling memengaruhi keputusan model. */
export function renderGradcam(box, cam) {
  if (!box) return;
  if (!cam || !cam.image) { box.innerHTML = ''; return; }   // backend lama / mode demo / Grad-CAM gagal
  box.innerHTML = `
    <details class="cam" open>
      <summary><b>Bagian yang dilihat model</b><span>untuk: ${cam.class}</span></summary>
      <img src="${cam.image}" alt="Heatmap Grad-CAM untuk ${cam.class}">
      <div class="cam-legend"><span>rendah</span><i></i><span>tinggi</span></div>
      <p class="cam-note">Warna merah dan kuning menandai area yang paling memengaruhi keputusan model. Gunakan ini untuk memeriksa apakah model melihat bercak pada daun, bukan latar belakang. Heatmap hanya menampilkan bagian tengah foto yang dianalisis model.</p>
    </details>`;
}
