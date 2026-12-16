"""Penyedia model 2: Qwen yang berjalan lokal lewat Ollama (dihubungkan ke Space lewat tunnel)."""
import json
import os
import re
import urllib.error
import urllib.request

from llm_base import LLMError

# Nama persis seperti di `ollama list`, atur lewat variable QWEN_MODEL di Settings Space
MODEL = os.environ.get("QWEN_MODEL", "qwen3.5:4b")
TIMEOUT = 120  # detik; model lokal di CPU bisa lambat


def _post(base, body):
    req = urllib.request.Request(
        base + "/api/chat", data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "TeaAssistant/1.0"},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


def generate(system_prompt, prompt, json_mode=False):
    base = os.environ.get("OLLAMA_URL", "").strip().rstrip("/")
    if not base:
        raise LLMError("Qwen belum dikonfigurasi (OLLAMA_URL belum diisi di Space).")

    body = {
        "model": MODEL,
        "stream": False,
        "think": False,   # model 'thinking' (mis. Qwen3) jangan menghabiskan token untuk berpikir
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "options": {"temperature": 0.4, "num_ctx": 4096, "num_predict": 1000 if json_mode else 800},
    }
    if json_mode:
        body["format"] = "json"

    try:
        try:
            data = _post(base, body)
        except urllib.error.HTTPError as e:
            if e.code != 400 or "think" not in body:
                raise
            body.pop("think")          # model/versi Ollama yang tidak mengenal parameter 'think'
            data = _post(base, body)
    except urllib.error.HTTPError as e:   # harus sebelum URLError (HTTPError adalah turunannya)
        print("Qwen ditolak:", e.code, "| model:", MODEL)
        if e.code in (502, 503, 504, 530):
            raise LLMError("Qwen sedang offline. Pastikan Ollama dan tunnel menyala di komputer pemilik.")
        raise LLMError(f"Qwen menolak permintaan (kode {e.code}). Cek nama model (QWEN_MODEL) dan tunnel.")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print("Qwen gagal:", repr(e), "| host:", base[-30:], "| model:", MODEL)
        raise LLMError("Qwen sedang offline atau terlalu lama menjawab. Pastikan Ollama dan tunnel menyala.")

    msg = data.get("message") or {}
    text = re.sub(r"<think>.*?(</think>|$)", "", msg.get("content", ""), flags=re.S).strip()
    if not text:
        # catat penyebabnya di Logs Space (tanpa isi jawaban), lalu beri pesan yang jelas ke pengguna
        print("Qwen kosong:", {"done_reason": data.get("done_reason"), "ada_thinking": bool(msg.get("thinking")), "model": MODEL})
        raise LLMError("Qwen tidak menghasilkan jawaban. Coba lagi, atau pilih Gemini.")
    return text
