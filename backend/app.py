"""Titik masuk backend: model, cek kualitas, Grad-CAM, dan asisten AI dalam satu antarmuka Gradio."""
# Di Hugging Face Spaces, paket `spaces` harus diimpor SEBELUM torch menyentuh CUDA.
try:
    import spaces  # noqa: F401
except ImportError:  # di laptop paket ini tidak ada, tidak masalah
    pass

import gradio as gr

from assistant import ask
from classifier import predict_probs
from explainer import explain as explain_ai   # nama dibedakan dari gradcam.explain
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


with gr.Blocks(title="Tea Disease Detection API") as demo:
    gr.Markdown("## Tea Disease Detection API\nEndpoint: `/predict` (foto daun) dan `/ask` (tanya jawab).")
    with gr.Tab("Deteksi"):
        img_in = gr.Image(type="pil", label="Foto daun teh")
        result = gr.JSON(label="Hasil")
        gr.Button("Deteksi").click(predict, img_in, result, api_name="predict")
    with gr.Tab("Tanya asisten"):
        q_in = gr.Textbox(label="Pertanyaan", max_lines=3)
        d_in = gr.Textbox(label="Penyakit terdeteksi (opsional)")
        m_in = gr.Radio(["visitor", "staff"], value="visitor", label="Mode")
        model_in = gr.Radio(["gemini", "qwen"], value="gemini", label="Model AI")
        answer = gr.JSON(label="Jawaban")
        gr.Button("Tanya").click(ask, [q_in, d_in, m_in, model_in], answer, api_name="ask")
    with gr.Tab("Penjelasan AI"):
        c_in = gr.Textbox(label="Konteks deteksi (JSON)", max_lines=4)
        em_in = gr.Radio(["visitor", "staff"], value="visitor", label="Mode")
        emodel_in = gr.Radio(["gemini", "qwen"], value="gemini", label="Model AI")
        eout = gr.JSON(label="Penjelasan")
        gr.Button("Jelaskan").click(explain_ai, [c_in, em_in, emodel_in], eout, api_name="explain")

if __name__ == "__main__":
    demo.launch(ssr_mode=False)
