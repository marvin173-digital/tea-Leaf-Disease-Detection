/* Lightbox: klik foto di katalog untuk melihat versi utuh (tidak terpotong) dan memperbesarnya. */
(function () {
  let box = null;

  function build() {
    box = document.createElement('div');
    box.className = 'lb';
    box.hidden = true;
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.innerHTML =
      '<button class="lb-x" aria-label="Tutup">✕</button>' +
      '<div class="lb-stage"><img class="lb-img" alt=""></div>' +
      '<div class="lb-cap"></div>';
    document.body.appendChild(box);
    box.addEventListener('click', e => {
      if (e.target.classList.contains('lb-img')) { box.classList.toggle('zoom'); return; }  // klik foto: perbesar / perkecil
      close();                                                                              // klik di luar foto atau tombol ✕: tutup
    });
  }

  function open(src, alt) {
    if (!box) build();
    const img = box.querySelector('.lb-img');
    img.src = src;
    img.alt = alt || '';
    box.querySelector('.lb-cap').textContent = (alt || '') + ' · ketuk foto untuk memperbesar';
    box.classList.remove('zoom');
    box.hidden = false;
    document.body.classList.add('lb-open');
    box.querySelector('.lb-x').focus();
  }

  function close() {
    box.hidden = true;
    box.classList.remove('zoom');
    document.body.classList.remove('lb-open');
  }

  // Fase capture: foto ditangani di sini dulu, jadi kartu tidak ikut terbuka/tertutup saat foto diklik
  document.addEventListener('click', e => {
    const img = e.target.closest('.dc .top img');
    if (!img) return;
    e.stopPropagation();
    open(img.currentSrc || img.src, img.alt);
  }, true);

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && box && !box.hidden) close();
  });
})();
