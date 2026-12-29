
"""Extract Georgia Interstate records from the 2015 NHPN dataset."""

from pathlib import Path

import geopandas as gpd
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT
    / "data"
    / "raw"
    / "extracted"
    / "ntad2015_contents"
    / "NTAD2015_SHP_Final_NHPN"
    / "nhpn.shp"
)

OUTPUT_DIR = ROOT / "data" / "processed" / "nhpn2015"

SIGN_TYPE_FIELDS = ["SIGNT1", "SIGNT2", "SIGNT3"]


def extract_georgia_interstates() -> gpd.GeoDataFrame:
    """Load NHPN data and select Georgia Interstate sign-route records."""
    if not SOURCE.exists():
        raise FileNotFoundError(f"Source shapefile not found: {SOURCE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    gdf = gpd.read_file(SOURCE)

    required_fields = {
        "STFIPS",
        "FCLASS",
        "MILES",
        *SIGN_TYPE_FIELDS,
    }
    missing_fields = required_fields.difference(gdf.columns)

    if missing_fields:
        raise ValueError(
            f"Source dataset is missing required fields: "
            f"{sorted(missing_fields)}"
        )

    state_codes = pd.to_numeric(gdf["STFIPS"], errors="coerce")
    georgia = gdf.loc[state_codes == 13].copy()

    interstate_mask = (
        georgia[SIGN_TYPE_FIELDS]
        .apply(
            lambda column: (
                column.astype(str).str.strip().str.upper() == "I"
            )
        )
        .any(axis=1)
    )

    interstates = georgia.loc[interstate_mask].copy()

    return interstates


def main() -> None:
    """Run the extraction and export the results."""
    print("Loading and filtering the NHPN dataset...")

    interstates = extract_georgia_interstates()

    csv_path = OUTPUT_DIR / "georgia_interstates_ntad2015.csv"
    gpkg_path = OUTPUT_DIR / "georgia_interstates_ntad2015.gpkg"

    # CSV is useful for tabular inspection; geometry is preserved in GPKG.
    interstates.drop(columns="geometry").to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig",
    )

    interstates.to_file(
        gpkg_path,
        layer="georgia_interstates",
        driver="GPKG",
    )

    print("\nExtraction complete.")
    print(f"Georgia Interstate records: {len(interstates):,}")
    print(f"CSV: {csv_path.relative_to(ROOT)}")
    print(f"GeoPackage: {gpkg_path.relative_to(ROOT)}")

    print("\nFunctional-class distribution:")
    print(interstates["FCLASS"].value_counts(dropna=False).sort_index())

    print("\nTotal network length (reported NHPN miles):")
    print(f"{interstates['MILES'].sum():,.2f} miles")


if __name__ == "__main__":
    main()
