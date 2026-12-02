# Actividad práctica: construir un dataset de películas

Esta actividad consume las API de TMDB y OMDb, combina sus respuestas y guarda un
dataset para analizarlo después. No hace falta el repositorio del módulo ni un
entorno preparado por el profesor: basta con Python y tres librerías.

## Ruta rápida

Trabaja dentro de la carpeta `mi_dataset_peliculas/`. Crea tu propio entorno con
el gestor que prefieras; el ejemplo usa `venv`, que viene con Python:

```bash
cd mi_dataset_peliculas
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install pandas requests python-dotenv
```

En macOS y Linux el comando es `source .venv/bin/activate`; en Windows con
`cmd`, `.venv\Scripts\activate.bat`. Si ya usas conda, `uv` u otro gestor,
adelante: lo único necesario es que el entorno tenga **pandas**, **requests** y
**python-dotenv**.

Configura tus claves en un archivo `.env` dentro de `mi_dataset_peliculas/`
(no lo subas al repositorio):

```env
TMDB_API_KEY=REPLACE_ME
OMDB_API_KEY=REPLACE_ME
```

Después de activar el entorno y con `.env` relleno, ejecuta el programa como
**módulo** desde `mi_dataset_peliculas/`:

```bash
PYTHONPATH=src python -m mi_dataset_peliculas.build_dataset --pages 2
```

En Windows PowerShell:

```powershell
$env:PYTHONPATH="src"; python -m mi_dataset_peliculas.build_dataset --pages 2
```

En Windows `cmd`:

```bat
set PYTHONPATH=src && python -m mi_dataset_peliculas.build_dataset --pages 2
```

`--pages` indica cuántas páginas de películas populares se consultan; `1` es una
página. El resultado se guarda por defecto en `data/dataset_peliculas.csv`.

Ejecútalo siempre con `-m` y `PYTHONPATH=src`. Lanzarlo como script suelto
(`python build_dataset.py`) rompe los imports relativos del paquete, como
`from .tmdb import ...`.

## Requisitos previos

- **Python 3.11 o 3.12** con `pip`. Comprueba con `python --version`.
- Una clave de TMDB: <https://developer.themoviedb.org/signup>.
- Una clave gratuita de OMDb: <https://www.omdbapi.com/apikey.aspx>.

Puedes usar cualquier gestor de entornos: `venv`, conda, `uv` o el que ya tengas.
No hay un entorno obligatorio.

**Ampliación opcional (GPU).** Si trabajas en Colab con GPU, puedes cargar
`cudf.pandas` para acelerar el análisis del CSV con la misma sintaxis de pandas.
La descarga de datos seguirá haciéndose con `requests`. No es necesario para
aprobar la práctica y no sustituye a las comprobaciones.

## Estructura del proyecto

```text
mi_dataset_peliculas/
├── data/
├── src/mi_dataset_peliculas/
│   ├── config.py
│   ├── tmdb.py
│   ├── omdb.py
│   ├── merge.py
│   └── build_dataset.py
├── tests/
├── .env.example
└── README.md
```

## Cómo funciona

`config.py` lee las claves mediante `python-dotenv` y los módulos `tmdb.py` y
`omdb.py` usan `requests`. `merge.py` conserva las columnas seleccionadas de
ambas API. `build_dataset.py` crea `data/dataset_peliculas.csv`.

El flujo mínimo de consulta TMDB es:

```python
import requests
from .config import get_api_keys


def get_popular_movies(page=1):
    tmdb_api_key, _ = get_api_keys()
    response = requests.get(
        "https://api.themoviedb.org/3/movie/popular",
        params={"api_key": tmdb_api_key, "language": "es-ES", "page": page},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["results"]
```

Para OMDb se usa el mismo patrón, pasando `apikey` y el título consultado. No
guardes claves en el código ni en notebooks versionados.

## Tarea

### Trazabilidad CRISP-DM mínima

Antes de entregar, deja una tabla o apartado breve con estas evidencias. No hace
falta reproducir la teoría: basta justificar decisiones reales del laboratorio.

| Fase | Evidencia en Lab1 |
|---|---|
| Comprensión del problema y datos | propósito del dataset, TMDB/OMDb, campos y condiciones de uso. |
| Preparación | columnas elegidas, duplicados, nulos o conflictos al fusionar respuestas. |
| Evaluación y entrega | comprobaciones de casos normales/errores, CSV generado, limitaciones y cómo repetir la ejecución. |

1. Completa o revisa `tmdb.py` y `omdb.py`.
2. Obtén varias páginas y evita duplicados.
3. Añade columnas justificadas, por ejemplo género, actores o director.
4. Analiza el CSV resultante con pandas y documenta decisiones y limitaciones.
5. Comprueba casos normales, respuestas sin resultados y errores de red; registra
   el resultado y la limitación de las comprobaciones.
6. Entrega también las evidencias de proceso y verificación exigidas por las
   normas comunes de entregas y uso de IA del módulo.

## Problemas habituales

| Problema | Solución |
|---|---|
| `python: command not found` | Instala Python 3.11 o 3.12 y comprueba `python --version` en un terminal nuevo. |
| `ModuleNotFoundError: No module named 'mi_dataset_peliculas'` | Ejecuta desde `mi_dataset_peliculas/` con `PYTHONPATH=src` y `-m`, no como script suelto. |
| `ImportError` al importar `requests` o `dotenv` | El entorno no está activado o faltan las dependencias: actívalo y repite el `pip install`. |
| Clave `None` o respuesta 401 | Revisa `.env`, los nombres de las variables y los permisos de las claves. |
| El CSV aparece en otra carpeta | La ruta de salida es relativa al directorio desde el que ejecutas; por defecto es `data/dataset_peliculas.csv`. |
| `PermissionError` al activar el entorno | En PowerShell, ajusta la política de ejecución o usa `cmd`. |

## Siguiente paso

Ejecuta el laboratorio con tus claves reales y documenta las comprobaciones
realizadas junto con el dataset entregado.
