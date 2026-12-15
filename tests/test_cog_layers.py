"""COG layers in geeViz's Map, beside Earth Engine layers: drawn by
georest's view server (georest.view.cog_layer), never turned into Earth
Engine images. Needs georest[cog]; no Earth Engine calls for the COGs."""
import json

import numpy as np
import pytest

pytest.importorskip("rio_tiler")

import geeViz.geeView as gv  # noqa: E402
from georest.cog import make_test_cogs, write_cog  # noqa: E402
from georest.view import _cogroutes  # noqa: E402
from georest.view._document import validate  # noqa: E402

ee = gv.ee


@pytest.fixture(scope="module")
def cogs(tmp_path_factory):
    return make_test_cogs(tmp_path_factory.mktemp("cogs"), plain=False)


@pytest.fixture
def m():
    m = gv.mapper()
    m.setSkin("geoview")
    return m


def doc_of(m):
    return validate(m._build_document())


def test_a_cog_draws_beside_an_earth_engine_layer(m, cogs):
    m.addLayer(ee.Image(1), {"min": 0, "max": 1}, "One")
    m.addLayer(cogs["landcover"]["2019"], {}, "Land cover")
    doc = doc_of(m)
    assert [lay["type"] for lay in doc["layers"]] == ["ee.image", "cog"]
    cog = doc["layers"][1]
    assert cog["name"] == "Land cover" and cog["source"]["id"] in _cogroutes.REGISTRY
    assert cog["viz"]["classLegendDict"]["Forest"] == "1b7837"
    # the tiles come from georest's view server in this process
    from georest.view._server import server
    assert doc["cog"] == {"base": server().base}


def test_a_document_without_cogs_has_no_cog_base(m):
    m.addLayer(ee.Image(1), {"min": 0, "max": 1}, "One")
    assert doc_of(m)["cog"] is None


def test_an_asset_id_ending_in_tif_stays_an_earth_engine_asset(m, monkeypatch):
    seen = []
    monkeypatch.setattr(gv.mapper, "_ee_from_asset", staticmethod(lambda a, **k: seen.append(a) or ee.Image(1)))
    m.addLayer("projects/x/assets/y.tif", {"min": 0, "max": 1}, "Asset")
    assert seen == ["projects/x/assets/y.tif"]
    assert [lay["type"] for lay in doc_of(m)["layers"]] == ["ee.image"]


def test_the_original_skin_says_cogs_need_geoview(cogs):
    m = gv.mapper()
    m.setSkin("original")
    with pytest.raises(ValueError, match="geoView skin"):
        m.addLayer(cogs["landcover"]["2019"])


def test_a_cog_time_lapse(m, cogs):
    m.addTimeLapse(cogs["landcover"], {"canAreaChart": True}, "Land cover")
    (layer,) = doc_of(m)["layers"]
    assert layer["type"] == "cog.timelapse"
    assert [f["label"] for f in layer["source"]["frames"]] == ["2019", "2020", "2021", "2022", "2023"]


def test_cog_wind_layers(m, cogs):
    m.addWindLayer(cogs["wind"]["2024-01-01T00"], {"units": "mph"})
    m.addWindTimeLapse(cogs["wind"], {"units": "mph"}, "Front")
    a, b = doc_of(m)["layers"]
    assert (a["type"], b["type"]) == ("cog", "cog.timelapse")
    assert a["viz"]["windParticles"] and b["viz"]["windUnits"] == "mi/hr"
    assert "windQueryItem" not in a["viz"]  # a COG's query goes to the view server


def test_the_document_carries_ids_not_paths(m, cogs):
    m.addLayer(cogs["ndvi"]["2024-07"], {"min": 0, "max": 0.8})
    assert "ndvi_2024_07" not in json.dumps(doc_of(m))


def test_wind_viz_is_the_shared_one():
    from geeViz import weather
    from georest.view import _wind
    assert weather._wind_vizzes is _wind.wind_vizzes
    assert weather.WIND_TILE_MIN_MS == -40.0 and weather.DEFAULT_MAX_SPEED is _wind.DEFAULT_MAX_SPEED


def test_a_unit_alias_no_longer_breaks_the_wind_legend():
    from geeViz import weather

    class Q:
        def serialize(self):
            return "Q"
    s, p = weather._wind_vizzes({"units": "mph"})
    merged = weather._merged_viz({"units": "mph"}, s, p, Q())
    assert merged["windQueryItem"] == "Q" and list(merged["classLegendDict"])[0].endswith("mi/hr")


def test_center_object_on_cogs_and_boxes(m, cogs):
    from georest.cog import COGSource
    w, s, e, n = COGSource(cogs["landcover"]["2019"]).describe().bounds_4326
    m.centerObject(cogs["landcover"])
    m.centerObject([-106, 39, -104, 41], zoom=9)
    first, second = [c for c in m.mapCommandList if c.startswith("synchronousCenterObject(")]
    poly = json.loads(first[len("synchronousCenterObject("):-1])
    xs = [p[0] for p in poly["coordinates"][0]]
    ys = [p[1] for p in poly["coordinates"][0]]
    assert poly["type"] == "Polygon"
    assert abs(min(xs) - w) < 1e-9 and abs(max(xs) - e) < 1e-9 and abs(min(ys) - s) < 1e-9 and abs(max(ys) - n) < 1e-9
    assert json.loads(second[len("synchronousCenterObject("):-1])["coordinates"][0][0] == [-106, 39]


def test_a_stac_scene_draws_beside_an_earth_engine_layer(m, cogs, monkeypatch):
    import georest.cloud.open as cloud_open
    from georest.cog import COGSource as _COG
    # no catalog: every file opens as one local COG (open_asset for one scene; to_collection opens
    # files with _open and fetches the collection once, with _collection_doc)
    monkeypatch.setattr(cloud_open, "open_asset", lambda row, asset=None: _COG(cogs["landcover"]["2019"]))
    monkeypatch.setattr(cloud_open, "_open", lambda row, asset, docs: _COG(cogs["landcover"]["2019"]))
    monkeypatch.setattr(cloud_open, "_collection_doc", lambda catalog, collection: {})
    m.addLayer(ee.Image(1), {"min": 0, "max": 1}, "One")
    m.addLayer({"catalog": "earth-search", "collection": "x", "id": "a"}, {"asset": "visual"}, "Scene")
    m.addTimeLapse([{"catalog": "earth-search", "collection": "x", "id": "a", "datetime": "2024-07-01T00:00:00Z"},
                    {"catalog": "earth-search", "collection": "x", "id": "b", "datetime": "2024-08-01T00:00:00Z"}],
                   {"asset": "visual"}, "Scenes")
    types = [lay["type"] for lay in doc_of(m)["layers"]]
    assert types == ["ee.image", "cog", "cog.timelapse"]
