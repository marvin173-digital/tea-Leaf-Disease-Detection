"""Mengubah peta Grad-CAM menjadi gambar heatmap di atas foto (tanpa matplotlib)."""
import base64
import io

import numpy as np
from PIL import Image


def _jet(v):
    """Skala warna biru -> hijau -> kuning -> merah untuk nilai 0..1."""
    r = np.clip(1.5 - np.abs(4 * v - 3), 0, 1)
    g = np.clip(1.5 - np.abs(4 * v - 2), 0, 1)
    b = np.clip(1.5 - np.abs(4 * v - 1), 0, 1)
    return np.stack([r, g, b], axis=-1)


def overlay_heatmap(photo, cam, size=448):
    """photo: gambar PIL persegi. cam: array 2D bernilai 0..1.
    Hasil: data URI JPEG yang bisa langsung dipakai di <img src>."""
    photo = photo.convert("RGB").resize((size, size))
    cam_img = Image.fromarray((cam * 255).astype("uint8")).resize((size, size), Image.BICUBIC)
    c = np.asarray(cam_img, dtype="float32") / 255.0
    base = np.asarray(photo, dtype="float32") / 255.0
    alpha = (0.15 + 0.55 * c)[..., None]          # area penting lebih pekat
    out = base * (1 - alpha) + _jet(c) * alpha
    out_img = Image.fromarray((np.clip(out, 0, 1) * 255).astype("uint8"))

    buf = io.BytesIO()
    out_img.save(buf, format="JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
