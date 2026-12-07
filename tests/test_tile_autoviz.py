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
