# NHPN Data Inspection Guide

## Purpose

This guide explains how to inspect National Highway Planning Network (NHPN) vector datasets before using them in the Georgia Interstate History project.

The inspection utility identifies dataset metadata, attribute fields, and sample records. Its purpose is to help determine which fields may be useful for identifying Georgia road segments and Interstate routes.

It does not modify the source dataset or automatically extract Georgia Interstate segments.

## 1. Obtain the NHPN Dataset

The NHPN dataset is available through the U.S. Department of Transportation's National Transportation Library:

- [NHPN dataset record](https://rosap.ntl.bts.gov/view/dot/54952)

Download the available dataset archive and extract its contents locally.

**Important:** Record the dataset edition and publication information. Different editions may contain different road records and attributes.

## 2. Prepare the Project Directory

Place the extracted NHPN files inside:

```text
data/
└── raw/
    └── [extracted NHPN files]
```

The `data/raw/` directory is excluded from Git tracking because the original dataset is not intended to be committed to this repository.

Locate the relevant shapefile or other supported vector dataset within the extracted files.

Supported formats:

- `.shp`
- `.gpkg`
- `.geojson`
- `.json`

## 3. Run the Inspection Utility

From the repository root, run:

```powershell
py scripts\inspect_nhpn.py
```

This searches the default `data/raw/` directory recursively.

To inspect a specific dataset:

```powershell
py scripts\inspect_nhpn.py data\raw\path\to\dataset.shp
```

If a dataset contains multiple layers, the utility inspects each available layer automatically.

To inspect a different directory:

```powershell
py scripts\inspect_nhpn.py data\raw\some_folder
```

To change the number of sample records:

```powershell
py scripts\inspect_nhpn.py data\raw\dataset.shp --sample 10
```

For command-line options:

```powershell
py scripts\inspect_nhpn.py --help
```

## 4. Understand the Output

The utility reports several types of information:

| Output | Description |
|---|---|
| Dataset path | Location of the inspected file |
| Geometry type | Type of geographic feature, such as LineString or MultiLineString |
| CRS | Coordinate reference system used by the dataset |
| Feature count | Number of geographic records, when available |
| Attribute fields | Available field names and their data types |
| Candidate fields | Fields whose names suggest state, route, signed route, or functional class information |
| Sample records | A preview of up to the requested number of records per layer |

Candidate fields are suggestions based on field names only. Their actual meaning must be verified using the dataset documentation and sample values.

Do not assume that a field identifies Georgia, Interstate routes, or any other geographic classification without verification.

## 5. Share Inspection Results

When reviewing the dataset, useful information to share includes:

- Dataset filename and edition.
- Geometry type and CRS.
- Feature count.
- Complete attribute field list and data types.
- Candidate fields and sample values.

Do not commit the downloaded NHPN archive or other raw source data to GitHub.

## 6. Next Steps

After inspecting the dataset:

1. Review the NHPN documentation and field definitions.
2. Identify which attributes can reliably distinguish state and route classifications.
3. Determine how Georgia Interstate records can be selected.
4. Compare the NHPN records with current Georgia Department of Transportation GIS data.
5. Document source editions, transformations, and any limitations before creating processed project data.

No geographic extraction or historical event verification should be performed solely from candidate field names.