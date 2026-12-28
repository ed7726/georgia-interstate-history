"""Inspect NHPN shapefiles and other vector datasets.

This utility reports dataset metadata without modifying the source data.
"""

import argparse
import sys
from pathlib import Path

SUPPORTED_EXTENSIONS = {".shp", ".gpkg", ".geojson", ".json"}

# Field-name hints only. These do not establish what a field actually means.
FIELD_HINTS = {
    "state": ("state", "st_abbr", "st_fips"),
    "route": ("route", "rte", "route_id", "route_num"),
    "signed route": ("signed", "sign"),
    "functional class": ("func", "fclass", "functional"),
}


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Inspect an NHPN vector dataset or a directory containing datasets."
    )
    parser.add_argument(
        "path",
        nargs="?",
        help="Path to a shapefile, vector dataset, or directory.",
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=5,
        help="Number of sample records to display (default: 5).",
    )
    return parser.parse_args()


def find_datasets(path):
    """Return supported vector datasets from a file or directory."""
    if path.is_file():
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {path.suffix}")
        return [path]

    if path.is_dir():
        return sorted(
            item for item in path.rglob("*")
            if item.is_file() and item.suffix.lower() in SUPPORTED_EXTENSIONS
        )

    raise FileNotFoundError(f"Path does not exist: {path}")


def report_field_candidates(columns):
    """Highlight potentially useful fields based on their names."""
    print("\nPotentially relevant fields (name-based suggestions only):")

    found = False
    for category, hints in FIELD_HINTS.items():
        matches = [
            column for column in columns
            if any(hint in str(column).lower() for hint in hints)
        ]

        if matches:
            found = True
            print(f"  {category}: {', '.join(map(str, matches))}")

    if not found:
        print("  No obvious candidates found.")


def inspect_layer(path, layer_name, gpd, pyogrio, sample_size):
    """Inspect one layer within a vector dataset."""
    try:
        info = pyogrio.read_info(path, layer=layer_name)
        frame = gpd.read_file(
            path,
            layer=layer_name,
            rows=sample_size,
        )

        print(f"\nLayer: {layer_name}")
        print(f"Geometry type: {info['geometry_type']}")
        print(f"CRS: {info['crs']}")

        feature_count = info["features"]
        if feature_count is None or feature_count < 0:
            print("Feature count: unavailable")
        else:
            print(f"Feature count: {feature_count:,}")

        print("\nAttribute fields:")
        for column, dtype in zip(info["fields"], info["dtypes"]):
            print(f"  {column}: {dtype}")

        report_field_candidates(info["fields"])

        print(f"\nSample records (up to {sample_size}):")
        print(frame.to_string(index=False))

        return True

    except Exception as exc:
        print(f"Could not inspect layer '{layer_name}': {exc}")
        return False


def inspect_dataset(path, gpd, sample_size):
    """Inspect every available layer in one vector dataset."""
    import pyogrio

    print("\n" + "=" * 70)
    print(f"Dataset: {path}")
    print("=" * 70)

    try:
        layers = pyogrio.list_layers(path)
    except Exception as exc:
        print(f"Could not read dataset: {exc}")
        return False

    if len(layers) == 0:
        print("No layers found in dataset.")
        return False

    success = True

    for layer in layers:
        layer_name = layer[0]
        if not inspect_layer(path, layer_name, gpd, pyogrio, sample_size):
            success = False

    return success


def main():
    args = parse_args()

    if args.sample < 0:
        print("Error: --sample must be zero or greater.")
        return 1

    if args.path:
        target = Path(args.path).expanduser()
    else:
        target = Path(__file__).resolve().parents[1] / "data" / "raw"

    if not target.exists():
        if args.path is None:
            print(f"No supported vector datasets found in: {target}")
            return 0

        print(f"Error: Path does not exist: {target}")
        return 1

    try:
        datasets = find_datasets(target)
    except (ValueError, FileNotFoundError) as exc:
        print(f"Error: {exc}")
        return 1

    if not datasets:
        print(f"No supported vector datasets found in: {target}")
        return 0

    try:
        import geopandas as gpd
        import pyogrio
    except ImportError as exc:
        print(f"Error: Required geospatial dependency is missing: {exc.name}")
        print("Install project dependencies with: py -m pip install -r requirements.txt")
        return 1

    print(f"Found {len(datasets)} dataset(s).")

    all_successful = True

    for dataset in datasets:
        if not inspect_dataset(dataset, gpd, args.sample):
            all_successful = False

    return 0 if all_successful else 1


if __name__ == "__main__":
    sys.exit(main())
