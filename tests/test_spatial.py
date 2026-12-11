"""Tests for per-feature measurements through GeoQA's public API."""

import geopandas as gpd
import pytest
from shapely.geometry import Polygon, box

from geoqa import profile


@pytest.mark.parametrize("inactive_geometry", [False, True])
def test_geometry_stats_uses_active_geometry_column(inactive_geometry):
    gdf = gpd.GeoDataFrame(
        {"footprint": [box(1, 2, 3, 6), Polygon(), None]},
        geometry="footprint",
        crs="EPSG:3857",
        index=["first", "second", "second"],
    )
    if inactive_geometry:
        gdf["geometry"] = gpd.GeoSeries([box(20, 20, 21, 21)] * 3, index=gdf.index, crs=gdf.crs)

    stats = profile(gdf).geometry_stats()

    assert stats["index"].tolist() == list(gdf.index)
    assert stats["area"].tolist() == [8.0, 0.0, 0.0]
    assert stats["length"].tolist() == [12.0, 0.0, 0.0]
    assert stats["is_empty"].tolist() == [False, True, True]
    assert stats.loc[0, "centroid_x"] == 2
    assert stats.loc[0, "centroid_y"] == 4
