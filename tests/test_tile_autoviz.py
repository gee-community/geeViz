"""autoViz on a tile layer in geeViz: georest.tiles reads what the service
publishes about its colors (legend or ramp, values, deepest zoom, title),
and the tile layer carries it into the map document, as in georest's Map.

Needs Earth Engine for geeView's import (nothing is computed)."""
import pytest

import geeViz.geeView as gv
from georest import tiles
from georest.view._document import validate

URL = "https://example.com/arcgis/rest/services/LandCover/MapServer/tile/{z}/{y}/{x}"


@pytest.fixture
def m(monkeypatch):
    published = {"classLegendDict": {"Water": "0000ff", "Forest": "228b22"}, "maxZoom": 13, "name": "Land cover",
                 "colorValues": [["000000", None]]}
    monkeypatch.setattr(tiles, "describe", lambda url, viz=None: dict(published))
    m = gv.mapper()
    m.setSkin("geoview")
    return m


def test_add_layer_with_autoviz_carries_the_services_colors(m):
    m.addLayer(URL, {"autoViz": True, "canAreaChart": True})
    layer = validate(m._build_document())["layers"][-1]
    assert layer["type"] == "xyz" and layer["name"] == "Land cover"
    assert layer["source"] == {"url": URL, "maxZoom": 13}
    assert layer["viz"]["classLegendDict"] == {"Water": "0000ff", "Forest": "228b22"}
    assert layer["viz"]["colorValues"] == [["000000", None]]
    assert layer["viz"]["canAreaChart"] is True
    assert "autoViz" not in layer["viz"]


def test_what_is_given_wins(m):
    m.addLayer(URL, {"autoViz": True, "maxZoom": 10}, "Mine")
    layer = validate(m._build_document())["layers"][-1]
    assert layer["name"] == "Mine" and layer["source"]["maxZoom"] == 10


def test_add_tile_layer_takes_a_viz(m):
    m.addTileLayer(URL, viz={"autoViz": True})
    layer = validate(m._build_document())["layers"][-1]
    assert layer["source"]["maxZoom"] == 13 and layer["viz"]["classLegendDict"]["Water"] == "0000ff"


def test_vector_files_lidar_and_tile_archives_go_through_georest(tmp_path):
    """Anything georest maps that is not Earth Engine is added by georest's
    own Map.addLayer and kept as the document layer it builds."""
    import geopandas as gpd
    from shapely.geometry import box

    from georest import vector
    path = str(tmp_path / "plots.parquet")
    vector.write_vector(gpd.GeoDataFrame({"n": [1, 2]}, geometry=[box(0, 0, 1, 1), box(2, 2, 3, 3)], crs=4326), path)
    m = gv.mapper()
    m.setSkin("geoview")
    m.addLayer(path, {"serve": True}, "Plots")
    m.addLayer(path, {}, "Plots whole")
    doc = validate(m._build_document())
    assert [(l["type"], l["name"]) for l in doc["layers"][-2:]] == [("vector", "Plots"), ("geojson", "Plots whole")]
    assert doc["cog"]["base"]
