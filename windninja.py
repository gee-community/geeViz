"""HRRR winds downscaled over terrain by WindNinja, in Earth Engine.

WindNinja (USDA Forest Service, Missoula Fire Sciences Laboratory) is a
diagnostic wind model: it takes a coarse wind and works out how terrain
bends it, speeding it over ridges and channeling it down canyons, at
around 100 m. HRRR's 3 km grid cannot resolve that. :func:`getWindNinja`
runs :func:`georest.weather.windninja.getWindNinja`, which

1. prepares each hour's HRRR wind (:func:`georest.weather.hrrr.getHRRR`, the files
   it caches in your bucket),
2. takes an elevation grid for the region from USGS 3DEP's public ArcGIS
   ImageServer (about 30 m), on a transverse Mercator grid centered on the
   region, so grid north is true north across it,
3. runs WindNinja once per hour on this computer, started from HRRR's wind
   field (``griddedInitialization``), several hours in parallel, and
4. writes each hour's ``u`` and ``v`` as a Cloud Optimized GeoTIFF to the
   bucket,

then returns an ``ee.ImageCollection`` reading them, with the same
properties as ``getHRRR``'s plus the WindNinja settings.

Files are cached by HRRR hour, region and settings, so asking again costs
nothing. georest's ``getWindNinja`` does all of this without Earth Engine,
to a local folder or a bucket.

**Where it runs.** WindNinja is a program, not a Python package: install
it from https://github.com/firelab/windninja/releases (Windows installer)
or build it, and point ``WINDNINJA_CLI`` at ``WindNinja_cli`` if it is
not on the PATH or in its default Windows folder. It runs on the CPU
only. See :mod:`georest.weather.windninja` for how big a domain can be and what
WindNinja does and does not model.
"""

import ee
from georest.weather import windninja as _georest_windninja

from geeViz import hrrr as _hrrr

# georest's names, so code that used them from here keeps working
from georest.weather.windninja import (  # noqa: F401
    CACHE_VERSION,
    DEM_RESOLUTION,
    DEM_URL,
    HRRR_MARGIN_DEG,
    MAX_CELLS,
    VEGETATION,
    check_size,
    command,
    domain_crs,
    file_name,
    find_windninja,
    speed_direction,
    uv,
)


def getWindNinja(region, startDate, endDate, resolution=100, vegetation="grass", height=10,
                 bucket=None, hourStep=1, max_hours=24, max_cells=MAX_CELLS, workers=None,
                 windninja=None, verbose=True):
    """HRRR's wind downscaled over the terrain by WindNinja, as an
    ``ee.ImageCollection`` of ``u`` and ``v`` (m/s, toward east and north).

    Args:
        region: ``[west, south, east, north]`` in degrees, or an
            ``ee.Geometry`` / ``Feature`` / ``FeatureCollection`` (its
            bounds are used). Lower 48 US states only (HRRR).
        startDate, endDate: the window, as for :func:`geeViz.hrrr.getHRRR`
            (``[startDate, endDate)``, UTC unless the value has an offset).
        resolution: WindNinja's mesh resolution in meters (default 100).
        vegetation: ``"grass"``, ``"brush"`` or ``"trees"``: the surface
            roughness WindNinja assumes everywhere.
        height: output wind height above the vegetation, meters (HRRR's is
            10; fire behavior models often use 6.1, which is 20 ft).
        bucket: as for ``getHRRR`` (``GEEVIZ_HRRR_BUCKET`` by default).
            HRRR files, the elevation grid and WindNinja's files all go
            there.
        hourStep: take every Nth hour.
        max_hours: refuse windows with more hours (each is a WindNinja run).
        max_cells: refuse domains with more mesh cells (see
            :data:`MAX_CELLS`).
        workers: WindNinja runs at once; default 4 (more rarely helps:
            the runs compete for memory bandwidth).
        windninja: path to ``WindNinja_cli``; see :func:`find_windninja`.
        verbose: print the plan and progress.

    Returns:
        ``ee.ImageCollection``, one image per hour, with ``getHRRR``'s
        properties plus ``wx_model`` ``"hrrr+windninja"``,
        ``windninja_resolution``, ``windninja_vegetation`` and
        ``windninja_height``. Map it with ``Map.addWindTimeLapse``.

    >>> from geeViz.windninja import getWindNinja
    >>> marshall = [-105.40, 39.88, -105.08, 40.06]
    >>> wind = getWindNinja(marshall, "2021-12-30T17:00", "2021-12-30T20:00")  # doctest: +SKIP
    """
    out = _hrrr._bucket_out(bucket)
    files = _georest_windninja.getWindNinja(
        _hrrr._bounds(region), startDate, endDate, resolution=resolution, vegetation=vegetation, height=height,
        out=out, hourStep=hourStep, max_hours=max_hours, max_cells=max_cells, workers=workers,
        windninja=windninja, verbose=verbose)
    images = []
    for _, row in files.table.iterrows():
        images.append(ee.Image.loadGeoTIFF(row["file"]).rename(["u", "v"]).set({
            "system:time_start": _hrrr._ms(row["valid_time"]),
            "valid_time": _hrrr._ms(row["valid_time"]),
            "run_time": _hrrr._ms(row["run_time"]),
            "lead_hours": int(row["lead_hours"]),
            "hrrr_source": row["source"],
            "hrrr_file": row["hrrr_file"],
            "wx_model": "hrrr+windninja",
            "wx_units": {"u": "m/s", "v": "m/s"},
            "windninja_resolution": resolution,
            "windninja_vegetation": vegetation,
            "windninja_height": height,
        }))
    return ee.ImageCollection(images)
