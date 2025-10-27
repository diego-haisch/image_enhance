# -*- coding: utf-8 -*-
"""
Created on Mon Oct 27 22:36:16 2025

@author: diego
"""

import os
import requests
from PIL import Image
from io import BytesIO
from tqdm import tqdm
import configparser

# --- Carpetas ---
input_folder = "data/photos_raw"
output_folder = "data/photos_enhanced"
os.makedirs(output_folder, exist_ok=True)

# --- Configura tu API key gratuita de Stability.ai ---
# Crea una cuenta en https://clipdrop.co/apis y copia tu API key

# --- Leer configuración ---
config = configparser.ConfigParser()
config.read("config.ini")

if "clipdrop" not in config or "api_key" not in config["clipdrop"]:
    raise RuntimeError("⚠️ No se encontró la API key en config.ini")

CLIPDROP_API_KEY = config["clipdrop"]["api_key"]


def remove_background(image_path):
    """Envía la imagen a la API de Clipdrop y devuelve la versión sin fondo"""
    with open(image_path, "rb") as f:
        response = requests.post(
            "https://clipdrop-api.co/remove-background/v1",
            files={"image_file": f},
            headers={"x-api-key": CLIPDROP_API_KEY},
        )
    if response.status_code != 200:
        raise RuntimeError(f"Error {response.status_code}: {response.text}")
    return Image.open(BytesIO(response.content))

# --- Procesar solo 3 imágenes de prueba ---
images = [f for f in os.listdir(input_folder) if f.lower().endswith(".jpg")][:3]

print(f"🧠 Eliminando fondo de {len(images)} imágenes...")

for img_name in tqdm(images):
    img_path = os.path.join(input_folder, img_name)
    try:
        result = remove_background(img_path)
        output_path = os.path.join(output_folder, img_name)
        result.save(output_path, "PNG")  # PNG conserva transparencia
    except Exception as e:
        print(f"❌ Error con {img_name}: {e}")

print("✅ Fondos eliminados. Revisa data/photos_enhanced")
