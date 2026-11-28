"""
extraer_datos.py
----------------
Extrae los perfumes de la marca Lattafa publicados en Falabella (falabella.com.co)
y guarda los datos en el archivo precios_perfumes_falabella.csv.

Es la misma extraccion del notebook de la EA1, pero pasada a un script normal
(sin Jupyter) para poder volver a generar el CSV cuando los precios cambien:

  1. Abre la pagina de la marca y junta los enlaces de todos los productos.
  2. Entra a cada producto y copia nombre, precio final, precio de lista,
     calificacion y numero de resenas.
  3. Guarda todo en un CSV con el mismo formato que ya usa el proyecto.

Uso:
    python extraer_datos.py
"""

import json
import re
import time
from datetime import date

from bs4 import BeautifulSoup
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Pagina de la marca en Falabella (desde aqui salen todos los productos)
URL_MARCA = "https://www.falabella.com.co/falabella-co/brand/LATTAFA"

# Archivo donde se guarda el resultado
ARCHIVO_CSV = "precios_perfumes_falabella.csv"


def crear_navegador():
    # Abre Chrome en modo "headless" (sin ventana visible)
    opciones = Options()
    opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1366,2000")
    opciones.add_argument("--disable-gpu")
    opciones.add_argument("--no-sandbox")
    # Un user-agent normal, para que la pagina no nos trate como bot
    opciones.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
    return webdriver.Chrome(options=opciones)


def obtener_links(navegador):
    # Entra a la pagina de la marca y devuelve la lista de enlaces de productos.
    # La pagina carga los productos a medida que se hace scroll, asi que se baja
    # hasta que deja de aparecer contenido nuevo.
    navegador.get(URL_MARCA)
    time.sleep(5)

    cantidad_anterior = 0
    for _ in range(20):
        navegador.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1.5)
        cantidad = len(navegador.find_elements(By.CSS_SELECTOR, "div[id^='testId-pod-']"))
        if cantidad == cantidad_anterior:
            break
        cantidad_anterior = cantidad

    links = []
    for enlace in navegador.find_elements(By.CSS_SELECTOR, "a[href*='/product/']"):
        href = enlace.get_attribute("href")
        if href and href not in links:
            links.append(href)
    return links


def extraer_producto(navegador, url):
    # Abre un producto y devuelve sus datos principales
    navegador.get(url)

    # Esperamos a que aparezca el precio: asi sabemos que la pagina ya cargo
    WebDriverWait(navegador, 25).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "[data-event-price]"))
    )
    time.sleep(2)

    # 1) Nombre del producto: esta en la etiqueta <h1>
    nombre = navegador.find_element(By.TAG_NAME, "h1").text.strip()

    # 2) Precio final: la pagina lo guarda limpio en data-event-price
    precio = navegador.find_element(
        By.CSS_SELECTOR, "[data-event-price]"
    ).get_attribute("data-event-price")

    # 3) Precio de lista (el tachado). No todos los productos tienen descuento,
    #    asi que si no aparece usamos el mismo precio final.
    try:
        pod = navegador.find_element(By.CSS_SELECTOR, "div[id^='testId-pod-prices-']")
        precio_lista = pod.find_element(By.CSS_SELECTOR, "[class*='cros']").text.strip()
    except Exception:
        precio_lista = precio

    # 4) Calificacion y resenas: vienen en el JSON-LD de la pagina
    calificacion = None
    resenas = None
    sopa = BeautifulSoup(navegador.page_source, "html.parser")
    for etiqueta in sopa.find_all("script", {"type": "application/ld+json"}):
        try:
            datos = json.loads(etiqueta.string or "")
        except Exception:
            continue
        if isinstance(datos, dict) and datos.get("@type") == "Product":
            resumen = datos.get("aggregateRating") or {}
            calificacion = resumen.get("ratingValue")
            resenas = resumen.get("reviewCount")
            break

    return {
        "nombre": nombre,
        "precio": precio,
        "precio_lista": precio_lista,
        "calificacion": calificacion,
        "resenas": resenas,
    }


def nombre_corto(nombre):
    # Arma una etiqueta corta a partir del nombre largo del producto.
    # Ej: "Perfume Khamrah Lattafa 100ML" -> "Khamrah"
    corto = re.sub(r"\s*\d+\s*ml\b", "", nombre, flags=re.IGNORECASE)  # quita la medida
    corto = corto.replace("Perfume", "").replace("perfume", "")
    corto = corto.replace("Lattafa", "").replace("lattafa", "")
    corto = re.sub(r"\s+", " ", corto)          # espacios repetidos
    return corto.strip(" .-+")


def a_numero(texto):
    # Los precios vienen como texto ("$ 299.000" o "119990"): los pasamos a numero
    return int(texto.replace("$", "").replace(".", "").replace(" ", "").strip())


def main():
    navegador = crear_navegador()
    filas = []
    errores = []

    try:
        print("Buscando productos en la pagina de la marca...")
        links = obtener_links(navegador)
        print("Productos encontrados:", len(links))

        for numero, url in enumerate(links, start=1):
            print(f"[{numero}/{len(links)}] {url.split('/product/')[-1]}")
            try:
                datos = extraer_producto(navegador, url)
            except Exception as error:
                # Si un producto falla (sin stock, pagina caida), lo anotamos y seguimos
                print("   ERROR:", error)
                errores.append(url)
                continue

            # Nos quedamos solo con perfumes sueltos: dejamos fuera los estuches
            # y los combos (perfume + body spray, packs de dos, etc.)
            nombre_minuscula = datos["nombre"].lower()
            if "perfume" not in nombre_minuscula or "+" in datos["nombre"] \
                    or "estuche" in nombre_minuscula:
                print("   Se omite (no es un perfume suelto):", datos["nombre"])
                continue

            datos["etiqueta"] = nombre_corto(datos["nombre"])
            datos["url"] = url
            filas.append(datos)
            print(f"   OK: {datos['nombre']} - ${datos['precio']}")
    finally:
        navegador.quit()

    # Armamos la tabla con pandas
    df = pd.DataFrame(filas)
    if df.empty:
        print("No se extrajo ningun producto.")
        return

    df["precio"] = df["precio"].apply(a_numero)
    df["precio_lista"] = df["precio_lista"].apply(a_numero)
    df["descuento_%"] = (
        (df["precio_lista"] - df["precio"]) / df["precio_lista"] * 100
    ).round(1)
    df["calificacion"] = pd.to_numeric(df["calificacion"], errors="coerce")
    df["resenas"] = pd.to_numeric(df["resenas"], errors="coerce").astype("Int64")
    df["fecha_extraccion"] = date.today().isoformat()

    df = df[["etiqueta", "nombre", "precio", "precio_lista", "descuento_%",
             "calificacion", "resenas", "fecha_extraccion", "url"]]
    df = df.sort_values("precio").reset_index(drop=True)
    df.to_csv(ARCHIVO_CSV, index=False, encoding="utf-8")

    print("\nListo. Productos guardados:", len(df))
    print("Archivo:", ARCHIVO_CSV)
    if errores:
        print("Productos con error:", len(errores))


if __name__ == "__main__":
    main()
