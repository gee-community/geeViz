"""geeViz.hrrr: the Earth Engine wrapper around georest.weather.hrrr.

Which files serve each hour, the wind rotation, the output grid and the
file names are georest's and tested there (georest/tests/test_hrrr.py).
Here: what geeViz adds (the bucket, Earth Engine regions, the image
properties), offline with a stand-in for ``ee``, and the live check that
Earth Engine reads the files where NOAA puts them.
"""
import datetime
import math

import numpy as np
import pytest

from geeViz import hrrr
from georest.weather import hrrr as georest_hrrr

D = datetime.datetime
MARSHALL = [-105.40, 39.88, -105.08, 40.06]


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

    class Geometry:
        pass

    class Feature:
        pass

    class FeatureCollection:
        pass

    @staticmethod
    def ImageCollection(images):
        return list(images)


def _files(out, bands=("u", "v")):
    import pandas as pd
    files = georest_hrrr.HRRRFiles()
    rows = []
    for t in (D(2021, 12, 30, 18), D(2021, 12, 30, 19)):
        label = f"{t:%Y-%m-%dT%H:%M}Z"
        name = f"v2/{t:%Y%m%d%H}_f00_x_y.tif"
        files[label] = f"{out}/{name}"
        rows.append({"label": label, "valid_time": t, "run_time": t, "lead_hours": 0, "source": "analysis",
                     "file": files[label], "name": name})
    files.table = pd.DataFrame(rows)
    files.units = {b: georest_hrrr.VARIABLES[b]["units"] for b in bands}
    files.bands = list(bands)
    return files


def test_the_logic_is_georests():
    for name in ("plan", "valid_hours", "rotate_to_earth", "to_output_grid", "parse_idx", "find_field",
                 "file_name", "OUTPUT_CRS", "VARIABLES", "CACHE_VERSION"):
        assert getattr(hrrr, name) is getattr(georest_hrrr, name), name


def test_a_bucket_is_required(monkeypatch):
    monkeypatch.delenv("GEEVIZ_HRRR_BUCKET", raising=False)
    with pytest.raises(ValueError, match="bucket"):
        hrrr.getHRRR(MARSHALL, "2026-08-07T18:00", "2026-08-07T19:00", verbose=False)


def test_too_many_hours_raises_before_any_network_call_and_points_to_rtma(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("contacted NOAA or Cloud Storage before checking the window")
    monkeypatch.setattr(georest_hrrr, "latest_run", boom)
    monkeypatch.setattr(georest_hrrr, "_get", boom)
    # georest 0.7 opens the bucket through georest.storage.Store
    monkeypatch.setattr(georest_hrrr, "Store", boom)
    with pytest.raises(ValueError, match="RTMA") as e:
        hrrr.getHRRR(MARSHALL, "2026-08-01", "2026-08-08", bucket="gs://b/p", verbose=False)
    assert "max_hours=168" in str(e.value)


def test_georest_writes_the_files_to_the_bucket_and_earth_engine_reads_them(monkeypatch):
    asked = {}

    def get_hrrr(region, start, end, variables=None, out=None, **k):
        asked.update(region=region, start=start, end=end, variables=variables, out=out, **k)
        return _files(out)

    monkeypatch.setattr(georest_hrrr, "getHRRR", get_hrrr)
    monkeypatch.setattr(hrrr, "ee", _FakeEE)
    images = hrrr.getHRRR(MARSHALL, "2021-12-30T18:00", "2021-12-30T20:00", "wind", bucket="my-bucket",
                          verbose=False)
    # a bare bucket name keeps the prefix geeViz always used, so its cached files are found
    assert asked["out"] == "gs://my-bucket/hrrr" and asked["region"] == tuple(MARSHALL)
    assert [i.uri for i in images] == [f"gs://my-bucket/hrrr/v2/{h}_f00_x_y.tif" for h in ("2021123018",
                                                                                          "2021123019")]
    first = images[0]
    assert first.bands == ["u", "v"]
    assert first.props["system:time_start"] == first.props["valid_time"] == 1640887200000
    assert first.props["run_time"] == 1640887200000 and first.props["lead_hours"] == 0
    assert first.props["hrrr_source"] == "analysis" and first.props["wx_model"] == "hrrr"
    assert first.props["wx_units"] == {"u": "m/s", "v": "m/s"} and first.props["hrrr_file"] == first.uri


def test_durations_read_naturally():
    assert hrrr._duration(63) == "63 seconds"
    assert hrrr._duration(600) == "10 minutes"


# ---------------------------------------------------------------- live: where Earth Engine puts the pixels

SPHERE_LCC = ("+proj=lcc +lat_1=38.5 +lat_2=38.5 +lat_0=38.5 +lon_0=-97.5 "
              "+x_0=0 +y_0=0 +R=6371229 +units=m +no_defs")


def _native_latitude_grid(bbox, pad=4):
    """A synthetic native HRRR window over ``bbox`` whose value is each
    cell's latitude as NOAA defines it, and its CRS and transform."""
    from rasterio.crs import CRS
    from rasterio.transform import from_origin
    from rasterio.warp import transform, transform_bounds
    crs = CRS.from_proj4(SPHERE_LCC)
    w, s, e, n = transform_bounds("EPSG:4326", crs, *bbox, densify_pts=21)
    x0 = math.floor(w / 3000) * 3000 - pad * 3000
    y0 = math.ceil(n / 3000) * 3000 + pad * 3000
    nx = int(math.ceil((e - x0) / 3000)) + pad
    ny = int(math.ceil((y0 - s) / 3000)) + pad
    tr = from_origin(x0, y0, 3000, 3000)
    cols, rows = np.meshgrid(np.arange(nx) + 0.5, np.arange(ny) + 0.5)
    xs, ys = tr * (cols.ravel(), rows.ravel())
    lat = np.array(transform(crs, "EPSG:4326", list(xs), list(ys))[1]).reshape(ny, nx)
    return lat[None].astype("float32"), crs, tr


@pytest.mark.live
def test_earth_engine_reads_noaas_latitudes():
    """Upload a resampled latitude grid and ask Earth Engine for it."""
    import os
    import tempfile

    import rasterio
    bucket = os.environ.get("GEEVIZ_HRRR_BUCKET")
    if not bucket:
        pytest.skip("set GEEVIZ_HRRR_BUCKET to run")
    import geeViz.geeView as gv
    ee = gv.ee
    stack, crs, tr = _native_latitude_grid(MARSHALL)
    out, out_tr = hrrr.to_output_grid(stack, crs, tr, MARSHALL)
    name, prefix = hrrr._split_bucket(bucket)
    blob = f"{prefix}/tests/latitude_grid_{hrrr.CACHE_VERSION}.tif"
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "lat.tif")
        with rasterio.open(path, "w", driver="COG", width=out.shape[2], height=out.shape[1], count=1,
                           dtype="float32", crs=hrrr.OUTPUT_CRS, transform=out_tr, compress="DEFLATE") as d:
            d.write(out)
        georest_hrrr._storage_bucket(name).blob(blob).upload_from_filename(path)
    img = ee.Image.loadGeoTIFF(f"gs://{name}/{blob}")
    for lon, lat in [(-105.30, 39.95), (-105.12, 40.03), (-105.38, 39.90)]:
        got = img.reduceRegion(ee.Reducer.first(), ee.Geometry.Point([lon, lat]), 100).getInfo()
        assert abs(list(got.values())[0] - lat) < 0.03, (lon, lat, got)


def test_the_palettes_are_georests():
    from geeViz import geePalettes, weather
    from georest import palettes
    for name in ("cmocean", "colorbrewer", "misc", "niccoli", "matplotlib", "kovesi", "crameri"):
        assert getattr(geePalettes, name) is getattr(palettes, name), name
    assert weather.PRECIP_PALETTE is palettes.PRECIP_PALETTE
    assert weather.TEMPERATURE_PALETTE is palettes.TEMPERATURE_PALETTE
