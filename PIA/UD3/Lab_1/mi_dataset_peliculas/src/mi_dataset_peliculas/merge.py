"""Transform TMDB/OMDb API responses into the Lab1 dataset.

The Lab1 merge deliberately enriches the small TMDB summary with OMDb fields
(genre, director, cast, country, runtime, ratings...).  Title matching is kept
because evaluating its ambiguity *is* part of Lab1; the capstone uses a separate
strict contract based on the IMDb identifier (see :func:`capstone_record`).
"""

from __future__ import annotations

import re
import warnings
from datetime import date
from typing import Any, Callable

# Final column order of data/dataset_peliculas.csv.  Keeping it explicit makes
# the dataset reproducible and easy to reason about.
LAB1_COLUMNS: list[str] = [
    "title",
    "original_title",
    "release_date",
    "release_year",
    "vote_average",
    "vote_count",
    "popularity",
    "genre",
    "director",
    "actors",
    "country",
    "language",
    "runtime_minutes",
    "imdb_id",
    "imdb_rating",
    "imdb_votes",
    "omdb_year",
    "year_match",
    "omdb_match",
]

# OMDb reports "Runtime" as e.g. "116 min"; the numeric part is enough.
_MINUTES_RE = re.compile(r"\d+")
_INT_RE = re.compile(r"\d+")


def _parse_int(value: Any) -> int | None:
    """Return the first integer found in *value* (``"116 min"`` -> ``116``)."""

    if value is None:
        return None
    # OMDb formats vote counts with thousands separators ("760,000").
    match = _INT_RE.search(str(value).replace(",", ""))
    return int(match.group()) if match else None


def _parse_float(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number


def _parse_minutes(value: Any) -> int | None:
    if value is None:
        return None
    match = _MINUTES_RE.search(str(value))
    return int(match.group()) if match else None


def _year_of(release_date: str | None) -> int | None:
    try:
        return int(str(release_date)[:4])
    except (TypeError, ValueError):
        return None


def _lookup_title(omdb_getter: Callable[[str], dict[str, Any]], titles: list[str]) -> tuple[str | None, dict[str, Any]]:
    """Try each candidate title until OMDb returns a hit.

    TMDB is requested in Spanish, so ``title`` may not match the English title
    OMDb indexes.  Falling back to ``original_title`` resolves many of those
    conflicts.  Network errors for one title are recorded and do not abort the
    whole run.
    """

    for title in titles:
        if not title:
            continue
        try:
            payload = omdb_getter(title)
        except Exception as exc:  # noqa: BLE001 - per-title resilience
            warnings.warn(f"Consulta OMDb fallida para '{title}': {exc}", stacklevel=2)
            continue
        if payload and payload.get("Response") == "True":
            return title, payload
    return (titles[0] if titles else None), {}


def merge_tmdb_omdb(
    tmdb_list: list[dict[str, Any]],
    omdb_getter: Callable[[str], dict[str, Any]],
) -> list[dict[str, Any]]:
    """Merge TMDB summaries with OMDb lookups for the Lab1 exercise.

    Unlike the capstone, no record is dropped just because OMDb has no match:
    the row is kept with empty OMDb fields and ``omdb_match == False`` so the
    missing rating is visible and is never confused with a rating of ``0``.
    Duplicates are removed by ``imdb_id`` when available, otherwise by title.
    """

    result: list[dict[str, Any]] = []
    seen: set[str] = set()

    for movie in tmdb_list:
        title = movie.get("title")
        if not title:
            continue

        candidates = [title]
        original_title = movie.get("original_title")
        if original_title and original_title != title:
            candidates.append(original_title)

        _query_title, omdb = _lookup_title(omdb_getter, candidates)
        matched = bool(omdb)

        imdb_id = omdb.get("imdbID")
        identity = imdb_id or title.casefold()
        if identity in seen:
            continue
        seen.add(identity)

        release_date = movie.get("release_date") or None
        release_year = _year_of(release_date)
        omdb_year = _parse_int(omdb.get("Year"))
        year_match = (
            None
            if release_year is None or omdb_year is None
            else release_year == omdb_year
        )

        result.append(
            {
                "title": title,
                "original_title": original_title,
                "release_date": release_date,
                "release_year": release_year,
                "vote_average": _parse_float(movie.get("vote_average")),
                "vote_count": _parse_int(movie.get("vote_count")),
                "popularity": _parse_float(movie.get("popularity")),
                "genre": omdb.get("Genre"),
                "director": omdb.get("Director"),
                "actors": omdb.get("Actors"),
                "country": omdb.get("Country"),
                "language": omdb.get("Language"),
                "runtime_minutes": _parse_minutes(omdb.get("Runtime")),
                "imdb_id": imdb_id,
                "imdb_rating": _parse_float(omdb.get("imdbRating")),
                "imdb_votes": _parse_int(omdb.get("imdbVotes")),
                "omdb_year": omdb_year,
                "year_match": year_match,
                "omdb_match": matched,
            }
        )

    return result


# --- Capstone contract (kept untouched, not used by Lab1) ------------------

SCHEMA: dict[str, str] = {
    "release_year": "int64",
    "runtime_minutes": "int64",
    "budget_usd": "int64",
    "genres": "string",
    "original_language": "string",
    "production_countries_count": "int64",
    "production_companies_count": "int64",
    "is_collection": "int64",
    "adult": "int64",
    "rating_high": "int64",
}

FORBIDDEN_COLUMNS = {"tmdb_id", "imdb_id", "id", "title", "imdb_rating", "vote_average", "vote_count"}
RATING_HIGH_THRESHOLD = 7.0


def capstone_record(tmdb: dict[str, Any], omdb: dict[str, Any]) -> dict[str, Any] | None:
    """Create one record without retaining identifiers or post-release ratings.

    The OMDb rating is used once to derive the label and is never written to the
    snapshot. TMDB vote metrics are neither copied nor used as predictors.
    """

    release_date = tmdb.get("release_date") or ""
    try:
        release_year = int(release_date[:4])
    except (TypeError, ValueError):
        return None

    runtime = tmdb.get("runtime")
    try:
        runtime_minutes = int(runtime)
    except (TypeError, ValueError):
        return None

    try:
        imdb_rating = float(omdb.get("imdbRating"))
    except (TypeError, ValueError):
        return None

    if not 1888 <= release_year <= date.today().year + 1 or not 40 <= runtime_minutes <= 400 or not 0 <= imdb_rating <= 10:
        return None

    genres = sorted({item.get("name", "").strip() for item in tmdb.get("genres", []) if item.get("name")})
    if not genres:
        return None

    return {
        "release_year": release_year,
        "runtime_minutes": runtime_minutes,
        "budget_usd": max(0, int(tmdb.get("budget") or 0)),
        "genres": "|".join(genres),
        "original_language": str(tmdb.get("original_language") or "und").lower(),
        "production_countries_count": len(tmdb.get("production_countries") or []),
        "production_companies_count": len(tmdb.get("production_companies") or []),
        "is_collection": int(tmdb.get("belongs_to_collection") is not None),
        "adult": int(bool(tmdb.get("adult", False))),
        "rating_high": int(imdb_rating >= RATING_HIGH_THRESHOLD),
    }
