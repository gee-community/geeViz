"""HRRR (High-Resolution Rapid Refresh) weather in Earth Engine, on demand.

HRRR is NOAA's 3 km, hourly-updating model for the lower 48 states. It
is not in the Earth Engine catalog. NOAA publishes it as GRIB2 in the
public bucket ``gs://high-resolution-rapid-refresh`` (2014-07-30 to now),
which Earth Engine cannot read. :func:`getHRRR` bridges the two: for a
region and a time window it

1. has :func:`georest.weather.hrrr.getHRRR` work out which HRRR runs and forecast
   hours cover the window, download only the fields asked for (by each
   file's ``.idx`` byte index), crop, convert units, rotate the wind,
   resample onto a WGS84 grid and write one small Cloud Optimized GeoTIFF
   per hour to a bucket you own, and
2. returns an ``ee.ImageCollection`` that reads those files in place with
   ``ee.Image.loadGeoTIFF``. Nothing is ingested, so there is no wait.

Everything up to the files is georest's (``georest.weather.hrrr``), which works
without Earth Engine: the same files, with the same names, on your disk or
in a bucket. Files are cached by run, forecast hour, variables and region,
so asking again costs nothing.

It follows :mod:`geeViz.weather`'s conventions, so an HRRR image can be
compared with a GFS or ECMWF one from :func:`geeViz.weather.getForecastData`:

* ``system:time_start`` is the **valid** time, not the run time,
* bands are named for the variable (:data:`VARIABLES` keys; ``"wind"``
  gives ``u`` and ``v``),
* values are in canonical units, and ``wx_units`` says which.

See :mod:`georest.weather.hrrr` for which data each hour comes from and for HRRR's
own pitfalls (grid-relative winds, the sphere grid, GRIB units).

Earth Engine pitfalls
=====================

**Earth Engine misplaces HRRR's own grid.** HRRR is a Lambert conformal grid
on a sphere; Earth Engine converts its latitudes through the Earth's center,
which put a native file about 0.19 degrees (21 km) too far north at 40 N.
The files are written on :data:`OUTPUT_CRS` (WGS84) for that reason.

**Earth Engine caches a file by its path.** A file overwritten with
different content can keep returning the old values. File names are fully
determined by their content (run, hour, variables, region,
:data:`CACHE_VERSION`), so a name never changes meaning.

**loadGeoTIFF reads LZW, JPEG, ZLIB, PACKBITS and DEFLATE only.** Files are
written with DEFLATE.

**Earth Engine must be able to read your bucket.** Files are written with
your Google Cloud credentials and read by Earth Engine with the credentials
it runs under. If those differ, grant the Earth Engine account read access
to the bucket.

Requires georest's ``hrrr`` extra (``pip install "georest[hrrr]"``).
"""

import datetime
import os

import ee
from georest.weather import hrrr as _georest_hrrr

# georest's names, so code that used them from here keeps working
from georest.weather.hrrr import (  # noqa: F401
    ARCHIVE_START,
    CACHE_VERSION,
    CENTRAL_MERIDIAN,
    DEFAULT_VARIABLES,
    LONG_HORIZON,
    LONG_RUN_HOURS,
    OUTPUT_CRS,
    OUTPUT_RES,
    SHORT_HORIZON,
    SOURCE_URL,
    STANDARD_PARALLEL,
    VARIABLES,
    file_name,
    find_field,
    grib_url,
    grid_window,
    horizon,
    latest_run,
    parse_idx,
    plan,
    published,
    rotate_to_earth,
    to_output_grid,
    valid_hours,
)

#: One worker's time per hour with the upload, measured: fetch ~3 s, decode
#: and write ~3 s, upload ~4 s, whatever the area.
SECONDS_PER_HOUR_ESTIMATE = 12


def _ms(t):
    return int((t - datetime.datetime(1970, 1, 1)).total_seconds() * 1000)


def _duration(seconds):
    return f"{seconds:.0f} seconds" if seconds < 90 else f"{seconds / 60:.0f} minutes"


def _bounds(region):
    """``(west, south, east, north)`` from a geometry, feature, collection or list."""
    if isinstance(region, (list, tuple)) and len(region) == 4:
        return tuple(float(x) for x in region)
    if isinstance(region, (ee.Feature, ee.FeatureCollection)):
        region = region.geometry()
    if isinstance(region, ee.Geometry):
        ring = region.bounds(1, "EPSG:4326").coordinates().get(0).getInfo()
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        return min(xs), min(ys), max(xs), max(ys)
    raise TypeError("region must be an ee.Geometry, ee.Feature, ee.FeatureCollection "
                    "or [west, south, east, north].")


def _split_bucket(bucket):
    path = bucket[len("gs://"):] if bucket.startswith("gs://") else bucket
    name, _, prefix = path.partition("/")
    return name, prefix.strip("/") or "hrrr"


def _bucket_out(bucket):
    """``gs://name/prefix`` for georest from a ``bucket`` argument (or
    ``GEEVIZ_HRRR_BUCKET``); raises when there is none."""
    bucket = bucket or os.environ.get("GEEVIZ_HRRR_BUCKET")
    if not bucket:
        raise ValueError("Pass bucket='gs://your-bucket/prefix' (or set GEEVIZ_HRRR_BUCKET): "
                         "a bucket you can write to and Earth Engine can read.")
    name, prefix = _split_bucket(bucket)
    return f"gs://{name}/{prefix}"


def getHRRR(region, startDate, endDate, variables=None, bucket=None, hourStep=1,
            now=None, max_hours=72, workers=8, verbose=True):
    """HRRR weather for a region and time window, as an ``ee.ImageCollection``.

    Downloads only the fields and area asked for from NOAA's public HRRR
    bucket, writes one Cloud Optimized GeoTIFF per hour to ``bucket``
    (with :func:`georest.weather.hrrr.getHRRR`), and returns images that Earth
    Engine reads from there directly.

    Args:
        region: Where. An ``ee.Geometry``, ``ee.Feature``,
            ``ee.FeatureCollection`` or ``[west, south, east, north]``
            in degrees. Required: only this area (plus a few cells) is
            written, which is what keeps a request to seconds.
        startDate, endDate: The window, ``[startDate, endDate)`` like
            ``filterDate``. A date string, ``datetime`` or epoch ms;
            UTC unless the value carries an offset
            (``"2026-08-07T12:00-06:00"``).
        variables: :data:`VARIABLES` keys, ``"wind"`` (``u`` and ``v``),
            or a list. Defaults to temperature, relative humidity, wind
            and gusts.
        bucket: ``"gs://bucket/prefix"`` (or a bucket name) you can
            write to and Earth Engine can read. Defaults to the
            ``GEEVIZ_HRRR_BUCKET`` environment variable.
        hourStep: Take every Nth hour of the window.
        now: Override the clock (UTC), for replaying a past forecast.
        max_hours: Refuse windows with more hours than this. Each hour
            takes about 12 s of one worker's time whatever the area
            (8 run at once by default). For long look-backs,
            ``NOAA/NWS/RTMA`` (2.5 km hourly analysis, already in Earth
            Engine) is the better source.
        workers: Hours prepared in parallel.
        verbose: Print the plan and show a status bar.

    Returns:
        ``ee.ImageCollection``. Each image carries ``system:time_start``
        (the valid time), ``valid_time``, ``run_time`` (ms),
        ``lead_hours``, ``hrrr_source`` (``"analysis"`` or
        ``"forecast"``), ``wx_model`` (``"hrrr"``), ``wx_units`` and
        ``hrrr_file`` (the ``gs://`` file the image reads).

    >>> import geeViz.geeView as gv
    >>> from geeViz.hrrr import getHRRR
    >>> boulder = [-105.70, 39.91, -105.05, 40.27]
    >>> hrrr = getHRRR(boulder, "2026-08-07T18:00", "2026-08-07T22:00",
    ...                bucket="gs://my-bucket/hrrr")  # doctest: +SKIP
    >>> hrrr.size().getInfo()  # doctest: +SKIP
    4
    """
    out = _bucket_out(bucket)
    hours = valid_hours(startDate, endDate, hourStep)
    if len(hours) > max_hours:
        raise ValueError(
            f"{len(hours)} hours requested; max_hours is {max_hours}. That would take about "
            f"{_duration(len(hours) * SECONDS_PER_HOUR_ESTIMATE / max(workers, 1))}. To fetch them all, pass "
            f"max_hours={len(hours)}; or take every few hours with hourStep (hourStep=3 fetches "
            f"{len(hours[::3])}); or, for a long look-back, use NOAA/NWS/RTMA, which is already in Earth Engine.")
    files = _georest_hrrr.getHRRR(_bounds(region), startDate, endDate, variables=variables, out=out,
                                  hourStep=hourStep, now=now, max_hours=max_hours, workers=workers,
                                  verbose=verbose)
    images = []
    for _, row in files.table.iterrows():
        images.append(ee.Image.loadGeoTIFF(row["file"]).rename(files.bands).set({
            "system:time_start": _ms(row["valid_time"]),
            "valid_time": _ms(row["valid_time"]),
            "run_time": _ms(row["run_time"]),
            "lead_hours": int(row["lead_hours"]),
            "hrrr_source": row["source"],
            "wx_model": "hrrr",
            "wx_units": files.units,
            "hrrr_file": row["file"],
        }))
    return ee.ImageCollection(images)
