# 📝 Entrega del Proyecto: Dataset de Películas (TMDB + OMDb)

## 👥 Datos del Grupo
- Nombre del estudiante: Francisco Javier Porta Borge
- Curso / Grupo: IABD - 2026/27

---

## 🎯 Objetivo del proyecto
Combinar dos fuentes públicas de cine para construir un pequeño dataset tabular
reproducible en el que cada fila sea una película popular y cada columna aporte
información útil para un análisis posterior (popularidad, valoraciones,
género, reparto, dirección, país y duración). El objetivo no es exprimir las
API, sino recorrer el ciclo completo de un proyecto de datos: obtener, fusionar,
limpiar, analizar y documentar, dejando claras las decisiones y sus límites.

El dataset final (`data/dataset_peliculas.csv`) contiene una fila por película
popular de las páginas solicitadas, enriquecida con datos de OMDb.

---

## 🔍 Fuentes utilizadas
- [x] The Movie Database (TMDB) — endpoint `movie/popular` (v3, idioma `es-ES`).
- [x] OMDb API — búsqueda por título (`t=`, `type=movie`).
- Otras (especificar): ninguna obligatoria. Se valoró enriquecer con las
  descargas TSV oficiales de IMDb (`title.ratings.tsv.gz`), pero se dejó como
  ampliación por las condiciones de uso (solo uso personal, sin redistribuir).

---

## 🗂️ Descripción del dataset generado
- Número total de películas incluidas: **60** (`--pages 3`). De ellas, **51 (85 %)
  tienen datos de OMDb**; las 9 restantes se conservan con campos vacíos.
- Rango de años: **1964–2026**. La mayoría son estrenos recientes o próximos,
  porque `movie/popular` es una lista del momento.
- Campos recopilados por película:

  | Columna | Fuente | Descripción |
  |---|---|---|
  | `title` | TMDB | Título en español |
  | `original_title` | TMDB | Título original (clave del segundo intento de búsqueda) |
  | `release_date`, `release_year` | TMDB | Fecha y año de estreno |
  | `vote_average`, `vote_count` | TMDB | Valoración media y número de votos |
  | `popularity` | TMDB | Métrica de popularidad |
  | `genre` | OMDb | Géneros separados por comas |
  | `director` | OMDb | Dirección |
  | `actors` | OMDb | Reparto principal |
  | `country`, `language` | OMDb | País e idioma |
  | `runtime_minutes` | OMDb | Duración normalizada a entero |
  | `imdb_id`, `imdb_rating`, `imdb_votes`, `omdb_year` | OMDb | Identificador y segunda valoración (IMDb) |
  | `year_match` | calculada | ¿Coincide el año TMDB y OMDb? (control de calidad de la fusión) |
  | `omdb_match` | calculada | ¿Hubo coincidencia en OMDb? |

- Criterios de selección: películas **populares** de TMDB (`movie/popular`), sin
  filtro adicional. Es la población más sencilla de reproducir y no requiere
  descubrir un rango de fechas.

---

## 🔄 Integración de datos
- **Cómo se fusionan:** por cada película de TMDB se consulta OMDb por
  **título**. Como TMDB se pide en `es-ES`, el título puede estar traducido y no
  existir en OMDb; por eso, si la primera consulta no devuelve resultados, se
  reintenta con `original_title`. El CSV conserva además `imdb_id` para poder
  trazar cada fila.
- **Problemas encontrados:**
  - *Coincidencia de títulos*: los remakes y los títulos traducidos pueden
    devolver una película distinta. No es determinista.
  - *Formatos dispares*: la duración llega como `"116 min"` y los votos como
    `"760,000"`; hay que normalizarlos a enteros.
  - *Campos que faltan*: una película puede no existir en OMDb o no tener nota.
- **Estrategias:** reintento con `original_title`, normalización de tipos y,
  sobre todo, **no descartar** las filas sin coincidencia. Se añaden las banderas
  `omdb_match` y `year_match` para poder medir la calidad de la fusión. En la
  práctica, **16 de las 51 filas con OMDb (31 %) tenían un año distinto**, señal
  de que OMDb devolvió otra obra con el mismo título. La estrategia definitiva
  (no usada en Lab1) sería emparejar por `imdb_id`.

---

## 📊 Resultados del análisis (pandas)

Sobre `data/dataset_peliculas.csv` (60 filas × 19 columnas):

- **Duplicados:** 0 por título y 0 por `imdb_id` (ya depurados en la fusión).
- **Cobertura OMDb:** 85 %. La columna `imdb_rating` tiene 23 nulos: 9 por falta
  de coincidencia y 14 porque la película existe pero aún no tiene nota (estrenos
  futuros). Nunca se sustituyen por 0.
- **Valoraciones:** media TMDB `vote_average` = 6.98; media IMDb `imdb_rating` =
  6.83. La correlación de Pearson entre ambas fuentes es **0.54** (n=37), positiva
  pero moderada: valoran distinto en parte por el público y por los desajustes de
  emparejamiento.
- **Géneros más frecuentes:** Adventure (24), Action (22), Drama (16) y Sci-Fi
  (12). El catálogo de *populares* tira hacia el cine comercial y de acción.
- **Artefacto detectado:** aparece el género `Short` en 5 filas. No son
  cortometrajes reales, sino el resultado de coincidencias erróneas por título,
  lo que refuerza la necesidad de emparejar por `imdb_id`.

Las figuras generadas están en `reports/figuras/` y el resumen en
`reports/resumen_dataset.csv`.

---

## 🧹 Limpieza y estructura
- **Duplicados:** eliminados por `id` de TMDB al reunir las páginas y por
  `imdb_id` (o título, si no hay id) durante la fusión.
- **Nulos:** no se imputan. Un hueco en `imdb_rating` significa "sin datos", no
  una nota de 0; se documenta el porcentaje de nulos por columna.
- **Normalización:** tipos explícitos (`Int64`, `Float64`, `boolean`) y orden de
  columnas fijo para que el CSV sea estable entre ejecuciones.
- **Estructura final:** un único CSV en `data/dataset_peliculas.csv`, codificado
  en UTF-8, sin índice, con una fila por película.

---

## 🚧 Dificultades encontradas
- Entender por qué la búsqueda por título falla aunque la película exista:
  el idioma de la petición a TMDB (`es-ES`) choca con el catálogo en inglés de
  OMDb. Encontrar ese detalle costó más que la propia fusión.
- Gestionar los tipos: pandas leería los votos con comas como texto; hubo que
  normalizar antes de convertir.
- Decidir qué hacer con las filas sin OMDb. La opción cómoda (eliminarlas)
  sesga el dataset; se optó por conservarlas y marcarlas.

---

## 🚀 Posibles mejoras o ampliaciones
- Emparejar por `imdb_id` (TMDB lo expone en `external_ids`) para eliminar la
  ambigüedad por título.
- Enriquecer con las descargas TSV de IMDb y aplicar la atribución exigida.
- Analizar la relación entre presupuesto, popularidad y nota.
- Aumentar la muestra y añadir análisis de series temporales.
- Añadir un modelo sencillo que prediga si una película será "bien valorada".

---

## 🧭 Trazabilidad CRISP-DM mínima

| Fase | Evidencia en Lab1 |
|---|---|
| Comprensión del problema y datos | Objetivo, fuentes TMDB/OMDb, campos y condiciones de uso (IMDb solo personal). |
| Preparación | Columnas elegidas, deduplicación por `id`/`imdb_id`, nulos no imputados, normalización de tipos y fusión con reintento por `original_title`. |
| Evaluación y entrega | Tests de caso normal, sin coincidencia y error de red (`python -m unittest discover -s tests`); CSV de 60 filas generado con `PYTHONPATH=src python -m mi_dataset_peliculas.build_dataset --pages 3`; limitaciones documentadas y cuaderno ejecutado. |

---

## 💬 Comentarios finales
Trabajar con dos API reales obliga a pensar en la calidad de los datos antes que
en el análisis: la fusión por título es el punto frágil de todo el ejercicio y
justifica por sí sola el uso de identificadores estables como `imdb_id`.
