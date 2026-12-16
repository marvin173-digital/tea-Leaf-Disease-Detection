"""Penyedia model 2: Qwen yang berjalan lokal lewat Ollama (dihubungkan ke Space lewat tunnel)."""
import json
import os
import re
import urllib.error
import urllib.request

from llm_base import LLMError

# Nama persis seperti di `ollama list`, atur lewat variable QWEN_MODEL di Settings Space
MODEL = os.environ.get("QWEN_MODEL", "qwen2.5:3b")
TIMEOUT = 120  # detik; model lokal di CPU bisa lambat


def generate(system_prompt, prompt):
    base = os.environ.get("OLLAMA_URL", "").strip().rstrip("/")
    if not base:
        raise LLMError("Qwen belum dikonfigurasi (OLLAMA_URL belum diisi di Space).")

    body = json.dumps({
        "model": MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "options": {"temperature": 0.4, "num_ctx": 4096, "num_predict": 600},
    }).encode("utf-8")
    req = urllib.request.Request(
        base + "/api/chat", data=body,
        headers={"Content-Type": "application/json", "User-Agent": "TeaAssistant/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            data = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:   # harus sebelum URLError (HTTPError adalah turunannya)
        if e.code in (502, 503, 504, 530):
            raise LLMError("Qwen sedang offline. Pastikan Ollama dan tunnel menyala di komputer pemilik.")
        raise LLMError(f"Qwen menolak permintaan (kode {e.code}). Cek nama model (QWEN_MODEL) dan tunnel.")
    except (urllib.error.URLError, TimeoutError, OSError):
        raise LLMError("Qwen sedang offline atau terlalu lama menjawab. Pastikan Ollama dan tunnel menyala.")

    text = (data.get("message") or {}).get("content", "")
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()   # buang 'pikiran' model Qwen3
