/* Penjelasan AI otomatis setelah deteksi. Pengguna bisa memilih model dan membuat ulang. */
const MODELS = { gemini: 'Gemini', qwen: 'Qwen' };

export function initExplainer({ call, getMode }) {
  const box = document.getElementById('aiexp');
  const res = document.getElementById('res');
  if (!box) return { run() {}, rerun() {} };
  let model = 'gemini', ctx = null, seq = 0, lastMode = null;

  box.innerHTML = `
    <div class="aiexp">
      <div class="aiexp-h">
        <b>Penjelasan AI <small>(otomatis)</small></b>
        <div class="aiexp-model" id="aiModel">
          <button data-m="gemini" class="on">Gemini</button>
          <button data-m="qwen">Qwen</button>
        </div>
      </div>
      <div class="aiexp-body" id="aiBody"></div>
      <div class="aiexp-foot"><span id="aiBy"></span><button id="aiRedo" class="aiexp-redo">↻ Buat ulang</button></div>
    </div>`;
  const $ = id => document.getElementById(id);
  const setBody = node => { $('aiBody').replaceChildren(node); };
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
  const setAi = on => res.classList.toggle('ai-on', on);   // saat AI berhasil, penjelasan manual disembunyikan lewat CSS

  function section(title, content) {
    const s = el('div', 'aiexp-sec'); s.appendChild(el('h4', '', title)); s.appendChild(content); return s;
  }
  function render(ex, mode) {
    const wrap = el('div');
    if (ex.ringkasan) wrap.appendChild(section('Apa ini?', el('p', '', ex.ringkasan)));
    if (ex.penyebab) wrap.appendChild(section('Penyebab', el('p', '', ex.penyebab)));
    if (ex.pencegahan && ex.pencegahan.length) {
      const ul = el('ul'); ex.pencegahan.forEach(t => ul.appendChild(el('li', '', t)));
      wrap.appendChild(section('Cara pencegahan', ul));
    }
    if (ex.tindakan) wrap.appendChild(section(mode === 'staff' ? 'Untuk penyeduhan' : 'Yang bisa kamu lakukan', el('p', '', ex.tindakan)));
    if (ex.catatan) wrap.appendChild(el('p', 'aiexp-note', ex.catatan));
    setBody(wrap);
  }

  async function generate() {
    if (!ctx) return;
    const my = ++seq, mode = getMode(); lastMode = mode;
    setAi(false);
    $('aiBy').textContent = '';
    setBody(el('p', 'aiexp-wait', (model === 'qwen' ? 'Qwen sedang menulis penjelasan (bisa agak lama)…' : 'AI sedang menulis penjelasan…')));
    try {
      const data = await call(ctx, mode, model);
      if (my !== seq) return;                       // sudah ada permintaan yang lebih baru
      render(data.explanation, mode);
      $('aiBy').textContent = 'Ditulis oleh ' + MODELS[model] + '. Bisa keliru, konfirmasikan ke petugas kebun.';
      setAi(true);
    } catch (e) {
      if (my !== seq) return;
      setBody(el('p', 'aiexp-err', 'Penjelasan AI belum tersedia (' + MODELS[model] + '): ' + (e.message || e) + '. Penjelasan standar ditampilkan di bawah.'));
    }
  }

  $('aiModel').onclick = e => {
    const b = e.target.closest('button'); if (!b || b.dataset.m === model) return;
    model = b.dataset.m;
    $('aiModel').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
    generate();
  };
  $('aiRedo').onclick = generate;

  return {
    run({ probs, quality }) {
      const top = Object.entries(probs).sort((a, b) => b[1] - a[1]);
      ctx = {
        disease: top[0][0], confidence: top[0][1],
        alternatives: top.slice(1, 4).map(([name, p]) => ({ name, p })),
        issues: quality && !quality.ok ? quality.issues.map(i => i.code) : [],
      };
      generate();
    },
    rerun() { if (ctx && getMode() !== lastMode) generate(); },
  };
}
