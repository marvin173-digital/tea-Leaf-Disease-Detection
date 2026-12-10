"""Pengaturan terpusat: nama kelas dan lokasi model."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILENAME = "best_tea_disease_model.pth"

# Dicari berurutan: model/, backend/model/, atau langsung di folder yang sama
MODEL_CANDIDATES = [
    os.path.join(BASE_DIR, d, MODEL_FILENAME)
    for d in ("model", os.path.join("backend", "model"), "")
]

# Urutan HARUS sama dengan class_names saat training (ImageFolder = abjad).
# Nama harus sama dengan nama (n) di frontend/js/diseases.js
CLASS_NAMES = [
    "Algal Leaf Spot", "Black Blight", "Brown Blight", "Gray Blight",
    "Green Mirid Bug", "Healthy", "Red Scab", "Red Spot",
    "Spider Mite", "White Spot",
]
