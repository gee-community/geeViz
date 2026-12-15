"""geeViz.windninja: the Earth Engine wrapper around georest.weather.windninja.

The WindNinja run itself (the domain grid, the command, the elevation, the
file names) is georest's and tested there (georest/tests/test_windninja.py).
Here: what geeViz adds, offline with a stand-in for ``ee``, and the live
Marshall Fire hour read back through Earth Engine (needs WindNinja, Earth
Engine and GEEVIZ_HRRR_BUCKET).
"""
import datetime
import os

import pytest

from geeViz import windninja as wn
from georest.weather import hrrr as georest_hrrr
from georest.weather import windninja as georest_wn

D = datetime.datetime


class _FakeImage:
    def __init__(self, uri):
        self.uri, self.bands, self.props = uri, None, {}

    def rename(self, bands):
        self.bands = list(bands)
        return self

    def set(self, props):
        self.props.update(props)
        return self


class _FakeEE:
    """Enough of ``ee`` for the wrapper: loadGeoTIFF and ImageCollection."""

    class Image:
        loadGeoTIFF = staticmethod(_FakeImage)

    @staticmethod
    def ImageCollection(images):
        return list(images)


MARSHALL = [-105.40, 39.88, -105.08, 40.06]


def test_the_windninja_run_is_georests():
    for name in ("command", "domain_crs", "check_size", "find_windninja", "file_name", "speed_direction", "uv",
                 "MAX_CELLS"):
        assert getattr(wn, name) is getattr(georest_wn, name), name


def test_a_bucket_is_required(monkeypatch):
    monkeypatch.delenv("GEEVIZ_HRRR_BUCKET", raising=False)
    with pytest.raises(ValueError, match="bucket"):
        wn.getWindNinja(MARSHALL, "2021-12-30T18:00", "2021-12-30T19:00", verbose=False)


def test_georest_runs_windninja_into_the_bucket_and_earth_engine_reads_it(monkeypatch):
    import pandas as pd
    asked = {}

    def get_wn(region, start, end, out=None, **k):
        asked.update(region=region, out=out, **k)
        files = georest_hrrr.HRRRFiles()
        t = D(2021, 12, 30, 18)
        files["2021-12-30T18:00Z"] = f"{out}/windninja/v2/a.tif"
        files.table = pd.DataFrame([{"label": "2021-12-30T18:00Z", "valid_time": t, "run_time": t,
                                     "lead_hours": 0, "source": "analysis", "file": f"{out}/windninja/v2/a.tif",
                                     "hrrr_file": f"{out}/v2/h.tif", "name": "windninja/v2/a.tif"}])
        files.units, files.bands = {"u": "m/s", "v": "m/s"}, ["u", "v"]
        return files

    monkeypatch.setattr(georest_wn, "getWindNinja", get_wn)
    monkeypatch.setattr(wn, "ee", _FakeEE)
    (img,) = wn.getWindNinja(MARSHALL, "2021-12-30T18:00", "2021-12-30T19:00", resolution=200,
                             vegetation="brush", bucket="gs://b/p", verbose=False)
    assert asked["out"] == "gs://b/p" and asked["region"] == tuple(MARSHALL)
    assert asked["resolution"] == 200 and asked["vegetation"] == "brush"
    assert img.uri == "gs://b/p/windninja/v2/a.tif" and img.bands == ["u", "v"]
    assert img.props["wx_model"] == "hrrr+windninja" and img.props["windninja_resolution"] == 200
    assert img.props["windninja_vegetation"] == "brush" and img.props["windninja_height"] == 10
    assert img.props["hrrr_file"] == "gs://b/p/v2/h.tif" and img.props["system:time_start"] == 1640887200000


@pytest.mark.live
def test_one_hour_of_the_marshall_fire():
    bucket = os.environ.get("GEEVIZ_HRRR_BUCKET")
    if not bucket:
        pytest.skip("set GEEVIZ_HRRR_BUCKET to run")
    try:
        wn.find_windninja()
    except FileNotFoundError:
        pytest.skip("WindNinja is not installed")
    import geeViz.geeView as gv
    ee = gv.ee
    col = wn.getWindNinja(MARSHALL, "2021-12-30T18:00", "2021-12-30T19:00", bucket=bucket, verbose=False)
    img = col.first()
    assert img.bandNames().getInfo() == ["u", "v"]
    props = img.toDictionary(["wx_model", "windninja_resolution", "system:time_start"]).getInfo()
    assert props["wx_model"] == "hrrr+windninja" and props["windninja_resolution"] == 100
    speed = img.select("u").hypot(img.select("v"))
    stats = speed.reduceRegion(ee.Reducer.percentile([50, 99]), ee.Geometry.Rectangle(MARSHALL), 100,
                               maxPixels=1e8).getInfo()
    # HRRR's 3 km mean here is about 13 m/s from the west; WindNinja keeps
    # the mean and adds terrain peaks
    assert 10 < stats["u_p50"] < 18 and stats["u_p99"] > 22, stats
    u = img.select("u").reduceRegion(ee.Reducer.mean(), ee.Geometry.Rectangle(MARSHALL), 100,
                                     maxPixels=1e8).getInfo()["u"]
    assert u > 8  # a west wind blows toward the east
