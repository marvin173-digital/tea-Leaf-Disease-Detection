"""Penjelasan otomatis hasil deteksi oleh AI (Gemini atau Qwen), dikirim sebagai JSON terstruktur."""
import json
import re
import traceback

import gradio as gr

from knowledge import KNOWLEDGE, build_reference
from providers import run_model

MAX_CONTEXT_CHARS = 2000
# Frontend hanya mengirim KODE masalah foto, teksnya ditentukan di sini (mencegah teks bebas masuk ke prompt)
ISSUE_TEXT = {
    "blur": "foto terlihat buram",
    "dark": "foto terlalu gelap",
    "bright": "foto terlalu terang atau silau",
    "low_green": "warna hijau sangat sedikit",
    "low_confidence": "keyakinan model rendah",
}

SYSTEM_PROMPT = (
    "Kamu adalah ahli penyakit tanaman teh yang menjelaskan hasil deteksi AI kepada pengguna website kebun teh wisata. "
    "Tulis HANYA satu objek JSON valid, tanpa teks lain, dengan kunci persis berikut: "
    '"ringkasan" (string, 2-3 kalimat: apa kondisi ini dan ciri yang tampak pada daun), '
    '"penyebab" (string, 1-2 kalimat), '
    '"pencegahan" (array berisi 3-4 string pendek), '
    '"tindakan" (string, 1-2 kalimat: untuk Pengunjung berikan saran edukatif yang sederhana; '
    "untuk Staf Kedai Teh berikan keputusan jelas apakah daun layak diseduh atau tidak, beserta langkah berikutnya), "
    '"catatan" (string, 1 kalimat tentang kehati-hatian: sebut tingkat keyakinan dan kemungkinan lain; '
    "bila keyakinan di bawah 60% atau ada masalah foto, sarankan foto ulang dan konfirmasi ke petugas kebun). "
    "Gunakan bahasa Indonesia yang sederhana. Pegang fakta dari DATA REFERENSI. "
    "Jangan menyebut dosis atau merek pestisida, dan jangan menyatakan diagnosis sebagai pasti."
)


def _clean_context(raw):
    """Validasi ketat: hanya nama penyakit yang dikenal, angka dibatasi, dan kode masalah yang dikenal."""
    if not raw or len(raw) > MAX_CONTEXT_CHARS:
        raise gr.Error("Data penjelasan tidak valid.")
    try:
        ctx = json.loads(raw)
    except ValueError:
        raise gr.Error("Data penjelasan tidak valid.")
    if not isinstance(ctx, dict) or ctx.get("disease") not in KNOWLEDGE:
        raise gr.Error("Penyakit tidak dikenal.")
    disease = ctx["disease"]
    try:
        conf = min(max(float(ctx.get("confidence", 0)), 0.0), 1.0)
    except (TypeError, ValueError):
        conf = 0.0
    alts = []
    for a in (ctx.get("alternatives") or [])[:3]:
        if isinstance(a, dict) and a.get("name") in KNOWLEDGE and a["name"] != disease:
            try:
                alts.append((a["name"], min(max(float(a.get("p", 0)), 0.0), 1.0)))
            except (TypeError, ValueError):
                pass
    issues = [c for c in (ctx.get("issues") or []) if c in ISSUE_TEXT][:5]
    return disease, conf, alts, issues


def _parse(text):
    """Ubah jawaban model menjadi dict rapi. Bila bukan JSON, tampilkan teksnya sebagai ringkasan."""
    raw = (text or "").strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw).strip()
    data = None
    for candidate in (cleaned, (re.search(r"\{.*\}", cleaned, re.S) or [None])[0] if re.search(r"\{.*\}", cleaned, re.S) else None):
        if candidate:
            try:
                data = json.loads(candidate)
                break
            except ValueError:
                continue
    if not isinstance(data, dict):
        return {"ringkasan": raw or "Penjelasan tidak tersedia.", "penyebab": "", "pencegahan": [], "tindakan": "", "catatan": ""}
    prev = data.get("pencegahan")
    if isinstance(prev, str):
        prev = [prev]
    return {
        "ringkasan": str(data.get("ringkasan", "")).strip(),
        "penyebab": str(data.get("penyebab", "")).strip(),
        "pencegahan": [str(x).strip() for x in (prev or []) if str(x).strip()][:5],
        "tindakan": str(data.get("tindakan", "")).strip(),
        "catatan": str(data.get("catatan", "")).strip(),
    }


def explain(context_json, mode="visitor", model="gemini"):
    """Input: konteks deteksi (JSON), mode (visitor/staff), model (gemini/qwen)."""
    try:
        return _explain(context_json, mode, model)
    except gr.Error:
        raise
    except Exception:
        traceback.print_exc()   # rincian lengkap muncul di Logs Space
        raise gr.Error("Penjelasan AI gagal diproses di server. Rinciannya ada di Logs Space.")


def _explain(context_json, mode, model):
    disease, conf, alts, issues = _clean_context(context_json)
    peran = "Staf Kedai Teh" if mode == "staff" else "Pengunjung wisata"
    alt_text = ", ".join(f"{n} ({p * 100:.0f}%)" for n, p in alts) or "tidak ada"
    issue_text = ", ".join(ISSUE_TEXT[c] for c in issues) or "tidak ada"
    prompt = (
        f"DATA REFERENSI:\n{build_reference(disease)}\n\n"
        f"HASIL DETEKSI: {disease} dengan keyakinan {conf * 100:.0f}%.\n"
        f"Kemungkinan lain: {alt_text}.\n"
        f"Masalah foto: {issue_text}.\n"
        f"Peran pengguna: {peran}.\n\n"
        "Tulis penjelasannya sebagai JSON sesuai aturan."
    )
    text = run_model(model, SYSTEM_PROMPT, prompt, json_mode=True)
    return {"explanation": _parse(text), "model": model}
