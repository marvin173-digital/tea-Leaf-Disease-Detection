"""Titik masuk backend: menghubungkan model, cek kualitas, dan Grad-CAM ke antarmuka Gradio."""
# Di Hugging Face Spaces, paket `spaces` harus diimpor SEBELUM torch menyentuh CUDA.
try:
    import spaces  # noqa: F401
except ImportError:  # di laptop paket ini tidak ada, tidak masalah
    pass

import gradio as gr

from classifier import predict_probs
from gradcam import explain
from quality import check_quality
from settings import CLASS_NAMES


def predict(img):
    """Input: gambar PIL. Output: probabilitas, laporan kualitas foto, dan heatmap Grad-CAM."""
    if img is None:
        raise gr.Error("Unggah foto daun teh dulu.")
    img = img.convert("RGB")
    probs = predict_probs(img)
    top = max(probs, key=probs.get)
    quality = check_quality(img, top_prob=probs[top])

    try:
        cam = {"class": top, "image": explain(img, CLASS_NAMES.index(top))}
    except Exception as e:  # heatmap hanya tambahan: jangan sampai menggagalkan deteksi
        print("Grad-CAM gagal:", repr(e))
        cam = None

    return {"probabilities": probs, "quality": quality, "gradcam": cam}


demo = gr.Interface(
    fn=predict,
    inputs=gr.Image(type="pil", label="Foto daun teh"),
    outputs=gr.JSON(label="Hasil"),
    api_name="predict",
    title="Tea Disease Detection API",
    description="Backend deteksi penyakit daun teh (ConvNeXt-Small) dengan cek kualitas foto dan Grad-CAM.",
)

if __name__ == "__main__":
    demo.launch(ssr_mode=False)
