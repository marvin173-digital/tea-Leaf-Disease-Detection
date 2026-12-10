/* Kotak tanya-jawab dengan asisten AI (Gemini lewat backend). */
const SUGGESTIONS = [
  d => (d && d !== 'Healthy') ? `Bagaimana cara mencegah ${d}?` : 'Bagaimana menjaga daun teh tetap sehat?',
  d => (d && d !== 'Healthy') ? `Apakah daun dengan ${d} aman diseduh?` : 'Bagaimana memilih daun teh yang layak diseduh?',
  () => 'Apa bedanya teh hijau, hitam, dan oolong?',
];

export function initAssistant({ ask }) {
  const root = document.getElementById('asst');
  if (!root) return { setDisease() {} };
  let disease = null, busy = false;

  root.innerHTML = `
    <div class="card asst">
      <h3>Tanya Asisten Teh</h3>
      <div class="asst-chips" id="asstChips"></div>
      <div class="asst-log" id="asstLog" aria-live="polite"></div>
      <div class="asst-row">
        <input id="asstIn" type="text" maxlength="300" placeholder="Tulis pertanyaan seputar daun teh…">
        <button class="btn asst-send" id="asstSend">Kirim</button>
      </div>
      <p class="note">Jawaban dibuat AI dan bisa keliru. Untuk keputusan penting, tanyakan ke petugas kebun.</p>
    </div>`;
  const $ = id => document.getElementById(id);

  function add(role, text) {
    const div = document.createElement('div');
    div.className = 'asst-msg ' + role;
    div.textContent = text;                      // textContent: aman dari HTML yang disisipkan
    $('asstLog').appendChild(div);
    $('asstLog').scrollTop = $('asstLog').scrollHeight;
    return div;
  }

  async function send(question) {
    question = (question || '').trim();
    if (!question || busy) return;
    busy = true; $('asstSend').disabled = true; $('asstIn').value = '';
    add('user', question);
    const wait = add('bot', 'Sedang berpikir…');
    try { wait.textContent = await ask(question); }
    catch (e) { wait.textContent = 'Maaf, asisten tidak bisa menjawab sekarang. ' + (e.message || ''); wait.classList.add('err'); }
    busy = false; $('asstSend').disabled = false; $('asstIn').focus();
  }

  function renderChips() {
    $('asstChips').innerHTML = SUGGESTIONS.map((f, i) => `<button data-i="${i}">${f(disease)}</button>`).join('');
  }
  $('asstChips').onclick = e => { const b = e.target.closest('button'); if (b) send(SUGGESTIONS[+b.dataset.i](disease)); };
  $('asstSend').onclick = () => send($('asstIn').value);
  $('asstIn').onkeydown = e => { if (e.key === 'Enter') send($('asstIn').value); };
  renderChips();

  return { setDisease(name) { disease = name; renderChips(); } };
}
