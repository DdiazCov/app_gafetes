from email.mime import image
import customtkinter as ctk
import re
import sys
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
from pathlib import Path
import backend

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent

ctk.set_appearance_mode("light")

color_fondo = "#FFCD00"
color_borde = "#5F259F"
color_txt = "#FFCD00"

tipos_gafete = ["Colaborador"]

campos_tipo = {
    "Colaborador": ["Nombre", "Departamento", "NSS", "Nomina"],
}

def watermark_f(ruta, ancho_w, alto_w, color_hex="#5F259F", ancho_wat=50, espacio=40):
    base = Image.new("RGBA", (ancho_w, alto_w), color_hex)
    capa = Image.new("RGBA", (ancho_w, alto_w), (0, 0, 0, 0))

    watermark = Image.open(ruta).convert("RGBA")
    proporcion = ancho_wat / watermark.width
    alto_wat = int(watermark.height * proporcion)
    watermark = watermark.resize((ancho_wat, alto_wat), Image.Resampling.LANCZOS)

    paso_x = ancho_wat + espacio
    paso_y = alto_wat + espacio

    for fila, y in enumerate(range(-alto_wat // 2, alto_w + paso_y, paso_y)):
        desfase_x = (paso_x // 2) if fila % 2 else 0
        for x in range(-ancho_wat, ancho_w + paso_x, paso_x):
            capa.paste(watermark, (x + desfase_x, y))

    return Image.alpha_composite(base, capa)

MARGEN = 8
RADIO = 15

app = ctk.CTk(fg_color=color_fondo)
app.geometry("920x700")
app.minsize(700, 620)
app.title("Generador gafetes")

FUENTE_REGULAR = ctk.CTkFont(family="Myriad Pro", size=16, weight="normal")
FUENTE_BLACK = ctk.CTkFont(family="Myriad Pro Black", size=18, weight="bold")
FUENTE_TITULO = ctk.CTkFont(family="Myriad Pro Black", size=30, weight="bold")

canvas = tk.Canvas(app, bg=color_fondo, highlightthickness=0, bd=0)
canvas.pack(expand=True, fill="both")

ruta = BASE_DIR / "marca_agua.png"

def generar_fondo(ancho_total, alto_total):
    ancho_p = max(1, ancho_total - 2 * MARGEN)
    alto_p = max(1, alto_total - 2 * MARGEN)
    panel = watermark_f(ruta, ancho_w=ancho_p, alto_w=alto_p, color_hex=color_borde,
                        ancho_wat=55, espacio=40)
    mascara = Image.new("L", (ancho_p, alto_p), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, ancho_p - 1, alto_p - 1),
                                              radius=RADIO, fill=255)
    fondo = Image.new("RGBA", (ancho_total, alto_total), color_fondo)
    fondo.paste(panel, (MARGEN, MARGEN), mascara)
    return fondo

ruta_img = BASE_DIR / "logo_white.tiff"
img_pil = Image.open(ruta_img).convert("RGBA")
ancho = 400
proporcion = ancho / img_pil.width
alto = int(img_pil.height * proporcion)
logo_tk = ImageTk.PhotoImage(img_pil.resize((ancho, alto), Image.Resampling.LANCZOS))

fondo_tk = None
id_fondo = canvas.create_image(0, 0, anchor="nw")
id_logo = canvas.create_image(0, 0, image=logo_tk, anchor="n")
id_titulo = canvas.create_text(0, 0, text="Generador de gafetes", fill=color_txt,
                               font=FUENTE_TITULO, anchor="n")

entradas = {}
items_campos = []

def validar_datos(datos):
    errores = []

    for campo, valor in datos.items():
        if not valor.strip():
            errores.append(f"El campo '{campo}' no puede estar vacio.")

    if datos.get("Nombre"):
        if not re.fullmatch(r"[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+", datos["Nombre"]):
            errores.append("El nombre solo debe contener letras")

    if datos.get("NSS"):
        if not re.fullmatch(r"\d+-\d+", datos["NSS"]) or len(datos["NSS"]) != 12:
            errores.append("Corregir Numero de Seguro Social")

    if datos.get("Nomina"):
        if not datos["Nomina"].isdigit() or len(datos["Nomina"]) > 5 or len(datos["Nomina"]) < 3:
            errores.append("Nomina incorrecta")

    return "\n".join(errores) if errores else None

def actualizar_campos(seleccion):
    for item in items_campos:
        canvas.delete(item)
    items_campos.clear()
    for entry in entradas.values():
        entry.destroy()
    entradas.clear()

    for nombre_campo in campos_tipo.get(seleccion, []):
        id_label = canvas.create_text(0, 0, text=f"{nombre_campo}:", fill=color_txt,
                                      font=FUENTE_BLACK, anchor="w")
        entry = ctk.CTkEntry(canvas, width=260, height=36,
                             text_color=color_borde, fg_color="#FFEB85",
                             bg_color=color_borde, font=FUENTE_REGULAR)
        id_entry = canvas.create_window(0, 0, window=entry, anchor="w")
        items_campos.append((id_label, id_entry))
        entradas[nombre_campo] = entry

    acomodar()
    ajustar_alto()

combobox = ctk.CTkComboBox(canvas, values=list(campos_tipo.keys()), width=320, height=36,
                           state="readonly", command=actualizar_campos, justify="center",
                           text_color=color_borde, button_color=color_txt, button_hover_color=color_borde,
                           bg_color=color_borde, font=FUENTE_REGULAR)
combobox.set("Selecciona el tipo de gafete")
id_combo = canvas.create_window(0, 0, window=combobox, anchor="n")

def imprimir_gafete():
    tipo = combobox.get()
    print(f"Imprimiendo gafete para: {tipo}")

    datos = {campo: entry.get() for campo, entry in entradas.items()}

    error = validar_datos(datos)
    if error:
        mostrar_estado(error, "#FF5555")
        return

    try:
        backend.generar_gafete(tipo, datos) 
        mostrar_estado("Gafete generado")
    except Exception as e:
        mostrar_estado("Error al generar gafete")
    

button = ctk.CTkButton(canvas, corner_radius=12, command=imprimir_gafete, 
                       text="Imprimir", font=FUENTE_BLACK,
                       fg_color=color_fondo, hover_color=color_fondo, text_color=color_borde,
                       bg_color=color_borde, width=220, height=46)
id_boton = canvas.create_window(0, 0, window=button, anchor="n")

id_estado = canvas.create_text(0, 0, text="", font=FUENTE_REGULAR, justify="center", anchor="n")

def historial():
    try:
        backend.abrir_log()
    except Exception as e:
        mostrar_estado(str(e), "#FF5555")

btn_logs = ctk.CTkButton(canvas, corner_radius= 10, command = historial, text = "Historial de Gafetes",
                         font = FUENTE_REGULAR, fg_color = color_borde, hover_color = "#451975",
                         text_color = color_txt, border_width = 1, border_color = color_txt,
                         bg_color = color_borde, width = 210, height = 34)

id_boton_logs = canvas.create_window(0, 0, window = btn_logs, anchor = "n")

def mostrar_estado(texto, color):
    canvas.itemconfigure(id_estado, text=texto, fill=color)
    acomodar()
    ajustar_alto()

def ajustar_alto():
    app.update_idletasks()
    caja = canvas.bbox(id_boton_logs)
    if not caja:
        return
    falta = caja[3] + MARGEN + 12 - canvas.winfo_height()
    if falta > 0:
        app.geometry(f"{app.winfo_width()}x{app.winfo_height() + falta}")

def acomodar():
    cx = canvas.winfo_width() // 2
    y = MARGEN

    canvas.coords(id_logo, cx, y)
    y += alto + 2

    canvas.coords(id_titulo, cx, y)
    y += FUENTE_TITULO.metrics("linespace") + 4

    canvas.coords(id_combo, cx, y)
    y += 36 + 10 + 8 + 8

    if items_campos:
        ancho_label = max(FUENTE_BLACK.measure(canvas.itemcget(l, "text")) for l, _ in items_campos)
        ancho_fila = ancho_label + 20 + 260
        x0 = cx - ancho_fila // 2
        for id_label, id_entry in items_campos:
            fila_cy = y + 18
            canvas.coords(id_label, x0, fila_cy)
            canvas.coords(id_entry, x0 + ancho_label + 20, fila_cy)
            y += 36 + 16
    y += 12 + 10

    canvas.coords(id_boton, cx, y)
    y += 46 + 14

    canvas.coords(id_estado, cx, y)
    canvas.itemconfigure(id_estado, width=max(100, canvas.winfo_width() - 2 * MARGEN - 40))

    caja_estado = canvas.bbox(id_estado)
    alto_estado = (caja_estado[3] - caja_estado[1]) if (caja_estado and canvas.itemcget(id_estado, "text")) else 0
    y += alto_estado + 14

    canvas.coords(id_boton_logs, cx, y)

_pendiente = None

def redibujar_fondo():
    global fondo_tk, _pendiente
    _pendiente = None
    w, h = canvas.winfo_width(), canvas.winfo_height()
    if w < 2 or h < 2:
        return
    fondo_tk = ImageTk.PhotoImage(generar_fondo(w, h))
    canvas.itemconfigure(id_fondo, image=fondo_tk)
    acomodar()

def al_redimensionar(_evento):
    global _pendiente
    acomodar()
    if _pendiente is not None:
        app.after_cancel(_pendiente)
    _pendiente = app.after(80, redibujar_fondo)

canvas.bind("<Configure>", al_redimensionar)

app.mainloop()