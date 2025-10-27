# -*- coding: utf-8 -*-
"""
Genera descripciones de productos con una LLM visual (GPT-4o-mini)
Usa las 2 primeras imágenes de data/photos_raw y guarda un CSV con los resultados.
"""

import os
import base64
import pandas as pd
import configparser
from openai import OpenAI

# --- Configuración de carpetas ---
input_folder = "data/photos_raw"
output_csv = "data/descripciones_productos.csv"
os.makedirs("data", exist_ok=True)

# --- Leer API key desde config.ini ---
config = configparser.ConfigParser()
config.read("config.ini")

if "openai" not in config or "api_key" not in config["openai"]:
    raise RuntimeError("⚠️ No se encontró la API key de OpenAI en config.ini")

api_key = config["openai"]["api_key"]
client = OpenAI(api_key=api_key)

# --- Seleccionar solo 2 imágenes ---
images = [f for f in os.listdir(input_folder) if f.lower().endswith((".jpg", ".png"))][:2]
if not images:
    raise RuntimeError("No se encontraron imágenes en data/photos_raw")

resultados = []

print("🧠 Analizando imágenes y generando descripciones...\n")

for img_name in images:
    img_path = os.path.join(input_folder, img_name)

    # Leer imagen y convertirla a base64
    with open(img_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode("utf-8")

    # Enviar la imagen al modelo GPT-4o-mini
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "Eres un experto en moda óptica. "
                    "Describe productos de gafas en castellano con detalle visual, "
                    "mencionando color, forma, estilo y tipo de lente."
                ),
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Describe brevemente este producto:"},
                    {"type": "image_url", "image_url": f"data:image/jpeg;base64,{img_b64}"},
                ],
            },
        ],
    )

    descripcion = response.choices[0].message.content.strip()
    resultados.append({"imagen": img_name, "descripcion": descripcion})
    print(f"✅ {img_name}: {descripcion[:90]}...")

# --- Crear DataFrame con resultados ---
df = pd.DataFrame(resultados)
print("\n📊 DataFrame generado:\n", df)

# --- Guardar CSV ---
df.to_csv(output_csv, index=False, encoding="utf-8")
print(f"\n💾 Archivo guardado en: {output_csv}")
