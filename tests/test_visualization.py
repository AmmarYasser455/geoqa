"""Tests for GeoQA's interactive maps."""

import geopandas as gpd
import pytest
from shapely.geometry import Point

from geoqa import profile
from geoqa.visualization import MapVisualizer


@pytest.mark.parametrize("geometries", [[None, None], [Point(), Point()], [None, Point()]])
@pytest.mark.parametrize("quality", [False, True])
def test_maps_render_without_displayable_geometries(geometries, quality):
    gdf = gpd.GeoDataFrame({"label": ["a", "b"]}, geometry=geometries, crs="EPSG:4326")
    result = profile(gdf)
    if quality:
        map_ = MapVisualizer(gdf).create_quality_map(result.geometry_results)
    else:
        map_ = result.show_map()
    stats = result.geometry_results
    assert stats["empty_count"] + stats["null_count"] == 2
    assert map_.location == [0, 0]
    assert map_.options["zoom"] == 2
    html = map_.get_root().render()
    assert "L.map(" in html
    assert "L.geoJson(" not in html


def test_map_centers_on_nonempty_features():
    gdf = gpd.GeoDataFrame(geometry=[None, Point(31, 30), Point()], crs="EPSG:4326")
    map_ = profile(gdf).show_map()
    assert map_.location == [30, 31]
    assert '"coordinates": [31.0, 30.0]' in map_.get_root().render()
