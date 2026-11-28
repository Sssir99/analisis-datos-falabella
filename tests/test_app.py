"""
Pruebas de la aplicacion.

Se ejecutan con:
    python -m pytest

Revisan que la pagina cargue, que la API y la descarga del CSV respondan y que
los datos del archivo tengan sentido (precios positivos, descuentos entre 0 y
100, etc.).
"""

import csv
import os

import pytest

from app import app, cargar_datos

CARPETA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVO_CSV = os.path.join(CARPETA, "precios_perfumes_falabella.csv")


@pytest.fixture
def cliente():
    # Cliente de pruebas de Flask: hace las peticiones sin abrir un servidor
    app.config["TESTING"] = True
    with app.test_client() as cliente_pruebas:
        yield cliente_pruebas


def leer_csv():
    # Lee el CSV tal cual, sin pandas, para comparar contra lo que devuelve la app
    with open(ARCHIVO_CSV, encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def test_la_pagina_carga(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert "Lattafa" in respuesta.get_data(as_text=True)


def test_la_api_devuelve_todos_los_productos(cliente):
    respuesta = cliente.get("/api/datos")
    assert respuesta.status_code == 200

    datos = respuesta.get_json()
    assert "resumen" in datos
    assert "productos" in datos
    assert len(datos["productos"]) == len(leer_csv())


def test_se_puede_descargar_el_csv(cliente):
    respuesta = cliente.get("/datos.csv")
    assert respuesta.status_code == 200
    assert "csv" in respuesta.headers["Content-Type"]
    assert respuesta.get_data(as_text=True).startswith("etiqueta,")


def test_ruta_de_salud(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.get_json() == {"estado": "ok"}


def test_el_csv_tiene_las_columnas_necesarias():
    filas = leer_csv()
    assert len(filas) > 0

    columnas = ["etiqueta", "nombre", "precio", "precio_lista",
                "descuento_%", "calificacion", "resenas"]
    for columna in columnas:
        assert columna in filas[0]


def numeros_de_fila():
    # Una prueba por cada producto del archivo
    return list(range(len(leer_csv())))


@pytest.mark.parametrize("numero_fila", numeros_de_fila())
def test_los_datos_de_cada_producto_son_validos(numero_fila):
    # Se revisan los datos fila por fila: precio positivo, precio de lista mayor
    # o igual al precio final, descuento realista y nombre no vacio.
    fila = leer_csv()[numero_fila]
    precio = int(fila["precio"])
    precio_lista = int(fila["precio_lista"])
    descuento = float(fila["descuento_%"])

    assert precio > 0
    assert precio_lista >= precio
    assert 0 <= descuento <= 100
    assert fila["etiqueta"].strip() != ""


def test_todas_las_calificaciones_estan_en_el_rango():
    # La calificacion va de 0 a 5 estrellas y puede venir vacia
    for fila in leer_csv():
        if fila["calificacion"].strip() == "":
            continue
        assert 0 <= float(fila["calificacion"]) <= 5


def test_cargar_datos_agrega_el_rango_de_precio():
    df = cargar_datos()
    assert "rango" in df.columns
    assert df["rango"].notna().all()
