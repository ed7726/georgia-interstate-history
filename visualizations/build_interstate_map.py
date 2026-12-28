
"""Build an interactive Georgia Interstate map with Census boundaries."""

from html import escape
from pathlib import Path

import folium
import geopandas as gpd
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT / "data" / "processed" / "nhpn2015"
    / "georgia_interstates_ntad2015.gpkg"
)

COUNTY_SOURCE = (
    ROOT / "data" / "processed" / "census2025"
    / "georgia_counties.gpkg"
)

PLACES_SOURCE = (
    ROOT / "data" / "processed" / "census2025"
    / "georgia_places.gpkg"
)

OUTPUT = ROOT / "visualizations" / "georgia_interstate_map.html"

LAYER_NAME = "georgia_interstates"

# Major Georgia cities and towns selected for map labels.
CITY_LABELS = [
    "Atlanta",
    "Augusta",
    "Columbus",
    "Macon",
    "Savannah",
    "Athens",
    "Albany",
    "Warner Robins",
    "Marietta",
    "Roswell",
    "Gainesville",
    "Dalton",
    "Rome",
    "Valdosta",
    "Brunswick",
    "Statesboro",
    "Hinesville",
    "LaGrange",
    "Douglasville",
    "Dublin",
    "Thomasville",
    "Pooler",
    "Kennesaw",
    "Smyrna",
    "Alpharetta",
    "Johns Creek",
]

# Distinct colors for the Georgia Interstate routes.
ROUTE_COLORS = {
    "16": "#e41a1c",
    "20": "#377eb8",
    "24": "#4daf4a",
    "59": "#984ea3",
    "75": "#ff7f00",
    "85": "#a65628",
    "95": "#f781bf",
    "185": "#999999",
    "285": "#66c2a5",
    "475": "#fc8d62",
    "516": "#8da0cb",
    "520": "#e78ac3",
    "575": "#a6d854",
    "675": "#ffd92f",
    "985": "#1b9e77",
}


def get_route_associations(gdf: gpd.GeoDataFrame) -> pd.DataFrame:
    """Expand Interstate sign designations into one row per route association."""
    associations = []

    for slot in (1, 2, 3):
        type_field = f"SIGNT{slot}"
        number_field = f"SIGNN{slot}"

        mask = (
            gdf[type_field]
            .astype(str)
            .str.strip()
            .str.upper()
            .eq("I")
        )

        selected = gdf.loc[mask].copy()
        selected["route"] = selected[number_field].astype(str).str.strip()

        selected = selected[
            selected["route"].notna()
            & selected["route"].ne("")
            & selected["route"].ne("nan")
        ]

        associations.append(selected)

    result = pd.concat(associations, ignore_index=True)
    result = result.drop_duplicates(subset=["RECID", "route"])

    return result


def add_geographic_background(
    m: folium.Map,
    counties: gpd.GeoDataFrame,
    places: gpd.GeoDataFrame,
) -> None:
    """Add Georgia county boundaries, state outline, and selected city labels."""

    # County polygons: subtle fill and boundary lines.
    county_group = folium.FeatureGroup(
        name="Georgia County Boundaries",
        show=True,
    )

    folium.GeoJson(
        counties,
        style_function=lambda feature: {
            "color": "#858585",
            "weight": 0.7,
            "opacity": 0.65,
            "fillColor": "#eeeae0",
            "fillOpacity": 0.22,
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["NAME"],
            aliases=["County:"],
            sticky=True,
        ),
    ).add_to(county_group)

    county_group.add_to(m)

    # Dissolve all county polygons into one Georgia state outline.
    state_boundary = counties.geometry.union_all()

    state_group = folium.FeatureGroup(
        name="Georgia State Outline",
        show=True,
    )

    folium.GeoJson(
        state_boundary.__geo_interface__,
        style_function=lambda feature: {
            "color": "#303030",
            "weight": 2.5,
            "opacity": 1,
            "fillOpacity": 0,
        },
        name="Georgia State Boundary",
    ).add_to(state_group)

    state_group.add_to(m)

    # Add labels for selected cities and towns.
    selected_places = places[
        places["NAME"].isin(CITY_LABELS)
    ].copy()

    label_group = folium.FeatureGroup(
        name="Major Cities and Towns",
        show=True,
    )

    for _, place in selected_places.iterrows():
        # A representative point stays inside the place polygon.
        point = place.geometry.representative_point()
        city_name = escape(place["NAME"])

        folium.Marker(
            location=[point.y, point.x],
            icon=folium.DivIcon(
                icon_size=(130, 20),
                icon_anchor=(65, 10),
                html=f"""
                <div style="
                    font-size: 11px;
                    font-weight: 600;
                    color: #292929;
                    text-align: center;
                    white-space: nowrap;
                    text-shadow:
                        -1px -1px 2px white,
                        1px 1px 2px white,
                        -1px 1px 2px white,
                        1px -1px 2px white;
                ">{city_name}</div>
                """,
            ),
            tooltip=place["NAME"],
        ).add_to(label_group)

    label_group.add_to(m)

    print(f"Added {len(selected_places)} city and town labels.")


def add_interstate_routes(
    m: folium.Map,
    gdf: gpd.GeoDataFrame,
) -> None:
    """Add individually selectable Interstate route layers."""

    associations = get_route_associations(gdf)

    for route in sorted(
        associations["route"].unique(),
        key=lambda value: int(value),
    ):
        route_data = associations[
            associations["route"] == route
        ]

        color = ROUTE_COLORS.get(route, "#333333")

        feature_group = folium.FeatureGroup(
            name=f"I-{route}",
            show=True,
        )

        for _, record in route_data.iterrows():
            popup_html = f"""
            <div style="width: 230px;">
                <h4>I-{route}</h4>
                <b>NHPN Record ID:</b> {record['RECID']}<br>
                <b>Functional Class:</b> {record['FCLASS']}<br>
                <b>Reported Segment Length:</b>
                {record['MILES']} miles<br>
                <b>Dataset Version:</b> {record['VERSION']}
            </div>
            """

            folium.GeoJson(
                record.geometry,
                style_function=lambda feature, color=color: {
                    "color": color,
                    "weight": 3,
                    "opacity": 0.85,
                },
                highlight_function=lambda feature: {
                    "weight": 6,
                    "opacity": 1,
                },
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=f"I-{route} | RECID {record['RECID']}",
            ).add_to(feature_group)

        feature_group.add_to(m)


def create_map(
    gdf: gpd.GeoDataFrame,
    counties: gpd.GeoDataFrame,
    places: gpd.GeoDataFrame,
) -> folium.Map:
    """Create the interactive Georgia Interstate map."""

    minx, miny, maxx, maxy = counties.total_bounds

    center = [
        (miny + maxy) / 2,
        (minx + maxx) / 2,
    ]

    # No external tile provider is used.
    m = folium.Map(
        location=center,
        zoom_start=7,
        tiles=None,
        control_scale=True,
    )

    add_geographic_background(m, counties, places)
    add_interstate_routes(m, gdf)

    folium.LayerControl(
        collapsed=False,
        position="topright",
    ).add_to(m)

    # Fit the map to Georgia's geographic extent.
    m.fit_bounds([
        [miny, minx],
        [maxy, maxx],
    ])

    # Source and methodology information.
    footer_html = """
    <div style="
        position: fixed;
        bottom: 20px;
        left: 20px;
        z-index: 9999;
        background: white;
        padding: 10px 14px;
        border: 1px solid #aaa;
        border-radius: 5px;
        font-size: 12px;
        max-width: 330px;
    ">
        <b>Georgia Interstate Network</b><br>
        <b>Highway data:</b> FHWA National Highway Planning Network<br>
        <b>NHPN version:</b> 14.05 / NTAD 2015 distribution<br>
        <b>Boundary data:</b> U.S. Census Bureau, 2025<br>
        <b>Route selection:</b> Interstate sign designations<br>
        <b>Coordinate system:</b> EPSG:4326<br>
        <i>Planning network representation; not a historical
        alignment record.</i>
    </div>
    """

    m.get_root().html.add_child(folium.Element(footer_html))

    return m


def main() -> None:
    """Load source layers and generate the HTML map."""

    for path in (SOURCE, COUNTY_SOURCE, PLACES_SOURCE):
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {path}")

    print("Loading Georgia Interstate data...")
    gdf = gpd.read_file(SOURCE, layer=LAYER_NAME)

    required_fields = {
        "RECID",
        "FCLASS",
        "MILES",
        "VERSION",
        "SIGNT1",
        "SIGNN1",
        "SIGNT2",
        "SIGNN2",
        "SIGNT3",
        "SIGNN3",
    }

    missing = required_fields.difference(gdf.columns)

    if missing:
        raise ValueError(f"Missing required fields: {sorted(missing)}")

    print(f"Loaded {len(gdf):,} physical NHPN records.")

    print("Loading Census boundary data...")
    counties = gpd.read_file(COUNTY_SOURCE)
    places = gpd.read_file(PLACES_SOURCE)

    # Ensure all layers use WGS84.
    gdf = gdf.to_crs(epsg=4326)
    counties = counties.to_crs(epsg=4326)
    places = places.to_crs(epsg=4326)

    print(f"Loaded {len(counties):,} Georgia counties.")
    print(f"Loaded {len(places):,} Georgia places.")

    associations = get_route_associations(gdf)

    print(
        f"Found {len(associations):,} unique "
        "record-route associations."
    )

    print("Building interactive map...")

    m = create_map(gdf, counties, places)
    m.save(OUTPUT)

    print("\nMap created successfully.")
    print(f"Output: {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
