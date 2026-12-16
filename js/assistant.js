/* Kotak tanya-jawab dengan asisten AI: pengguna bisa memilih model Gemini atau Qwen. */
const SUGGESTIONS = [
  d => (d && d !== 'Healthy') ? `Bagaimana cara mencegah ${d}?` : 'Bagaimana menjaga daun teh tetap sehat?',
  d => (d && d !== 'Healthy') ? `Apakah daun dengan ${d} aman diseduh?` : 'Bagaimana memilih daun teh yang layak diseduh?',
  () => 'Apa bedanya teh hijau, hitam, dan oolong?',
];
const MODELS = { gemini: 'Gemini', qwen: 'Qwen' };

export function initAssistant({ ask }) {
  const root = document.getElementById('asst');
  if (!root) return { setDisease() {} };
  let disease = null, busy = false, model = 'gemini';

  root.innerHTML = `
    <div class="card asst">
      <h3>Tanya Asisten Teh</h3>
      <div class="asst-model" id="asstModel" role="group" aria-label="Pilih model AI">
        <span>Model:</span>
        <button data-m="gemini" class="on">Gemini</button>
        <button data-m="qwen">Qwen (lokal)</button>
      </div>
      <div class="asst-chips" id="asstChips"></div>
      <div class="asst-log" id="asstLog" aria-live="polite"></div>
      <div class="asst-row">
        <input id="asstIn" type="text" maxlength="300" placeholder="Tulis pertanyaan seputar daun teh…">
        <button class="btn asst-send" id="asstSend">Kirim</button>
      </div>
      <p class="note">Jawaban dibuat AI dan bisa keliru. Qwen berjalan di komputer lokal, jadi bisa lebih lambat atau sedang offline.</p>
    </div>`;
  const $ = id => document.getElementById(id);

  function add(role, text, by) {
    const div = document.createElement('div');
    div.className = 'asst-msg ' + role;
    if (by) { const b = document.createElement('div'); b.className = 'asst-by'; b.textContent = by; div.appendChild(b); }
    const t = document.createElement('div'); t.textContent = text;          // textContent: aman dari HTML yang disisipkan
    div.appendChild(t);
    $('asstLog').appendChild(div);
    $('asstLog').scrollTop = $('asstLog').scrollHeight;
    return t;
  }

  async function send(question) {
    question = (question || '').trim();
    if (!question || busy) return;
    busy = true; $('asstSend').disabled = true; $('asstIn').value = '';
    const name = MODELS[model];
    add('user', question);
    const wait = add('bot', model === 'qwen' ? 'Qwen sedang berpikir (bisa agak lama)…' : 'Sedang berpikir…', name);
    try { wait.textContent = await ask(question, model); }
    catch (e) { wait.textContent = 'Maaf, ' + name + ' tidak bisa menjawab sekarang. ' + (e.message || ''); wait.parentElement.classList.add('err'); }
    busy = false; $('asstSend').disabled = false; $('asstIn').focus();
  }

  function renderChips() {
    $('asstChips').innerHTML = SUGGESTIONS.map((f, i) => `<button data-i="${i}">${f(disease)}</button>`).join('');
  }
  $('asstModel').onclick = e => {
    const b = e.target.closest('button'); if (!b) return;
    model = b.dataset.m;
    $('asstModel').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
  };
  $('asstChips').onclick = e => { const b = e.target.closest('button'); if (b) send(SUGGESTIONS[+b.dataset.i](disease)); };
  $('asstSend').onclick = () => send($('asstIn').value);
  $('asstIn').onkeydown = e => { if (e.key === 'Enter') send($('asstIn').value); };
  renderChips();

  return { setDisease(name) { disease = name; renderChips(); } };
}
