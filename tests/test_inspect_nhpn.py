
"""Tests for the NHPN dataset inspection utility."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import geopandas as gpd
from shapely.geometry import LineString

from scripts.inspect_nhpn import (
    find_datasets,
    inspect_dataset,
    main,
    report_field_candidates,
)


class TestFindDatasets(unittest.TestCase):
    """Test dataset discovery."""

    def test_finds_supported_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "roads.geojson"
            path.touch()

            self.assertEqual(find_datasets(path), [path])

    def test_finds_supported_files_in_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            (folder / "roads.shp").touch()
            (folder / "roads.gpkg").touch()
            (folder / "notes.txt").touch()

            results = find_datasets(folder)

            self.assertEqual(len(results), 2)
            self.assertTrue(all(p.suffix in {".shp", ".gpkg"} for p in results))

    def test_rejects_unsupported_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "notes.txt"
            path.touch()

            with self.assertRaises(ValueError):
                find_datasets(path)

    def test_rejects_missing_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "missing.shp"

            with self.assertRaises(FileNotFoundError):
                find_datasets(path)


class TestFieldCandidates(unittest.TestCase):
    """Test name-based field suggestions."""

    def test_identifies_candidate_fields(self):
        columns = [
            "STATE_NAME",
            "ROUTE_ID",
            "SIGNED_ROUTE",
            "FUNC_CLASS",
        ]

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            report_field_candidates(columns)

        result = output.getvalue()

        self.assertIn("STATE_NAME", result)
        self.assertIn("ROUTE_ID", result)
        self.assertIn("SIGNED_ROUTE", result)
        self.assertIn("FUNC_CLASS", result)

    def test_handles_no_candidate_fields(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            report_field_candidates(["OBJECT_ID", "LENGTH"])

        self.assertIn("No obvious candidates found", output.getvalue())


class TestInspectDataset(unittest.TestCase):
    """Test inspection of temporary GeoPackage datasets."""

    def test_inspects_multiple_geopackage_layers(self):
        """Verify that every GeoPackage layer is inspected."""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "multiple_roads.gpkg"

            roads = gpd.GeoDataFrame(
                {
                    "STATE_NAME": ["Georgia"],
                    "ROUTE_ID": ["I-85"],
                },
                geometry=[
                    LineString([(-83.7, 33.9), (-83.6, 34.0)])
                ],
                crs="EPSG:4326",
            )

            roads.to_file(path, layer="interstate_roads", driver="GPKG")
            roads.to_file(
                path,
                layer="state_roads",
                driver="GPKG",
                mode="a",
            )

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = inspect_dataset(path, gpd, 5)

            self.assertTrue(result)
            self.assertIn("interstate_roads", output.getvalue())
            self.assertIn("state_roads", output.getvalue())

    def test_handles_unreadable_dataset(self):
        """Verify that unreadable datasets return failure."""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "broken.gpkg"
            path.write_text("This is not a valid GeoPackage.")

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = inspect_dataset(path, gpd, 5)

            self.assertFalse(result)
            self.assertIn("Could not read dataset", output.getvalue())

    def test_inspects_geopackage(self):
        """Verify that GeoPackage metadata and sample records are reported."""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "sample_roads.gpkg"

            roads = gpd.GeoDataFrame(
                {
                    "STATE_NAME": ["Georgia", "Georgia"],
                    "ROUTE_ID": ["I-85", "I-75"],
                    "FUNC_CLASS": ["Interstate", "Interstate"],
                },
                geometry=[
                    LineString([(-83.7, 33.9), (-83.6, 34.0)]),
                    LineString([(-84.4, 33.7), (-84.3, 33.8)]),
                ],
                crs="EPSG:4326",
            )

            roads.to_file(path, driver="GPKG")

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = inspect_dataset(path, gpd, 5)

            self.assertTrue(result)

            result = output.getvalue()

            self.assertIn("LineString", result)
            self.assertIn("EPSG:4326", result)
            self.assertIn("Feature count: 2", result)
            self.assertIn("STATE_NAME", result)
            self.assertIn("ROUTE_ID", result)
            self.assertIn("FUNC_CLASS", result)
            self.assertIn("Georgia", result)



class TestMain(unittest.TestCase):
    """Test command-line behavior."""

    def test_missing_default_directory_is_not_an_error(self):
        """Verify that a missing default data directory exits successfully."""
        output = io.StringIO()

        with (
            contextlib.redirect_stdout(output),
            mock.patch("sys.argv", ["inspect_nhpn.py"]),
            mock.patch("scripts.inspect_nhpn.Path.exists", return_value=False),
        ):
            result = main()

        self.assertEqual(result, 0)
        self.assertIn("No supported vector datasets found", output.getvalue())

    def test_rejects_negative_sample_size(self):
        with contextlib.redirect_stdout(io.StringIO()):
            with mock.patch(
                "sys.argv",
                ["inspect_nhpn.py", "--sample", "-1"],
            ):
                self.assertEqual(main(), 1)


if __name__ == "__main__":
    unittest.main()
