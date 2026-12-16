"""Pusat pemanggilan model AI: memilih penyedia (Gemini/Qwen), membatasi laju, dan menyeragamkan error."""
import time
from collections import deque

import gradio as gr

import llm_gemini
import llm_qwen
from llm_base import LLMError

PROVIDERS = {"gemini": llm_gemini, "qwen": llm_qwen}
# (jumlah maksimal, per berapa detik), dihitung per model untuk seluruh pengguna
RATE_LIMITS = {"gemini": (30, 60), "qwen": (8, 60)}
_recent = {name: deque() for name in PROVIDERS}


def check_rate(model):
    limit, window = RATE_LIMITS[model]
    now = time.time()
    q = _recent[model]
    while q and now - q[0] > window:
        q.popleft()
    if len(q) >= limit:
        raise gr.Error("Asisten sedang ramai. Coba lagi sebentar.")
    q.append(now)


def run_model(model, system_prompt, prompt, json_mode=False):
    provider = PROVIDERS.get(model)
    if provider is None:
        raise gr.Error("Model AI tidak dikenal.")
    check_rate(model)
    try:
        return provider.generate(system_prompt, prompt, json_mode=json_mode)
    except LLMError as e:
        raise gr.Error(str(e))
    except Exception as e:
        print(f"{model} gagal:", repr(e))
        raise gr.Error("Asisten sedang tidak bisa dihubungi. Coba lagi nanti.")
