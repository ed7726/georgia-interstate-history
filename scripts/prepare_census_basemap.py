
"""Prepare Georgia county and place layers for the interstate map."""

from pathlib import Path

import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]

COUNTY_SOURCE = (
    ROOT / "data/raw/extracted/census2025/counties/"
    "cb_2025_us_county_500k.shp"
)

PLACES_SOURCE = (
    ROOT / "data/raw/extracted/census2025/places/"
    "cb_2025_13_place_500k.shp"
)


def main() -> None:
    """Prepare and export Georgia Census boundary layers."""

    output_dir = ROOT / "data/processed/census2025"
    output_dir.mkdir(parents=True, exist_ok=True)

    for source in [COUNTY_SOURCE, PLACES_SOURCE]:
        if not source.exists():
            raise FileNotFoundError(
                f"Source shapefile not found: {source}"
            )

    # Load and validate county data.
    counties = gpd.read_file(COUNTY_SOURCE)

    if "STATEFP" not in counties.columns:
        raise ValueError(
            "County dataset is missing required field: STATEFP"
        )

    # Filter Georgia counties and load Georgia places.
    counties = counties[counties["STATEFP"] == "13"].copy()
    places = gpd.read_file(PLACES_SOURCE)

    # Reproject both layers to WGS84 for Folium.
    counties = counties.to_crs(epsg=4326)
    places = places.to_crs(epsg=4326)

    # Save reusable GeoPackage layers.
    county_output = output_dir / "georgia_counties.gpkg"
    places_output = output_dir / "georgia_places.gpkg"

    counties.to_file(county_output, driver="GPKG")
    places.to_file(places_output, driver="GPKG")

    print("Georgia basemap preparation complete.")
    print(f"Counties: {len(counties):,}")
    print(f"Places: {len(places):,}")
    print(f"CRS: {counties.crs}")
    print(f"County output: {county_output}")
    print(f"Places output: {places_output}")


if __name__ == "__main__":
    main()
