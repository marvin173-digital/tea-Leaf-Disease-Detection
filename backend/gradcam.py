"""Grad-CAM: menunjukkan area foto yang paling memengaruhi keputusan model.

Cara kerja singkat:
1. Ambil keluaran lapisan konvolusi terakhir ConvNeXt (peta fitur 7x7, 768 kanal).
2. Hitung gradien skor kelas terhadap peta fitur itu: seberapa besar tiap kanal memengaruhi kelas.
3. Rata-ratakan gradien per kanal jadi bobot, jumlahkan peta fitur berbobot, buang nilai negatif.
4. Hasilnya peta 7x7 yang diperbesar dan ditumpuk di atas foto.
"""
import torch
from torchvision import transforms

from classifier import DEVICE, TRANSFORM, get_model
from overlay import overlay_heatmap

# Potongan foto untuk ditampilkan: sama dengan transform model (Resize 256 -> CenterCrop 224), tapi 2x lebih besar
DISPLAY_CROP = transforms.Compose([transforms.Resize(512), transforms.CenterCrop(448)])


def compute_cam(model, x, class_idx):
    store = {}
    layer = model.features[-1]  # tahap terakhir ConvNeXt, keluaran (1, 768, 7, 7)
    handle = layer.register_forward_hook(lambda module, inp, out: store.__setitem__("act", out))
    try:
        with torch.enable_grad():
            logits = model(x)
            grads = torch.autograd.grad(logits[0, class_idx], store["act"])[0]
    finally:
        handle.remove()

    act = store["act"].detach()[0]                      # (768, 7, 7)
    weights = grads[0].mean(dim=(1, 2))                 # (768,)
    cam = torch.relu((weights[:, None, None] * act).sum(dim=0))
    cam = cam - cam.min()
    cam = cam / (cam.max() + 1e-8)
    return cam.cpu().numpy()                            # (7, 7), nilai 0..1


def explain(img, class_idx):
    """Return data URI JPEG berisi foto dengan heatmap untuk kelas class_idx."""
    x = TRANSFORM(img).unsqueeze(0).to(DEVICE)
    cam = compute_cam(get_model(), x, class_idx)
    return overlay_heatmap(DISPLAY_CROP(img), cam)
