"""Penyedia model 1: Gemini API (di server Google)."""
import os
import time

from llm_base import LLMError

# Nama model bisa diganti lewat variable GEMINI_MODEL di Settings Space
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
# Dicoba kalau model utama sedang penuh atau tidak tersedia
FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
_client = None


def _get_client():
    global _client
    if _client is None:
        if not os.environ.get("GEMINI_API_KEY"):
            raise LLMError("Gemini belum dikonfigurasi (GEMINI_API_KEY belum diisi di Space).")
        from google import genai  # impor di sini supaya Space tetap menyala walau paket belum ada
        _client = genai.Client()   # membaca GEMINI_API_KEY dari environment
    return _client


def generate(system_prompt, prompt, json_mode=False):
    from google.genai import errors, types

    client = _get_client()
    config = types.GenerateContentConfig(
        system_instruction=system_prompt, temperature=0.4,
        max_output_tokens=1500 if json_mode else 1024,
        response_mime_type="application/json" if json_mode else None,
    )

    models = [MODEL] + [m for m in FALLBACK_MODELS if m != MODEL]
    for model in models:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(model=model, contents=prompt, config=config)
            except errors.APIError as e:
                print("Gemini gagal:", model, "| kode:", e.code)
                if e.code in (500, 502, 503, 504) and attempt == 0:
                    time.sleep(2)      # server sibuk: coba sekali lagi
                    continue
                if e.code in (404, 429, 500, 502, 503, 504):
                    break              # pindah ke model cadangan
                raise                  # mis. API key salah: model lain tidak akan membantu
            text = (resp.text or "").strip()
            if text:
                return text
            print("Gemini kosong:", model)
            break

    raise LLMError("Gemini sedang sibuk. Coba lagi beberapa saat, atau pilih Qwen.")
