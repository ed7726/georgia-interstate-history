import tempfile
import unittest
from pathlib import Path
from unittest import mock

import geopandas as gpd
from shapely.geometry import LineString

from scripts import extract_georgia_nhpn


class TestExtractGeorgiaInterstates(unittest.TestCase):
    """Tests for Georgia Interstate NHPN extraction."""
    def make_gdf(self) -> gpd.GeoDataFrame:
        """Create a small synthetic NHPN dataset for testing."""
        data = {
            "RECID": [1, 2, 3, 4, 5],
            "STFIPS": [13, 13, 12, 13, 13],
            "FCLASS": [1, 11, 1, 12, 11],
            "MILES": [2.5, 3.0, 4.0, 1.5, 5.0],
            "SIGNT1": ["I", "S", "I", "S", None],
            "SIGNT2": [None, "I", None, None, "I"],
            "SIGNT3": [None, None, None, None, None],
        }

        geometry = [
            LineString([(0, 0), (1, 1)]),
            LineString([(1, 1), (2, 2)]),
            LineString([(2, 2), (3, 3)]),
            LineString([(3, 3), (4, 4)]),
            LineString([(4, 4), (5, 5)]),
        ]

        return gpd.GeoDataFrame(
            data,
            geometry=geometry,
            crs="EPSG:4326",
        )

    def test_selects_only_georgia_interstate_records(self):
        """Keep Georgia records with an Interstate designation in any sign slot."""
        gdf = self.make_gdf()

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / "nhpn.shp"
            source.touch()
            output_dir = temp_path / "output"

            with (
                mock.patch.object(
                    extract_georgia_nhpn, "SOURCE", source
                ),
                mock.patch.object(
                    extract_georgia_nhpn, "OUTPUT_DIR", output_dir
                ),
                mock.patch.object(
                    extract_georgia_nhpn.gpd,
                    "read_file",
                    return_value=gdf,
                ) as read_file,
            ):
                result = extract_georgia_nhpn.extract_georgia_interstates()

            self.assertEqual(result["RECID"].tolist(), [1, 2, 5])
            self.assertTrue(output_dir.exists())
            read_file.assert_called_once_with(source)

    def test_raises_error_when_source_file_is_missing(self):
        """Raise FileNotFoundError when the source shapefile is unavailable."""
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "missing.shp"
            output_dir = Path(temp_dir) / "output"

            with (
                mock.patch.object(
                    extract_georgia_nhpn, "SOURCE", source
                ),
                mock.patch.object(
                    extract_georgia_nhpn, "OUTPUT_DIR", output_dir
                ),
            ):
                with self.assertRaises(FileNotFoundError):
                    extract_georgia_nhpn.extract_georgia_interstates()

    def test_raises_error_when_required_fields_are_missing(self):
        """Raise ValueError when the source dataset lacks required fields."""
        incomplete_gdf = self.make_gdf().drop(columns=["SIGNT3"])

        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "nhpn.shp"
            source.touch()
            output_dir = Path(temp_dir) / "output"

            with (
                mock.patch.object(
                    extract_georgia_nhpn, "OUTPUT_DIR", output_dir
                ),
                mock.patch.object(extract_georgia_nhpn, "SOURCE", source),
                mock.patch.object(
                    extract_georgia_nhpn.gpd,
                    "read_file",
                    return_value=incomplete_gdf,
                ),
            ):
                with self.assertRaisesRegex(
                    ValueError, "SIGNT3"
                ):
                    extract_georgia_nhpn.extract_georgia_interstates()

    def test_normalizes_interstate_sign_designations(self):
        """Recognize Interstate designations despite case and whitespace."""
        gdf = self.make_gdf()
        gdf.loc[0, "SIGNT1"] = " i "
        gdf.loc[1, "SIGNT2"] = "i"

        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "nhpn.shp"
            source.touch()
            output_dir = Path(temp_dir) / "output"

            with (
                mock.patch.object(
                    extract_georgia_nhpn, "OUTPUT_DIR", output_dir
                ),
                mock.patch.object(extract_georgia_nhpn, "SOURCE", source),
                mock.patch.object(
                    extract_georgia_nhpn.gpd,
                    "read_file",
                    return_value=gdf,
                ),
            ):
                result = extract_georgia_nhpn.extract_georgia_interstates()

        self.assertEqual(result["RECID"].tolist(), [1, 2, 5])

    def test_handles_string_state_fips_values(self):
        """Recognize Georgia FIPS codes stored as strings."""
        gdf = self.make_gdf()
        gdf["STFIPS"] = gdf["STFIPS"].astype(str)

        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "nhpn.shp"
            source.touch()
            output_dir = Path(temp_dir) / "output"

            with (
                mock.patch.object(
                    extract_georgia_nhpn, "OUTPUT_DIR", output_dir
                ),
                mock.patch.object(extract_georgia_nhpn, "SOURCE", source),
                mock.patch.object(
                    extract_georgia_nhpn.gpd,
                    "read_file",
                    return_value=gdf,
                ),
            ):
                result = extract_georgia_nhpn.extract_georgia_interstates()

        self.assertEqual(result["RECID"].tolist(), [1, 2, 5])

    def test_excludes_invalid_and_missing_state_fips_values(self):
        """Exclude records with invalid or missing state FIPS codes."""
        gdf = self.make_gdf()
        gdf["STFIPS"] = ["13", "13", "12", None, "invalid"]

        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "nhpn.shp"
            source.touch()
            output_dir = Path(temp_dir) / "output"

            with (
                mock.patch.object(
                    extract_georgia_nhpn, "OUTPUT_DIR", output_dir
                ),
                mock.patch.object(extract_georgia_nhpn, "SOURCE", source),
                mock.patch.object(
                    extract_georgia_nhpn.gpd,
                    "read_file",
                    return_value=gdf,
                ),
            ):
                result = extract_georgia_nhpn.extract_georgia_interstates()

        self.assertEqual(result["RECID"].tolist(), [1, 2])

    def test_returns_empty_geodataframe_when_no_interstates_match(self):
        """Return an empty GeoDataFrame when no records match the filters."""
        gdf = self.make_gdf()
        gdf["STFIPS"] = 12

        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "nhpn.shp"
            source.touch()
            output_dir = Path(temp_dir) / "output"

            with (
                mock.patch.object(
                    extract_georgia_nhpn, "OUTPUT_DIR", output_dir
                ),
                mock.patch.object(extract_georgia_nhpn, "SOURCE", source),
                mock.patch.object(
                    extract_georgia_nhpn.gpd,
                    "read_file",
                    return_value=gdf,
                ),
            ):
                result = extract_georgia_nhpn.extract_georgia_interstates()

        self.assertIsInstance(result, gpd.GeoDataFrame)
        self.assertTrue(result.empty)
        self.assertEqual(result.crs, gdf.crs)
