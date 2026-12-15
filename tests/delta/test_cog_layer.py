"""Delta: a COG layer beside an Earth Engine layer. Both draw, and Query on
the COG returns the file's value (from georest's view server), not a color.

Needs Earth Engine, the local eeCreds proxy, georest[cog], and a network.
"""
import time

import pytest

pytestmark = pytest.mark.live
pytest.importorskip("rio_tiler")

MAP_CENTER = (750, 437)
HERE = (-105.19, 40.645)  # inside the example scene
LANDCOVER = []  # the file the map shows, for reading the same point in Python


def build(Map):
    import tempfile

    import geeViz.geeView as gv
    from georest.cog import make_test_cogs

    cogs = make_test_cogs(tempfile.mkdtemp(), plain=False)
    LANDCOVER.append(cogs["landcover"]["2019"])
    Map.addLayer(gv.ee.Image("USGS/SRTMGL1_003"),
                 {"min": 1500, "max": 3000}, "Elevation (Earth Engine)")
    Map.addLayer(cogs["landcover"]["2019"], {}, "Land cover (COG)")
    Map.setCenter(HERE[0], HERE[1], 14)
    Map.turnOnInspector()


@pytest.fixture
def page(live_map):
    return live_map(build)


def wait_for(page, js, arg=None, timeout=90):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if page.evaluate(js, arg):
            return
        time.sleep(0.25)
    raise AssertionError("timed out waiting for: " + js + " " + repr(getattr(page, "delta_errors", None)))


def test_both_draw_and_query_reads_the_cog_value(page):
    layers = page.evaluate("__delta.store.get().layers.map(l => ({name: l.name, kind: l.kind, legend: !!l.legend}))")
    names = [lay["name"] for lay in layers]
    assert names == ["Elevation (Earth Engine)", "Land cover (COG)"], layers
    cog = page.evaluate("__delta.store.get().layers.find(l => l.name === 'Land cover (COG)').viz.cog")
    assert cog["base"].startswith("http://127.0.0.1:") and len(cog["ids"]) == 1
    page.mouse.click(*MAP_CENTER)
    wait_for(page, "__delta.store.get().querying === false && __delta.store.get().results.some(r => r.title === 'Land cover (COG)')")
    r = page.evaluate("__delta.store.get().results.find(r => r.title === 'Land cover (COG)')")
    band = r["data"]["bands"][0]
    # the value Python reads at the clicked point, and its class name
    from georest.cog import COGSource
    from georest.cog._examples import CLASSES
    pt = r["data"]["point"]
    expected = COGSource(LANDCOVER[-1]).sample_points([pt["lng"]], [pt["lat"]]).loc[0, "landcover"]
    assert band["band"] == "landcover" and band["value"] == expected, r
    assert band["label"] == CLASSES[int(expected)][0], r
    assert "tile colors" not in (r.get("meta") or "")
