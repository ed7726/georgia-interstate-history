import tempfile
import unittest
from pathlib import Path

from visualizations.build_interstate_map import normalize_folium_ids


class TestNormalizeFoliumIds(unittest.TestCase):
    """Tests for deterministic Folium HTML ID normalization."""

    def test_normalizes_embedded_ids_and_preserves_references(self):
        map_id = "map_" + "a" * 32
        geo_json_id = "geo_json_" + "b" * 32
        popup_id = "popup_" + "c" * 32
        unrelated_id = "custom_" + "d" * 32

        original_html = (
            f'<div id="{map_id}"></div>'
            f'<script>initialize({map_id});</script>'
            f'<div id="{geo_json_id}_styler"></div>'
            f'<div id="{popup_id}"></div>'
            f'<div id="{unrelated_id}"></div>'
        )

        expected_html = (
            '<div id="map_0000"></div>'
            '<script>initialize(map_0000);</script>'
            '<div id="geo_json_0001_styler"></div>'
            '<div id="popup_0002"></div>'
            f'<div id="{unrelated_id}"></div>'
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "test_map.html"
            output_path.write_text(original_html, encoding="utf-8")

            normalize_folium_ids(output_path)
            first_result = output_path.read_text(encoding="utf-8")

            self.assertEqual(first_result, expected_html)

            normalize_folium_ids(output_path)
            second_result = output_path.read_text(encoding="utf-8")

            self.assertEqual(second_result, first_result)


if __name__ == "__main__":
    unittest.main()