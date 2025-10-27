import cv2
import numpy as np
import os
from PIL import Image, ImageEnhance
from concurrent.futures import ThreadPoolExecutor, as_completed

# Carpetas
input_folder = "data/photos_raw"
output_folder = "data/photos_enhanced"
os.makedirs(output_folder, exist_ok=True)

# --- FUNCIONES ---

def auto_white_balance_and_background(img_bgr):
    """Corrige fondo, balance de blancos y reduce sombras (~15%)."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    L, A, B = cv2.split(lab)

    # Aclarar fondo (60%)
    mask = L > np.percentile(L, 80)
    mean_L = np.mean(L[mask])
    L = np.clip(L + (255 - mean_L) * 0.6, 0, 255).astype(np.uint8)

    # Balance de blancos (Gray World)
    avg_a = np.mean(A)
    avg_b = np.mean(B)
    A = np.clip(A - (avg_a - 128), 0, 255).astype(np.uint8)
    B = np.clip(B - (avg_b - 128), 0, 255).astype(np.uint8)

    # Reducir sombras (15%)
    L_float = L.astype(np.float32) / 255.0
    shadow_boost = 1.15
    L_gamma = np.power(L_float, 1 / shadow_boost)
    L = np.clip(L_gamma * 255, 0, 255).astype(np.uint8)

    balanced = cv2.merge([L, A, B])
    result = cv2.cvtColor(balanced, cv2.COLOR_LAB2BGR)
    return result


def add_warmth_and_sharpness(img_pil, warmth_factor=1.05, sharpness_factor=1.1):
    """Aplica calidez (+5%) y nitidez (+10%)"""
    r, g, b = img_pil.split()
    r = r.point(lambda i: i * warmth_factor)
    img_pil = Image.merge("RGB", (r, g, b))
    enhancer = ImageEnhance.Sharpness(img_pil)
    img_pil = enhancer.enhance(sharpness_factor)
    return img_pil


def process_image(img_name):
    """Procesa una imagen completa y la guarda"""
    img_path = os.path.join(input_folder, img_name)
    output_path = os.path.join(output_folder, img_name)
    try:
        img_bgr = cv2.imread(img_path)
        if img_bgr is None:
            return f"⚠️ No se pudo leer {img_name}"

        corrected_bgr = auto_white_balance_and_background(img_bgr)
        img_pil = Image.fromarray(cv2.cvtColor(corrected_bgr, cv2.COLOR_BGR2RGB))
        enhanced = add_warmth_and_sharpness(img_pil)
        enhanced.save(output_path, "JPEG", quality=95)
        return f"✅ Procesada y guardada: {img_name}"
    except Exception as e:
        return f"❌ Error en {img_name}: {e}"


# --- PROCESAMIENTO EN PARALELO ---
images = [f for f in os.listdir(input_folder) if f.lower().endswith(".jpg")]
if not images:
    raise RuntimeError("No se encontraron imágenes JPG en la carpeta data/photos_raw")

print(f"🧠 Procesando {len(images)} imágenes en paralelo...")

max_workers = min(8, os.cpu_count() or 4)  # usa hasta 8 hilos o los disponibles
with ThreadPoolExecutor(max_workers=max_workers) as executor:
    futures = {executor.submit(process_image, img): img for img in images}
    for future in as_completed(futures):
        print(future.result())

print("🚀 Procesamiento completo. Revisa la carpeta data/photos_enhanced.")
