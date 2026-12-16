import os 
import csv
import subprocess
import tempfile
import sys
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent

ARCHIVO_LOG = BASE_DIR / "historial.csv"


PLANTILLAS = {
    "Colaborador": {
        "front": BASE_DIR / "plantillas" / "gafete_colab_front.TIFF",
        "back": BASE_DIR / "plantillas" / "gafete_colab_back.TIFF"
    }
}

def registrar_log(tipo, datos):
    es_nuevo = not ARCHIVO_LOG.exists()
    with open(ARCHIVO_LOG, mode = "a", newline = "", encoding = "utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        if es_nuevo:
            escritor.writerow(["Fecha", "Hora", "Tipo", "Nombre"])

        ahora = datetime.now()
        escritor.writerow([
            ahora.strftime("%Y-%m-%d"),
            ahora.strftime("%H:%M:%S"),
            tipo,
            datos["Nombre"].strip()    
        ])

def abrir_log():
    if not ARCHIVO_LOG.exists():
        raise FileNotFoundError("No hay registros")

    if sys.platform == "win32":
        os.startfile(ARCHIVO_LOG)
    elif sys.platform == "darwin":
        subprocess.run(["open", str(ARCHIVO_LOG)], check = False)
    else:
        subprocess.run(["xdg-open", str(ARCHIVO_LOG)], check = False)

def obtener_fuente(nombre_otf, tamano):
    try:
        return ImageFont.truetype(nombre_otf, tamano)
    except OSError:
        respaldo = "arial.ttf" if sys.platform == "win32" else "/System/Library/Fonts/Helvetica.ttc"
        return ImageFont.truetype(respaldo, tamano)

def generar_gafete(tipo, datos):

    ruta_foto = BASE_DIR / "Resized" / f"{datos['Nomina']}.jpg"
    ruta_codigo = BASE_DIR / "Codigos" / f"{datos['Nomina']}.png"

    if not ruta_foto.exists():
        raise FileNotFoundError(f"Falta la foto: {ruta_foto.name}")
    if not ruta_codigo.exists():
        raise FileNotFoundError(f"Falta el código QR: {ruta_codigo.name}")

    img_front = Image.open(PLANTILLAS[tipo]["front"]).convert("RGBA")
    img_back = Image.open(PLANTILLAS[tipo]["back"]).convert("RGBA")

    fuente_grande = obtener_fuente("MyriadPro-Black.otf", 36)
    fuente_chica = obtener_fuente("MyriadPro-Regular.otf", 24)

    draw_front = ImageDraw.Draw(img_front)
    draw_back = ImageDraw.Draw(img_back)

    cx = img_front.width // 2

    ancho_foto, alto_foto = 295, 354
    x_foto = cx - (ancho_foto // 2)  
    y_foto = 280
    foto = Image.open(ruta_foto).convert("RGBA")
    foto = foto.resize((ancho_foto, alto_foto), Image.Resampling.LANCZOS)
    img_front.paste(foto, (x_foto, y_foto), foto)

    cx_back = img_back.width // 2

    ancho_qr, alto_qr = 354, 354
    x_qr = cx_back - (ancho_qr // 2)
    y_qr = 80
    qr_img = Image.open(ruta_codigo).convert("RGBA")
    qr_img = qr_img.resize((ancho_qr, alto_qr), Image.Resampling.LANCZOS)
    img_back.paste(qr_img, (x_qr, y_qr), qr_img)

    y_nombre = y_foto + alto_foto + 40
    draw_front.text((cx, y_nombre), datos["Nombre"].upper(), fill="#5F259F", font=fuente_grande, anchor="mm")
    draw_front.text((cx, y_nombre + 45), datos["Departamento"].upper(), fill="#5F259F", font=fuente_chica, anchor="mm")

    draw_back.text((268, 490), datos["Nomina"], fill="#000000", font=fuente_chica, anchor="lm")
    draw_back.text((210, 550), datos["NSS"], fill="#000000", font=fuente_chica, anchor="lm")

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_front:
        img_front.save(tmp_front.name)
        if sys.platform == "win32":
            os.startfile(tmp_front.name)
        else:
            subprocess.run(["open", tmp_front.name], check=False)

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_back:
        img_back.save(tmp_back.name)
        if sys.platform == "win32":
            os.startfile(tmp_back.name)
        else:
            subprocess.run(["open", tmp_back.name], check=False)

    registrar_log(tipo, datos)
