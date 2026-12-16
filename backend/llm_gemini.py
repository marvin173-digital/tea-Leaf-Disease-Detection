"""Penyedia model 1: Gemini API (di server Google)."""
import os

from llm_base import LLMError

# Nama model bisa diganti lewat variable GEMINI_MODEL di Settings Space
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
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
    from google.genai import types
    resp = _get_client().models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt, temperature=0.4,
            max_output_tokens=1500 if json_mode else 1024,
            response_mime_type="application/json" if json_mode else None,
        ),
    )
    return (resp.text or "").strip()
