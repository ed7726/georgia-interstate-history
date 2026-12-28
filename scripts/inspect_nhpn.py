"""List downloaded NHPN files and inspect common vector datasets."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def main():
    files = sorted(p for p in RAW.rglob("*") if p.is_file())
    if not files:
        print("No raw files found. Download and extract the NHPN archives into data/raw/ first.")
        return
    for path in files:
        print(f"{path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")
    try:
        import geopandas as gpd
    except ImportError:
        print("Install requirements.txt to inspect geospatial layers.")
        return
    candidates = [p for p in files if p.suffix.lower() in {".shp", ".gpkg", ".geojson"}]
    for path in candidates:
        try:
            frame = gpd.read_file(path, rows=5)
            print(f"\\n--- {path.relative_to(ROOT)} ---")
            print("CRS:", frame.crs)
            print("Columns:", list(frame.columns))
            print(frame.head())
        except Exception as exc:
            print(f"Could not inspect {path.name}: {exc}")


if __name__ == "__main__":
    main()
