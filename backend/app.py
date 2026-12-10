"""Titik masuk backend: menghubungkan model dan cek kualitas ke antarmuka Gradio."""
# Di Hugging Face Spaces, paket `spaces` harus diimpor SEBELUM torch menyentuh CUDA.
try:
    import spaces  # noqa: F401
except ImportError:  # di laptop paket ini tidak ada, tidak masalah
    pass

import gradio as gr

from classifier import predict_probs
from quality import check_quality


def predict(img):
    """Input: gambar PIL. Output: probabilitas tiap kelas + laporan kualitas foto."""
    if img is None:
        raise gr.Error("Unggah foto daun teh dulu.")
    img = img.convert("RGB")
    probs = predict_probs(img)
    quality = check_quality(img, top_prob=max(probs.values()))
    return {"probabilities": probs, "quality": quality}


demo = gr.Interface(
    fn=predict,
    inputs=gr.Image(type="pil", label="Foto daun teh"),
    outputs=gr.JSON(label="Hasil"),
    api_name="predict",
    title="Tea Disease Detection API",
    description="Backend deteksi penyakit daun teh (ConvNeXt-Small) dengan cek kualitas foto.",
)

if __name__ == "__main__":
    demo.launch(ssr_mode=False)
