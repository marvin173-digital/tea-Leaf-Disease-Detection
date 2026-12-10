"""Cek kualitas foto: buram, gelap/terang, sedikit hijau, dan keyakinan model rendah.

Semua pengecekan bersifat saran (tidak memblokir hasil). Ambang batas di bawah ini
perlu dikalibrasi dengan foto-fotomu sendiri.
"""
import numpy as np

# ---- Ambang batas (kalibrasi dengan foto sendiri) ----
BLUR_MIN = 40.0      # ketajaman (variance Laplacian); di bawah ini dianggap buram
DARK_MAX = 55.0      # rata-rata kecerahan 0-255; di bawah ini dianggap gelap
BRIGHT_MIN = 215.0   # di atas ini dianggap terlalu terang
GREEN_MIN = 0.03     # porsi piksel dominan hijau; di bawah ini sangat sedikit hijau
CONF_MIN = 0.50      # keyakinan model tertinggi; di bawah ini dianggap ragu

ANALYSIS_WIDTH = 512  # ukuran foto distandarkan dulu supaya skor adil antar foto


def _prepare(img):
    """Perkecil ke lebar tetap, lalu hasilkan array RGB dan grayscale."""
    img = img.convert("RGB")
    h = max(1, round(img.height * ANALYSIS_WIDTH / img.width))
    rgb = np.asarray(img.resize((ANALYSIS_WIDTH, h)), dtype="float32")
    gray = rgb @ np.array([0.299, 0.587, 0.114], dtype="float32")
    return rgb, gray


def _sharpness(gray):
    """Variance dari filter Laplacian. Foto tajam punya tepi jelas, nilainya besar."""
    lap = (
        -4 * gray[1:-1, 1:-1]
        + gray[:-2, 1:-1] + gray[2:, 1:-1]
        + gray[1:-1, :-2] + gray[1:-1, 2:]
    )
    return float(lap.var())


def check_quality(img, top_prob=None):
    rgb, gray = _prepare(img)
    sharp = _sharpness(gray)
    brightness = float(gray.mean())
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    green_ratio = float(((g > r * 1.05) & (g > b * 1.05)).mean())

    issues = []
    if sharp < BLUR_MIN:
        issues.append({"code": "blur", "message": "Foto terlihat buram. Pegang HP lebih stabil dan pastikan fokus ke daun."})
    if brightness < DARK_MAX:
        issues.append({"code": "dark", "message": "Foto terlalu gelap. Coba di tempat yang lebih terang."})
    elif brightness > BRIGHT_MIN:
        issues.append({"code": "bright", "message": "Foto terlalu terang atau silau. Hindari sinar matahari langsung."})
    if green_ratio < GREEN_MIN:
        issues.append({"code": "low_green", "message": "Warna hijau sangat sedikit. Pastikan yang difoto adalah daun teh (daun yang sudah berbercak bisa saja memang tidak hijau)."})
    if top_prob is not None and top_prob < CONF_MIN:
        issues.append({"code": "low_confidence", "message": f"Model kurang yakin ({top_prob * 100:.0f}%). Foto mungkin bukan daun teh, atau coba foto ulang dengan satu daun yang jelas."})

    return {
        "ok": not issues,
        "issues": issues,
        "sharpness": round(sharp, 1),
        "brightness": round(brightness, 1),
        "green_ratio": round(green_ratio, 3),
    }
