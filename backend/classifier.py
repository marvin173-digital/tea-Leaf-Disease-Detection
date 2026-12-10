"""Memuat model ConvNeXt-Small dan menghitung probabilitas tiap kelas."""
import os

import gradio as gr
import torch
import torch.nn as nn
from torchvision import models, transforms

from settings import CLASS_NAMES, MODEL_CANDIDATES

# Space gratis hanya CPU. Jangan panggil torch.cuda.* supaya CUDA tidak ter-inisialisasi.
DEVICE = torch.device("cpu")

# Sama persis dengan transform 'val' saat training
TRANSFORM = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

_model = None


def _find_model_path():
    for path in MODEL_CANDIDATES:
        if os.path.exists(path):
            return path
    raise gr.Error("File model best_tea_disease_model.pth tidak ditemukan di Space.")


def get_model():
    """Muat model sekali saja (lazy loading)."""
    global _model
    if _model is None:
        m = models.convnext_small(weights=None)
        m.classifier[2] = nn.Linear(m.classifier[2].in_features, len(CLASS_NAMES))
        m.load_state_dict(torch.load(_find_model_path(), map_location=DEVICE))
        _model = m.to(DEVICE).eval()
    return _model


def predict_probs(img):
    """Input: gambar PIL (RGB). Output: dict {nama_kelas: probabilitas}."""
    x = TRANSFORM(img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        probs = torch.softmax(get_model()(x), dim=1)[0].tolist()
    return dict(zip(CLASS_NAMES, probs))
