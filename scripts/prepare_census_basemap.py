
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

OUTPUT_DIR = ROOT / "data/processed/census2025"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load and filter Georgia counties.
counties = gpd.read_file(COUNTY_SOURCE)
counties = counties[counties["STATEFP"] == "13"].copy()

# Load Georgia places.
places = gpd.read_file(PLACES_SOURCE)

# Reproject both layers to WGS84 for Folium.
counties = counties.to_crs(epsg=4326)
places = places.to_crs(epsg=4326)

# Save reusable GeoPackage layers.
county_output = OUTPUT_DIR / "georgia_counties.gpkg"
places_output = OUTPUT_DIR / "georgia_places.gpkg"

counties.to_file(county_output, driver="GPKG")
places.to_file(places_output, driver="GPKG")

print("Georgia basemap preparation complete.")
print(f"Counties: {len(counties):,}")
print(f"Places: {len(places):,}")
print(f"CRS: {counties.crs}")
print(f"County output: {county_output}")
print(f"Places output: {places_output}")
