# Perfumes Lattafa en Falabella: análisis de precios con web scraping, CI/CD y despliegue en la nube

Proyecto de la materia **Programación para Análisis de Datos** (IU Digital de Antioquia, Ingeniería de Software y Datos).

Este repositorio reúne las tres evidencias del curso sobre un mismo caso de estudio:

| Evidencia | Qué se hizo |
| --- | --- |
| EA1 — Analizando | Web scraping con **Selenium** a Falabella para extraer los precios de los perfumes Lattafa. |
| EA2 — Optimizando la productividad | El proyecto se versiona con **Git y GitHub**, con ramas, commits y Pull Request. |
| EA3 — GitHub Actions | Una **aplicación web** con los datos, un **pipeline de integración continua (CI)**, **despliegue continuo (CD)** y el servicio publicado en la nube. |

**Aplicación publicada:** https://perfumes-lattafa.onrender.com

![Estado del pipeline](https://github.com/Sssir99/analisis-datos-falabella/actions/workflows/ci.yml/badge.svg)

---

## 1. Introducción

Falabella es uno de los marketplace más grandes de Colombia: vende productos propios y también de vendedores externos, que compiten entre sí dentro de la misma plataforma. Los perfumes de la marca Lattafa (fragancias de origen árabe, de precio medio) son un buen ejemplo de esa competencia: casi todos tienen el mismo precio de lista, pero cada uno se publica con un descuento distinto y con una reputación distinta (calificación y número de reseñas).

Este proyecto toma los datos reales de esa página y los lleva hasta el usuario final: una aplicación web en la que cualquier persona puede consultar la tabla de precios, ver las gráficas y descargar los datos, sin instalar nada. Para que el servicio se actualice solo y no se publique una versión rota, el repositorio tiene un flujo DevOps completo con GitHub Actions y Render.

## 2. Integrantes

- Santiago Sanchez Salazar
- Anderson Gaviria Bedoya

## 3. Página y artículo analizado

- **Página:** [Falabella Colombia](https://www.falabella.com.co) — sección de la marca [Lattafa](https://www.falabella.com.co/falabella-co/brand/LATTAFA).
- **Artículo principal:** [Perfume Khamrah Lattafa 100 ml](https://www.falabella.com.co/falabella-co/product/128762286/Perfume-Khamrah-Lattafa-100ml/128762287).
- **Alcance:** 42 perfumes de la marca publicados en el catálogo (se excluyen estuches y combos con body spray, para comparar solo perfumes sueltos).

## 4. Tema de interés

Cómo se forma el precio de un perfume en un marketplace: **¿el precio depende de la calidad percibida?** Se comparan precio final, precio de lista, descuento, calificación y número de reseñas para ver si el vendedor usa el descuento como estrategia comercial independiente de la reputación del producto.

## 5. Objetivos

**Objetivo general.** Implementar un flujo DevOps completo sobre un proyecto de análisis de datos: extraer los datos con web scraping, publicarlos en una aplicación web, automatizar las pruebas y el despliegue con GitHub Actions y dejar el servicio funcionando en la nube para que cualquier usuario final consulte la información.

**Objetivos específicos.**

1. Extraer automáticamente los datos de precio y reputación de los perfumes Lattafa en Falabella.
2. Construir una aplicación web que presente esos datos con visualizaciones comprensibles y permita descargarlos.
3. Configurar un pipeline de **integración continua** que revise el estilo del código y ejecute pruebas automáticas en cada cambio.
4. Configurar un pipeline de **despliegue continuo** que publique la aplicación en la nube solo cuando las pruebas pasen.
5. Documentar el flujo de trabajo y dejar evidencia del despliegue funcionando.

## 6. Estructura del proyecto

```
analisis-datos-falabella/
├── app.py                                  # Aplicación web (Flask)
├── extraer_datos.py                        # Script de web scraping que genera el CSV
├── templates/
│   └── index.html                          # Página con gráficas, tabla y buscador
├── tests/
│   └── test_app.py                         # Pruebas automáticas (pytest)
├── .github/workflows/
│   ├── ci.yml                              # Integración continua
│   ├── deploy.yml                          # Despliegue continuo
│   └── keepalive.yml                       # Mantiene activo el servicio en Render
├── precios_perfumes_falabella.csv          # Dataset generado por el scraping
├── Sanchez_Santiago_Analizando_EA1.ipynb   # Notebook de la EA1
├── render.yaml                             # Configuración del servicio en Render
├── requirements.txt                        # Dependencias de la aplicación
├── requirements-dev.txt                    # Dependencias de desarrollo y pruebas
└── README.md
```

## 7. Instalación

Requiere Python 3.11 o superior.

```bash
git clone https://github.com/Sssir99/analisis-datos-falabella.git
cd analisis-datos-falabella

python -m venv .venv
source .venv/Scripts/activate      # Windows (git-bash)
# source .venv/bin/activate        # Linux o macOS

pip install -r requirements.txt        # solo la aplicación
pip install -r requirements-dev.txt    # aplicación + pruebas + scraping
```

## 8. Uso

**Correr la aplicación en local:**

```bash
python app.py
```

Se abre en `http://127.0.0.1:5000`. La página muestra cuatro indicadores generales, tres gráficas (precios ordenados, descuento contra calificación y productos por rango de precio) y la tabla completa con un buscador.

**Rutas disponibles:**

| Ruta | Qué devuelve |
| --- | --- |
| `/` | La página con las gráficas y la tabla. |
| `/api/datos` | Los mismos datos en JSON, por si otro sistema los necesita. |
| `/datos.csv` | Descarga del dataset en CSV. |
| `/salud` | `{"estado": "ok"}`, para verificar que el servicio esté arriba. |

**Correr las pruebas:**

```bash
python -m pytest -v
```

**Volver a extraer los datos** (necesita Chrome instalado; Selenium descarga el driver solo la primera vez):

```bash
python extraer_datos.py
```

El script recorre la página de la marca, entra a cada producto y sobrescribe el CSV con la fecha de extracción del día. Así el análisis se puede actualizar cuando cambien los precios.

## 9. Automatización con GitHub Actions

El repositorio tiene tres flujos de trabajo en `.github/workflows/`. Los tres se pueden lanzar también a mano desde la pestaña **Actions** del repositorio.

| Flujo | Se ejecuta cuando | Qué hace |
| --- | --- | --- |
| `ci.yml` | Cada push a `main` o a una rama `feature/**`, y cada Pull Request | Revisa el estilo del código con `flake8` y corre las pruebas con `pytest`, en Python 3.11 y 3.13. |
| `deploy.yml` | Cuando `ci.yml` termina bien en `main` (o a mano) | Dispara el despliegue en Render y espera a que el servicio responda. |
| `keepalive.yml` | Cada 13 minutos (cron) | Hace una petición a `/salud` para que el servicio no se apague por inactividad. |

### 9.1 Integración continua (`ci.yml`)

```yaml
on:
  push:
    branches: [main, "feature/**"]
  pull_request:
    branches: [main]
  workflow_dispatch:

jobs:
  revision:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.11", "3.13"]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip
      - run: pip install -r requirements-dev.txt
      - run: python -m flake8 --max-line-length=110 app.py extraer_datos.py tests
      - run: python -m pytest -v
```

Paso por paso:

1. `on` define los disparadores: push a `main` o a ramas de trabajo, Pull Requests y ejecución manual (`workflow_dispatch`).
2. `matrix` corre el mismo trabajo dos veces, con Python 3.11 y 3.13, para asegurar que el proyecto funciona en ambas versiones. `fail-fast: false` deja que las dos terminen aunque una falle.
3. `actions/checkout` descarga el código del repositorio en la máquina virtual de GitHub y `setup-python` instala la versión de Python indicada, con caché de `pip` para que las siguientes ejecuciones sean más rápidas.
4. `pip install -r requirements-dev.txt` instala Flask, pandas, pytest, flake8 y las librerías de scraping.
5. `flake8` revisa el estilo: líneas demasiado largas, imports sin usar, variables declaradas y no usadas.
6. `pytest` corre las pruebas: la página responde 200, la API devuelve el mismo número de productos que el CSV, el CSV se puede descargar y cada fila tiene precios positivos, descuentos entre 0 y 100 % y calificaciones entre 0 y 5.

### 9.2 Despliegue continuo (`deploy.yml`)

```yaml
on:
  workflow_run:
    workflows: ["Integracion continua"]
    types: [completed]
    branches: [main]
  workflow_dispatch:

jobs:
  desplegar:
    if: github.event_name == 'workflow_dispatch' || github.event.workflow_run.conclusion == 'success'
    runs-on: ubuntu-latest
    steps:
      - name: Disparar el despliegue en Render
        run: curl --fail --silent --show-error -X POST "${{ secrets.RENDER_DEPLOY_HOOK }}"
      - name: Esperar a que la pagina responda
        run: ...  # consulta /salud hasta 20 veces, cada 15 segundos
```

Paso por paso:

1. El disparador `workflow_run` hace que este flujo arranque **después** de la integración continua, no al mismo tiempo: es lo que convierte el CI en una condición para poder desplegar.
2. La condición `if` solo deja pasar el trabajo si el CI terminó en `success`. Si una prueba falla, el despliegue no se ejecuta y la versión publicada sigue siendo la última que funcionaba.
3. `secrets.RENDER_DEPLOY_HOOK` es la URL privada que entrega Render para disparar un despliegue. Se guarda como secreto del repositorio (Settings → Secrets and variables → Actions) y nunca queda escrita en el código.
4. Después de lanzar el despliegue, el flujo consulta `/salud` hasta 20 veces con 15 segundos de espera: así la ejecución no se marca como exitosa hasta que la aplicación realmente responde.

Variables y secretos que usa el proyecto:

| Nombre | Tipo | Para qué |
| --- | --- | --- |
| `RENDER_DEPLOY_HOOK` | Secreto | URL privada que dispara el despliegue en Render. |
| `URL_SERVICIO` | Variable | URL pública de la aplicación, que se consulta en `/salud`. |

### 9.3 Mantener el servicio activo (`keepalive.yml`)

El plan gratuito de Render apaga el servicio cuando pasan unos 15 minutos sin visitas, y la primera visita después de eso tarda cerca de un minuto en responder. Para que el profesor entre sin esperar, un cron de GitHub Actions hace una petición cada 13 minutos:

```yaml
on:
  schedule:
    - cron: "*/13 * * * *"
```

El horario de GitHub Actions está en UTC y puede atrasarse algunos minutos cuando la plataforma tiene mucha carga, por eso se usa un margen de 13 minutos en lugar de 15.

## 10. Despliegue en Render

[Render](https://render.com) es un servicio de alojamiento en la nube que despliega directamente desde un repositorio de GitHub.

1. En Render: **New → Web Service** y se conecta el repositorio `Sssir99/analisis-datos-falabella`, rama `main`.
2. Configuración del servicio:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Health Check Path:** `/salud`
3. Variable de entorno `PYTHON_VERSION` = `3.13.1` (la misma versión con la que se probó el proyecto).
4. **Auto-Deploy:** desactivado. El despliegue lo dispara el pipeline (`deploy.yml`) solo después de que las pruebas pasen; si se dejara activo, Render publicaría cada push aunque el código estuviera roto.
5. En Render, sección **Settings → Deploy Hook**, se copia la URL y se guarda en GitHub como secreto `RENDER_DEPLOY_HOOK`.
6. En GitHub, **Settings → Secrets and variables → Actions → Variables**, se crea `URL_SERVICIO` con la URL pública del servicio.

La misma configuración está versionada en `render.yaml`, para poder recrear el servicio desde cero.

**Evidencia del despliegue:** https://perfumes-lattafa.onrender.com

## 11. Resultados y conclusiones

Datos extraídos el 2026-11-27 de 42 perfumes Lattafa:

| Indicador | Valor |
| --- | --- |
| Productos analizados | 42 |
| Precio final promedio | $180.765 |
| Precio final más bajo | $119.900 |
| Precio final más alto | $252.990 |
| Descuento promedio sobre el precio de lista | 40,8 % |
| Precio de lista más frecuente | $299.000 (33 productos) |
| Productos sin calificación | 2 |

Productos más reseñados:

| Perfume | Reseñas | Calificación | Precio final |
| --- | ---: | ---: | ---: |
| Yara | 942 | 4,7 | $119.900 |
| Khamrah | 353 | 4,5 | $119.900 |
| Oud For Glory | 221 | 4,4 | $169.990 |
| Asad | 149 | 4,6 | $119.900 |
| Badee Al Oud Sublime | 110 | 4,3 | $179.990 |

Conclusiones:

1. **El precio de lista es un valor de referencia, no un precio real.** 33 de los 42 perfumes comparten el mismo precio de lista ($299.000) y el precio final varía entre $119.900 y $252.990 según el descuento que aplique el vendedor.
2. **El descuento no refleja la calidad percibida.** La correlación entre descuento y calificación es prácticamente nula (−0,03), y la correlación entre precio y calificación también (0,02): los perfumes mejor calificados no son ni los más caros ni los más rebajados.
3. **El catálogo se concentra en la franja media.** 29 de los 42 perfumes cuestan entre $150.000 y $200.000, y solo 6 superan los $200.000, que son las novedades y los extraits.
4. **La reputación se concentra en pocos productos.** Yara y Khamrah reúnen más reseñas que el resto del catálogo junto, lo que muestra que la decisión de compra en este nicho se guía por productos conocidos más que por el precio.
5. **El valor del proyecto no está solo en los datos, sino en el flujo.** Automatizar las pruebas y el despliegue permite publicar una versión nueva sin pasos manuales y sin riesgo de dejar en línea una versión rota: el pipeline es lo que hace que la aplicación se pueda mantener en el tiempo.

## 12. Control de versiones

El proyecto se versionó con Git desde VS Code y se publicó en GitHub:

```bash
git init -b main
git remote add origin https://github.com/Sssir99/analisis-datos-falabella.git
git add .
git commit -m "feat: notebook de web scraping y analisis de precios en Falabella"
git push -u origin main
```

Cada cambio se sube con su propio commit y un mensaje que dice qué se hizo (`feat:`, `docs:`, `data:`, `chore:`, `ci:`). Los cambios nuevos se trabajan en una rama aparte y se integran a `main` con un Pull Request, para que el historial quede ordenado y se pueda ver qué cambió y por qué.

## 13. Tecnologías

- Python 3.13
- Selenium + Chrome headless (extracción de datos)
- pandas (análisis)
- Flask + gunicorn (aplicación web)
- Chart.js (gráficas en el navegador)
- pytest y flake8 (pruebas y estilo)
- GitHub Actions (CI/CD)
- Render (alojamiento en la nube)

## 14. Bibliografía

Falabella. (2026). *Perfumes Lattafa*. https://www.falabella.com.co/falabella-co/brand/LATTAFA

GitHub. (2026). *GitHub Actions documentation*. https://docs.github.com/en/actions

Pallets Projects. (2026). *Flask documentation*. https://flask.palletsprojects.com

Render. (2026). *Deploy a Flask app*. https://render.com/docs/deploy-flask

Selenium. (2026). *Selenium WebDriver documentation*. https://www.selenium.dev/documentation/

The pandas development team. (2026). *pandas Documentation*. https://pandas.pydata.org/docs/
