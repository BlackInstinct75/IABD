import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from mi_dataset_peliculas.merge import LAB1_COLUMNS, merge_tmdb_omdb
from mi_dataset_peliculas.omdb import get_omdb_data
from mi_dataset_peliculas.tmdb import get_popular_movies


class TmdbClientContractTests(unittest.TestCase):
    @patch("mi_dataset_peliculas.tmdb.get_api_keys", return_value=("tmdb-key", "omdb-key"))
    def test_popular_movies_keeps_the_lab1_function_contract(self, _keys):
        response = Mock()
        response.json.return_value = {"results": [{"title": "Arrival"}]}
        response.raise_for_status.return_value = None
        session = Mock()
        session.get.return_value = response

        result = get_popular_movies(page=2, session=session)

        self.assertEqual(result, [{"title": "Arrival"}])
        session.get.assert_called_once_with(
            "https://api.themoviedb.org/3/movie/popular",
            params={"api_key": "tmdb-key", "language": "es-ES", "page": 2},
            timeout=30,
        )


class OmdbClientContractTests(unittest.TestCase):
    @patch("mi_dataset_peliculas.omdb.get_api_keys", return_value=("tmdb-key", "omdb-key"))
    def test_omdb_lookup_keeps_the_lab1_title_contract(self, _keys):
        response = Mock()
        response.json.return_value = {"Response": "True", "Title": "Arrival"}
        response.raise_for_status.return_value = None
        session = Mock()
        session.get.return_value = response

        result = get_omdb_data("Arrival", session=session)

        self.assertEqual(result["Title"], "Arrival")
        session.get.assert_called_once_with(
            "https://www.omdbapi.com/",
            params={"apikey": "omdb-key", "t": "Arrival", "type": "movie"},
            timeout=30,
        )


class MergeSchemaTests(unittest.TestCase):
    def test_merge_enriches_the_lab1_schema(self):
        movies = [
            {
                "title": "La llegada",
                "original_title": "Arrival",
                "release_date": "2016-11-11",
                "vote_average": 7.6,
                "vote_count": 18000,
                "popularity": 42.5,
            }
        ]
        omdb_getter = Mock(
            return_value={
                "Response": "True",
                "Genre": "Drama, Sci-Fi",
                "Director": "Denis Villeneuve",
                "Actors": "Amy Adams, Jeremy Renner",
                "Country": "United States",
                "Language": "English",
                "Runtime": "116 min",
                "Year": "2016",
                "imdbID": "tt2543164",
                "imdbRating": "7.9",
                "imdbVotes": "760,000",
            }
        )

        result = merge_tmdb_omdb(movies, omdb_getter)

        self.assertEqual(len(result), 1)
        record = result[0]
        self.assertEqual(set(record), set(LAB1_COLUMNS))
        self.assertEqual(record["title"], "La llegada")
        self.assertEqual(record["original_title"], "Arrival")
        self.assertEqual(record["release_year"], 2016)
        self.assertEqual(record["runtime_minutes"], 116)
        self.assertEqual(record["imdb_votes"], 760000)
        self.assertEqual(record["imdb_rating"], 7.9)
        self.assertTrue(record["omdb_match"])
        self.assertTrue(record["year_match"])
        # OMDb was queried with the local title first and matched immediately.
        omdb_getter.assert_called_once_with("La llegada")

    def test_merge_falls_back_to_original_title(self):
        movies = [{"title": "Titulo local", "original_title": "Original Title", "release_date": "2001-01-01"}]

        def omdb_getter(title):
            if title == "Original Title":
                return {"Response": "True", "imdbID": "tt0000001", "Year": "2001"}
            return {"Response": "False", "Error": "Movie not found!"}

        result = merge_tmdb_omdb(movies, omdb_getter)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["imdb_id"], "tt0000001")
        self.assertTrue(result[0]["omdb_match"])

    def test_missing_omdb_match_is_kept_but_not_zero(self):
        movies = [{"title": "Unknown", "release_date": "2020-05-01", "vote_average": 6.0}]
        omdb_getter = Mock(return_value={"Response": "False", "Error": "Movie not found!"})

        result = merge_tmdb_omdb(movies, omdb_getter)

        self.assertEqual(len(result), 1)
        record = result[0]
        self.assertFalse(record["omdb_match"])
        self.assertIsNone(record["imdb_rating"])
        self.assertIsNone(record["runtime_minutes"])

    def test_network_error_does_not_abort_the_run(self):
        movies = [{"title": "Broken", "release_date": "2019-01-01"}]

        def omdb_getter(_title):
            raise ConnectionError("sin red")

        with self.assertWarns(UserWarning):
            result = merge_tmdb_omdb(movies, omdb_getter)

        self.assertEqual(len(result), 1)
        self.assertFalse(result[0]["omdb_match"])

    def test_duplicates_are_removed_by_imdb_id(self):
        movies = [
            {"title": "Dune", "release_date": "2021-10-22"},
            {"title": "Dune (2021)", "release_date": "2021-10-22"},
        ]
        omdb_getter = Mock(return_value={"Response": "True", "imdbID": "tt1160419", "Year": "2021"})

        result = merge_tmdb_omdb(movies, omdb_getter)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["imdb_id"], "tt1160419")


if __name__ == "__main__":
    unittest.main()
