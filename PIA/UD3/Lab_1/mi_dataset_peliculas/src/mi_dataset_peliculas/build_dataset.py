"""Build the exploratory Lab1 dataset independently from the capstone."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

from .merge import LAB1_COLUMNS, merge_tmdb_omdb
from .omdb import get_omdb_data
from .tmdb import get_popular_movies

DEFAULT_OUTPUT = Path("data/dataset_peliculas.csv")


def collect_popular_movies(*, pages: int = 1, delay: float = 0.0) -> list[dict]:
    """Return popular movies for ``pages`` pages, without duplicate TMDB ids."""

    candidates: list[dict] = []
    seen_ids: set = set()
    for page in range(1, pages + 1):
        for movie in get_popular_movies(page=page):
            identity = movie.get("id")
            if identity is not None and identity in seen_ids:
                continue
            if identity is not None:
                seen_ids.add(identity)
            candidates.append(movie)
        if delay:
            time.sleep(delay)
    return candidates


def build_lab1_dataset(*, pages: int = 1, delay: float = 0.0) -> pd.DataFrame:
    """Acquire and merge the small title-based dataset studied in Lab1."""

    candidates = collect_popular_movies(pages=pages, delay=delay)
    records = merge_tmdb_omdb(candidates, get_omdb_data)
    dataframe = pd.DataFrame(records, columns=LAB1_COLUMNS)

    # Explicit dtypes keep the CSV stable across pandas versions.
    for column in ("release_year", "vote_count", "runtime_minutes", "imdb_votes", "omdb_year"):
        dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce").astype("Int64")
    for column in ("vote_average", "popularity", "imdb_rating"):
        dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce").astype("Float64")
    for column in ("year_match", "omdb_match"):
        dataframe[column] = dataframe[column].astype("boolean")

    return dataframe


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=1, help="Páginas de películas populares que se consultarán.")
    parser.add_argument(
        "--delay",
        type=float,
        default=0.25,
        help="Segundos de espera entre páginas para respetar el límite de las API.",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    if args.pages < 1:
        parser.error("--pages debe ser al menos 1.")
    if args.delay < 0:
        parser.error("--delay no puede ser negativo.")

    dataframe = build_lab1_dataset(pages=args.pages, delay=args.delay)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_csv(args.output, index=False, encoding="utf-8")
    matched = int(dataframe["omdb_match"].fillna(False).sum()) if len(dataframe) else 0
    print(
        f"Dataset de Lab1 guardado: {args.output} "
        f"({len(dataframe)} filas, {matched} con datos de OMDb)"
    )


if __name__ == "__main__":
    main()
