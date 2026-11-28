"""
app.py
------
Aplicacion web del proyecto. Lee el archivo precios_perfumes_falabella.csv (los
datos extraidos de Falabella) y muestra:

  * la tabla completa de perfumes, con un buscador;
  * una grafica de precios y otra de descuento contra calificacion;
  * un boton para descargar los datos en CSV.

Ejecutar en local:
    python app.py
"""

import os
from collections import Counter

import pandas as pd
from flask import Flask, jsonify, render_template, send_file

app = Flask(__name__)

# Ruta del CSV (queda en la misma carpeta del proyecto)
CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_CSV = os.path.join(CARPETA, "precios_perfumes_falabella.csv")

# Rangos de precio que se usan para agrupar los perfumes
RANGOS = [
    (0, 100000, "Menos de $100.000"),
    (100000, 150000, "De $100.000 a $150.000"),
    (150000, 200000, "De $150.000 a $200.000"),
    (200000, 10000000, "Más de $200.000"),
]


def cargar_datos():
    # Lee el CSV y deja los datos listos para mostrar
    df = pd.read_csv(ARCHIVO_CSV)

    # Si algun producto no tiene calificacion, se deja vacio (None) y no cero
    df["calificacion"] = pd.to_numeric(df["calificacion"], errors="coerce")
    df["resenas"] = pd.to_numeric(df["resenas"], errors="coerce").fillna(0).astype(int)

    # Grupo de precio al que pertenece cada perfume
    def rango_de(precio):
        for minimo, maximo, nombre in RANGOS:
            if minimo <= precio < maximo:
                return nombre
        return RANGOS[-1][2]

    df["rango"] = df["precio"].apply(rango_de)
    return df


def resumen_de(df):
    # Numeros generales que se muestran arriba de las graficas
    fecha = str(df["fecha_extraccion"].iloc[0]) if "fecha_extraccion" in df else ""
    if len(fecha) == 10:  # pasa de 2026-11-27 a 27/11/2026
        anio, mes, dia = fecha.split("-")
        fecha = f"{dia}/{mes}/{anio}"

    return {
        "productos": int(len(df)),
        "precio_promedio": int(df["precio"].mean()),
        "precio_minimo": int(df["precio"].min()),
        "precio_maximo": int(df["precio"].max()),
        "descuento_promedio": round(float(df["descuento_%"].mean()), 1),
        "fecha": fecha,
    }


def filas_para_json(df):
    # Convierte el DataFrame en una lista de diccionarios con tipos normales de
    # Python (int, float, texto), porque los tipos de pandas no se pueden
    # convertir directamente a JSON.
    filas = []
    for _, fila in df.iterrows():
        calificacion = fila["calificacion"]
        filas.append({
            "etiqueta": str(fila["etiqueta"]),
            "nombre": str(fila["nombre"]),
            "precio": int(fila["precio"]),
            "precio_lista": int(fila["precio_lista"]),
            "descuento_%": float(fila["descuento_%"]),
            "calificacion": None if pd.isna(calificacion) else float(calificacion),
            "resenas": int(fila["resenas"]),
            "rango": str(fila["rango"]),
        })
    return filas


@app.route("/")
def inicio():
    df = cargar_datos()
    df = df.sort_values("precio")

    # La tabla de la pagina: lista de diccionarios lista para mostrar
    tabla = filas_para_json(df)

    # Grafica de torta: cuantos perfumes hay en cada rango de precio
    conteo = Counter(df["rango"])

    # En la grafica de puntos solo entran los perfumes que tienen calificacion
    puntos = [
        {
            "x": fila["descuento_%"],
            "y": fila["calificacion"],
            "r": min(20, 3 + fila["resenas"] ** 0.5 / 3),
            "nombre": fila["etiqueta"],
        }
        for fila in tabla
        if fila["calificacion"] is not None
    ]

    return render_template(
        "index.html",
        resumen=resumen_de(df),
        tabla=tabla,
        etiquetas=[fila["etiqueta"] for fila in tabla],
        precios=[fila["precio"] for fila in tabla],
        puntos=puntos,
        # En la torta solo entran los rangos que tienen productos
        rangos=[f"{nombre} ({conteo[nombre]})" for _, _, nombre in RANGOS if conteo.get(nombre, 0) > 0],
        cantidades=[conteo[nombre] for _, _, nombre in RANGOS if conteo.get(nombre, 0) > 0],
    )


@app.route("/api/datos")
def api_datos():
    # Los mismos datos en formato JSON, para quien los quiera usar desde otro lado
    df = cargar_datos().sort_values("precio")
    return jsonify({"resumen": resumen_de(df), "productos": filas_para_json(df)})


@app.route("/datos.csv")
def descargar_csv():
    # Descarga del archivo original con los datos
    return send_file(
        ARCHIVO_CSV,
        mimetype="text/csv",
        as_attachment=True,
        download_name="precios_perfumes_falabella.csv",
    )


@app.route("/salud")
def salud():
    # Ruta sencilla que se usa para revisar que el servicio este activo
    return jsonify({"estado": "ok"})


if __name__ == "__main__":
    # En local se abre en http://127.0.0.1:5000
    modo_debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=modo_debug)
