# Proyecto: Dataset de películas con TMDB + OMDb

Este proyecto forma parte del Lab1 de UD3. No necesita un entorno preparado por el
profesor: crea el tuyo con `venv`, conda o el gestor que prefieras.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Las claves `TMDB_API_KEY` y `OMDB_API_KEY` deben estar en un archivo `.env` local,
copiado de `.env.example`. Ese archivo nunca se comparte ni se sube a la entrega.

La guía completa de la actividad está en [`CreacionDataset.md`](../CreacionDataset.md)
y la plantilla de entrega en [`Entrega_Proyecto_Dataset_Peliculas.md`](../Entrega_Proyecto_Dataset_Peliculas.md).

## Generar el dataset

Ejecuta el paquete como **módulo** desde esta carpeta:

```bash
PYTHONPATH=src python -m mi_dataset_peliculas.build_dataset --pages 2
```

En Windows PowerShell: `$env:PYTHONPATH="src"; python -m mi_dataset_peliculas.build_dataset --pages 2`.

Opciones:

- `--pages N`: número de páginas de populares (20 películas por página).
- `--delay S`: pausa entre páginas para respetar los límites de las API (por defecto `0.25`).
- `--output RUTA`: destino del CSV (por defecto `data/dataset_peliculas.csv`).

El resultado es un CSV con estas columnas:

| Columna | Origen | Por qué está |
|---|---|---|
| `title`, `original_title`, `release_date`, `release_year` | TMDB | Identificación y contexto temporal |
| `vote_average`, `vote_count`, `popularity` | TMDB | Popularidad y valoración de la comunidad |
| `genre`, `director`, `actors`, `country`, `language` | OMDb | Enriquecimiento justificado (tarea 3) |
| `runtime_minutes` | OMDb | Duración normalizada a entero |
| `imdb_id`, `imdb_rating`, `imdb_votes`, `omdb_year` | OMDb | Trazabilidad y segunda valoración |
| `year_match`, `omdb_match` | calculadas | Calidad de la fusión por título |

## Análisis

El cuaderno [`notebooks/analisis_dataset_peliculas.ipynb`](notebooks/analisis_dataset_peliculas.ipynb)
carga el CSV, documenta nulos/duplicados/conflictos y genera las figuras en `reports/`.

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/analisis_dataset_peliculas.ipynb
```

## Tests

```bash
python -m unittest discover -s tests -v
```

Cubren los casos exigidos por la tarea 5: respuesta normal, título sin
coincidencia en OMDb (fila conservada, nota nula, nunca 0) y error de red
(el proceso continúa y se registra un aviso).

## Notas

`merge.py` conserva además el contrato del *capstone* (`capstone_record`), que no
usa emparejamiento por título sino por `imdb_id`. El flujo de Lab1 mantiene el
emparejamiento por título porque evaluar su ambigüedad es parte del ejercicio.
