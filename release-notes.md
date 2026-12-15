# geeViz Release Notes

## Unreleased

### Added

- `Map.addLayer` colors a vector by one of its properties, with a class
  legend: `classProperty` plus `class_values`, `class_names` and
  `class_palette` lists (for example sample points by stratum). The legend
  comes from the lists, with no extra Earth Engine request, and clicking a
  feature still shows its properties. Lists that do not line up raise
  `ValueError` in `addLayer`. Needs the matching georest viewer.
- `geeViz.windninja.getWindNinja(region, start, end)`: HRRR's wind
  downscaled over the terrain by the Forest Service's WindNinja, at 100 m
  by default, as an `ee.ImageCollection` of `u` and `v` that maps with
  `Map.addWindTimeLapse`. Elevation comes from Earth Engine
  (`USGS/3DEP/10m_collection`); WindNinja runs on your computer (install it
  separately; `WINDNINJA_CLI` names it), started from HRRR's wind field, one
  process per hour; results are cached in the HRRR bucket. Limited to areas
  it can run in reasonable time (`max_cells`). `getHRRR` images now carry
  `hrrr_file`, the file each reads.
- COG layers: `Map.addLayer`, `addTimeLapse`, `addWindLayer` and
  `addWindTimeLapse` take Cloud Optimized GeoTIFFs (a local `.tif`, a `.tif`
  URL, `s3://`, `gs://` or `/vsi`) in the geoView skin, beside Earth Engine
  layers. georest's view server draws them, and Query and Chart area read the
  files' values (needs `georest[cog]` 0.7). A local `.tif` is recognized before
  the Earth Engine asset id pattern; a string that is not a file and looks like
  an asset id is still an asset.
- `styleParams` and `classProperty` layers draw the same in `previewMap`,
  `testLayers` and `exportLayerJson` as on the map; these used to ignore
  `styleParams` and draw a black outline.

### Fixed

- `addWindLayer` and `addWindTimeLapse` with a unit alias (`units="mph"`,
  `"knots"`, `"kph"`) raised `KeyError` building the legend label.
- `geeViz.hrrr.getHRRR` placed every hour about 0.19 degrees (21 km at
  40 N) too far north in Earth Engine. HRRR's grid is defined on a sphere;
  NOAA treats its latitudes as WGS84 latitudes, Earth Engine converted them
  through the Earth's center. Each hour is now resampled (bilinear) onto the
  same 3 km Lambert grid defined on WGS84 before it is written, and the cache
  moved to `v2`, so the shifted files are never reused. Values read at a
  place change accordingly: rerun anything computed from earlier HRRR hours.

### Changed

- The HRRR example notebook explains where each step runs and what is kept,
  defaults to a private example bucket (change it to your own), installs
  `geeViz[hrrr]` when `rasterio` is missing, and adds a Hurricane Helene
  example over the Southeast with storm totals and rain and wind time lapses.
- The agent knows to use HRRR for hour-by-hour weather in the lower 48 states.
- The wind layers' viz builders (units, palette, tile encoding, particle
  legend) now live in georest (`georest.view._wind`), shared with georest's
  COG wind layers; `geeViz.weather` keeps the same names.

## 2026.11.4 (November 28, 2026)

### Changed

- `areaChartParams["sankeyTransitionPeriods"]` takes years (the simple way:
  `[1985, 2000, 2023]`), `[start, end]` ranges, or both mixed:
  `[[1985, 1988], 1990, 2000, [2021, 2023]]`. A range charts its years' most
  common class. Only the first entry used to be checked, so a mixed list
  kept its bare years, or had its ranges duplicated.
- Every example notebook has Colab and GitHub links, and installs geeViz
  when it is missing, so the Colab link runs.
- Requires georest 0.6.3, whose geoView loading bar shows a sliver from the
  start, pulses while tiles come in and holds still once they are all in.
- `python -m geeViz.refresh_weather_table --write` re-measures each weather
  model's archive start and missing months against the live collections and
  rewrites them in `weather.py`'s model table and `MODELS`.

### Fixed

- The original skin's scripts and styles are stamped with the package
  version again (`?v=2026.11.4`): 2026.11.2 and 2026.11.3 shipped them still
  stamped 2026.11.1, so a browser could keep using cached older copies.
- Several Sankey charts in one notebook all draw, with each flow fading from
  its source class color to its target class color. Each chart's elements
  now have ids of their own: before, every chart after the first drew into
  the first one (VS Code shows a notebook's HTML outputs in one page),
  leaving only its title, and the first chart's flows were drawn over.
- A Sankey chart from `summarize_and_chart(chart_type="sankey")` or
  `chart_sankey_d3` draws in a notebook with `display(chart)`, instead of
  printing its HTML source. It is still the chart's HTML as a `str` (now a
  `SankeyHTML`), so saving and editing it work as before.
- The weather model table is current: WeatherNext 3 has 2025 now (the table
  said it was missing), and its 0.05 degree station product reaches back to
  2024-01, not 2026-01.

## 2026.11.3 (November 26, 2026)

- The release notes in the package are the published ones: 2026.11.2 shipped
  them under "Unreleased" and split across two 2026.11.2 headings. No code
  changes; everything else is as in 2026.11.2 below.

## 2026.11.2 (November 26, 2026)

### Fixed

- The original skin's map failed to load hammer.js: the copy on
  hammerjs.github.io changed, its integrity hash no longer matched, and the
  browser blocked it ("Hammer is not defined"). It now loads hammer.js 2.0.8
  from cdnjs with that file's hash.

### Examples

- `fsInsights_examples.ipynb` is gone: FIA and LCMS live in georest, and its
  examples are on georest.io (`usfs_examples`, `guide_forest_inventory`).
  `geeViz.fsInsights` itself still works.
- `esri_integration.ipynb` is shorter. It finds its services with georest's
  portal and EDW search and draws them with `Map.addLayer` and
  `Map.addTimeLapse` beside an Earth Engine layer, instead of teaching
  `geeViz.esriLib`. Searching and service metadata are georest's examples now.
- The example notebooks have short titles, and their section headings are
  no longer numbered.

### The Delta skin is now called geoView

- The default map viewer is `"geoview"`: `Map.setSkin("geoview")`,
  `GEEVIZ_SKIN=geoview`. It is the same viewer georest ships as
  `georest.view`. `"delta"`, its name while it was built, still works
  everywhere a skin is named (`setSkin`, `GEEVIZ_SKIN`,
  `refresh_exported_html`) and means `"geoview"`.
- The viewer's title reads "geeViz geoView", with the geeViz logo.
  georest's own maps show the georest logo.
- **Each `Map.view()` keeps its own map.** A notebook that views a Map,
  changes it and views it again no longer finds its earlier outputs showing
  the latest map: each view writes `map-<token>-<hash>.json`, and viewing
  an unchanged map reuses the file.
- `Map.addEsriFeatureService` (and `addLayer` on the original skin) failed
  with "unexpected keyword argument 'geometry_precision'" on georest 0.6;
  geeViz now sends that only to a georest that takes it.

### geoView comes from georest

- **Delta now comes from georest.** The viewer moved into georest as
  `georest.view` (geoView), so ArcGIS and GeoJSON maps can be drawn without
  Earth Engine. geeViz needs georest 0.6.2 (`georest>=0.6.2,<0.7`): 0.6.1 shows
  the geeViz logo, and 0.6.2 queries on a single click with hover names for
  vector features, and charts tile layers.
- `Map.view()` with the Delta skin opens `/geoview/geoview.html` and writes
  the map as a document (`map-<token>.json` beside the run scripts) instead of
  a run script. The original skin is unchanged.
- **Hosting exported maps:** an exported Delta page loads its files from
  `asset_base + "/geoview"`, so a server that serves `asset_base` from
  geeViz's `geeView` folder must also serve georest's viewer
  (`georest.view.STATIC_DIR`) there. The eeAuth proxy and the askterra agent
  do. Saved maps with a run script still refresh onto the new page.
- **`Map.addLayer` takes anything.** Besides Earth Engine objects: an Earth
  Engine asset id as a plain string (added as the image, image collection or
  table it is), an ArcGIS service URL (feature layer, map service or image
  service; options such as `where`, `layers` and `time` go in the viz), a
  tile URL with `{z}`, `{x}` and `{y}`, a GeoJSON URL (Delta skin), or
  GeoJSON text. `Map.addTimeLapse` takes an image collection asset id or a
  time-enabled ArcGIS service. `examples/addLayerInputsExample.py` shows
  each. `addEsriFeatureService`, `addTileLayer` and the rest still work.
- **A reducer for ArcGIS image services.** `viz["reducer"]` (`"min"`,
  `"max"`, `"mean"`, `"first"`, `"last"`, `"sum"`, `"blend"`, or the matching
  `ee.Reducer`) combines every raster in the time window per pixel.
- **Query on tile layers.** The Query tool shows the color under the click
  with a swatch, and the `classLegendDict` class it matches.
- `Map.addDynamicMapService(token=...)` is refused on the Delta skin, so a
  token never lands in a map document; use `Map.addEsriMapService(url,
  token=...)`.

2026.11.1 was not uploaded to PyPI, so this release also carries everything
in the 2026.11.1 notes below.

### geoView tools

- **One Measure tool.** Distance and Area are one tool button, with a
  Distance | Area switch in its options. The button reopens whichever you
  used last.
- **Points show while you draw.** Each point placed for Distance, Area or
  Chart area's Draw shows a dot until the shape is finished (Google shows
  no vertices on a shape still being drawn), and the readout starts from the
  first click.
- **Chart area shows % of area by default.** Switch to hectares or acres with
  Show as; the choice is kept in that map's URL (``areaChartFormat``, as the
  original viewer named it), so reloading the map keeps it.
- **Saved chart images are titled.** A line chart's PNG has the chart title,
  a line with the area, years, unit and grid, and the legend, at twice the
  pixels. A Sankey chart's PNG has the same title above it, wrapped to fit.
- **Opacity sliders** are thinner and stay full width until they nearly meet
  the layer name, then narrow, and drop under the name only when there is no
  room.
- The plain Dark basemap is gone; Dark terrain stays. The Labels button lines
  up with the basemap tiles.
- On phones, the Units switch has the same small gap below the tool tabs as
  on desktop, and layer rows have room on both sides of the loading bar.
- **Vector layers show their symbol.** A vector row has no legend to open;
  its swatch is the layer as drawn: a dot, a line or a square for each
  geometry type it holds, filled only when the layer is filled, in its stroke
  color, width and dash. Earth Engine vectors, painted on the server, are
  asked once for their geometry types.
- **Points and lines are easy to query.** The Query tool finds a point within
  8 pixels of the click and a line within 5, at any zoom; polygons are still
  found from inside them.
- **Maps without Earth Engine layers start without Earth Engine.** The
  viewer loads Earth Engine when the first Earth Engine layer is added, and a
  sign-in failure leaves the other layers drawn, with one notice. An Earth
  Engine tile layer's map request carries that layer's own workload tag; Chart
  area waits for Earth Engine instead of failing while it loads.
- **Chart area uploads take a shapefile's parts.** Choose the .shp, .shx,
  .dbf and .prj together, no .zip needed; they are zipped in the browser and
  converted like a .zip. A missing .shx or .dbf is named before anything is
  sent.
- **Tips can be turned off** with the lightbulb at the end of the tool tabs;
  the choice is remembered in that browser.
- Query hides the Units switch (it has nothing to measure), the Measure
  options sit closer under Units with a gap above the hint, and the opacity
  slider track is thinner.

### ArcGIS services in geoView

``Map.addEsriMapService``, ``addEsriImageService``, ``addEsriFeatureService``
and ``addEsriService`` now add the service to a Delta map and fetch nothing
in Python: the browser draws, queries, legends and charts it, the way the
ArcGIS JS API does (without it). The original skin, and any layer added with
``token=``, still fetch in Python as before, so a token never reaches the
page.

- **Drawn from the service.** Map services are exported tile by tile (cached
  ones use their own tiles); image services are exported with their
  rendering rule. Feature layers are fetched for the view as it moves,
  generalized for the zoom and paged. A layer row says when a view holds more
  features than the layer draws ("zoom in for the rest") or when the layer is
  out of its scale range.
- **The service's own symbology.** Feature layers draw with their renderer:
  simple, unique value, class breaks, visual variables (color, size,
  transparency, rotation), heatmap, dot density and pie chart, with marker
  shapes, dashes, hatches and picture symbols. ``viz_params`` style keys
  (``strokeColor``, ``fillColor``...) still replace it. A renderer built on
  an Arcade expression draws with one symbol, and its legend says so.
- **Legends** come from the service: ``/legend`` swatches for map and image
  services (one section per sublayer shown), the renderer's classes and
  ramps for feature layers, "1 dot = N" for dot density.
- **Query.** Map, tile and image services answer with ``identify``; a
  time-enabled image service gives its values over time. Feature layers and
  GeoJSON layers answer by what was clicked (8 pixels for points, 5 for
  lines, inside for polygons), with every field of the features hit.
- **Timelapses of time-enabled services.** ``Map.addTimeLapse(url)``, or
  ``time="all"`` on any ``addEsri*`` method, plays one frame per time step
  with the same controls as an Earth Engine timelapse. ``time=`` also takes
  a year, an ISO date or a ``(start, end)`` pair.
- **Chart area** charts image services with ``computeHistograms`` (class
  areas, over time for a timelapse, and a Sankey between periods with
  ``areaChartParams={"sankey": True}``) and feature layers with
  ``outStatistics`` (features by class, or by ``chartField``). A map with no
  Earth Engine layers charts without loading Earth Engine.
- **Elevation follows the mouse,** read from the AWS open terrain tiles
  (Terrarium: global, one tile answers every point in it), with Earth
  Engine's GLO-30 as the fallback. It no longer needs Earth Engine.
- **Slow services draw sooner.** ArcGIS exports go as one 1024 px image per
  4 by 4 block of map tiles (a service takes as long for 1024 px as for
  256), and a service timelapse asks only for the frame shown and the next
  two.
- New example: ``examples/geoViewEsriExample.py``.

### georest 0.5.2

geeViz now requires ``georest>=0.5.2,<0.6``. georest 0.5.2 files EDW under
the Forest Service, as ``georest.usfs.edw``, and builds its queries on
``georest.esri.services``; ``geeViz.edwLib`` uses the new name and works as
before. ``georest.esri.edw`` still imports the same module, with a
deprecation warning.

## 2026.11.1 (November 20, 2026)

The first release on PyPI since 2026.8.1. 2026.9.4 was built but never
uploaded, so this release carries everything since August,
including the 2026.9.4 notes below.

### georest is the foundation for Esri, EDW and the Forest Service data

geeViz now requires ``georest>=0.5,<0.6``. georest 0.5.0 is the first
release with the Forest Service clients, so geeViz keeps only what is
specific to Earth Engine:

- **``geeViz.fsInsights`` is a front door onto ``georest.usfs``.** Every
  name still works (``fs.estimate``, ``fs.lcms_summary``,
  ``fs.compare_area``, ...), and ``geeViz.fsInsights.fia`` *is*
  ``georest.usfs.fia``, the same module object. The copied FIA and LCMS
  code, its bundled catalogs and its tests moved to georest; geeViz's own
  FIA tests pass against georest's code. ``FSInsightsError`` is
  ``georest.usfs.USFSError``.
- **``geeViz.edwLib`` is a thin layer over ``georest.esri.edw``** that
  still accepts ``ee.Geometry``, ``ee.Feature`` and
  ``ee.FeatureCollection`` as a spatial filter. EDW searches find a few more
  services (georest's catalog is newer), and features keep the service's
  object id as their ``id`` when it sends one.
- **``esriLib`` uses ``georest.esri``**, the 0.5 name for ``restesri``.
- The MCP server's ``search_codebase`` indexes ``georest.usfs`` under its
  own names, the old ``geeViz.fsInsights.*`` names and short names, so
  ``search_codebase(name="geeViz.fsInsights.fia.estimate")`` still works.

### New: HRRR weather on demand (``geeViz.hrrr``)

``getHRRR(region, startDate, endDate, variables, bucket)`` brings NOAA's
3 km HRRR model into Earth Engine for a region and time window: temperature,
humidity, dewpoint, wind, gusts, precipitation, cloud cover and near-surface
smoke. It downloads only the fields and area asked for from NOAA's public
bucket, writes Cloud Optimized GeoTIFFs to your bucket and returns an
``ee.ImageCollection`` that reads them in place, with a status bar while it
works. Past hours come from each hour's analysis, hours ahead from the
newest run that reaches them. HRRR's grid-relative winds are rotated to true
north (unrotated they were off by up to 25 degrees against ERA5).
``pip install "geeViz[hrrr]"`` adds rasterio and tqdm. See
``examples/hrrr_examples.ipynb``.

### Maps: Delta, a new viewer skin, is the default

- **Delta** is a redesigned map viewer: one left pane for layers and
  legends, a right pane for tools and results, a top bar with search and
  the basemap, and light and dark themes that follow the device. Phones
  get their own layout. The original skin is still available.
- ``Map.setSkin("delta")`` or ``Map.setSkin("original")`` picks the skin for
  ``Map.view()`` and exported maps; the ``GEEVIZ_SKIN`` environment
  variable sets the default. A new ``Map`` uses Delta.
- Wind layers in Delta keep the original's color ramp legend with a moving
  particle, and two opacity sliders (particles above the speed field).
- With Query on, the cursor shows a question mark.
- ``geeViz.viewerPages.refresh_exported_html`` rebuilds a saved map page on
  today's viewer, in either skin, from the layers the page carries. It needs
  no Earth Engine call.

### Maps

- The map check points a hand-styled single-class layer to ``autoViz``, a
  set of year-by-year layers to a time lapse, warns when a layer draws as
  one flat color, and no longer calls a point-centered map blank. A layer
  that passed with warnings is reported as such, not as a clean pass.
- ``Map.addLayer`` takes Earth Engine's ``opacity`` argument.
- A quote in a layer name no longer blanks the whole map.
- Exported maps carry a browser Maps key, never the server key.

### Reports print to PDF from their HTML

- ``Report.generate(format="html", output_path=...)`` also writes a PDF
  beside the HTML (``report.html`` gives ``report.pdf``, at
  ``report.pdf_path``); ``pdf=False`` skips it. ``Report.to_pdf()`` prints
  on demand, and ``rl.html_to_pdf(html)`` prints any other geeViz page.
- The PDF is the HTML, printed by Chrome, Edge or Chromium through
  Playwright: charts stay vector, tables break between rows and repeat
  their header, each GIF becomes a grid of its frames, and every page gets
  a page number. Without Playwright the browser's own print is used, with
  no page numbers. Playwright is part of ``geeViz[mcp]``.
- ``generate(format="pdf")`` is deprecated, along with its separate static
  layout (kaleido images, pdfkit and wkhtmltopdf).

### Sentinel-3 OLCI

- ``gil.getS3(area, startDate, endDate)`` returns Sentinel-3 OLCI as
  top-of-atmosphere reflectance (0-1), cloud masked, with the bands other
  geeViz functions look for (``blue``, ``green``, ``red``, ``re1``-``re3``,
  ``nir``). ``COPERNICUS/S3/OLCI`` is radiance with no sun angles, and in
  many images Earth Engine stores its bands one too high (the band named
  Oa17 holds Oa16); ``s3OLCIFixBandShift`` detects that pixel by pixel and
  relabels, so red, NIR and NDVI come out right.

### Esri services

- Uncached Image Services and Dynamic Map Services draw, and feature
  layers fetch display geometry; see the esriLib section below.
- Feature Service fields with a period in their name load into Earth
  Engine, GeoJSON reaches ``run_code`` with string feature ids, and
  ``addEsriFeatureService`` says when the service truncated a layer.

### Data and analysis

- ``getAdminBoundaries`` reaches districts below a city level.
- ``getBuildings`` drops footprints drawn inside out.
- ``search_datasets`` marks insiders-only community datasets as unreadable.
- ``fia_estimate`` can ask FIA for one total over several rows, and lists
  each row once in one-way tables.
- ``getFoliageChange`` (post minus leaf-on), with Sentinel-2 via
  ``superSimpleGetS2``.
- fireLib: crown fire initiation needs a canopy to initiate into.
- Forecasts come from the newest complete run; WeatherNext 3 reaches back
  to 2024.

### Agent and MCP server

- ``run_code``: a refusal says nothing ran and names what is not defined;
  output reaches the model whole; typed-in data is questioned; a tool that
  captures its own prints no longer takes other sessions' output; saved
  scripts count the ``getInfo`` limit per block.
- Reports, chart labels and test logs keep their output whole instead of
  truncating it.
- Instructions: find the data, use it, and compute statistics only when they
  change the next step or were asked for (a land cover classification went
  from 28 run_code calls to 8); a recipe for land cover over several years
  (one model per sensor, every year, agreement with a reference map called
  agreement); and a memory-limit error points to sampling the labels first
  instead of swapping in a raw collection with a hand-written cloud mask.
- Instructions: CARTO raster basemaps need an API key now (use Esri tiles
  or CARTO's vector styles), pixel-unit operations change with zoom, and
  sketches are not data.

- Tools from different sessions run at the same time instead of queueing
  behind one another; within one session, the tools that read or change the
  map, namespace or outputs still run one at a time, in order.
- ``inspect_asset`` keeps results for 24 hours (``GEEVIZ_INSPECT_CACHE_TTL``
  seconds), so a repeat Sentinel-2 lookup no longer takes 10 s. Private
  assets are cached per user.
- Vector results are saved as GeoJSON, and the chat's download button
  offers KML, GeoPackage and a zipped Shapefile from it.
- Instructions: a quantity with a known range (slope, an index, a
  percentage) gets a fixed stretch; ``auto_viz`` is for ranges that depend
  on the place.

### Wind

- The speed raster stays where it was painted while the map pans, and
  moves with the map until the next paint lands, instead of showing old
  pixels in a new place.

### eeAuth

- An impersonation config that carries its own source credentials is used
  as written (it used to impersonate itself, which IAM refuses).
- Export cancels go through the proxy without a workload tag, which Earth
  Engine refuses on operation calls; every cancel through the proxy used
  to fail and the export kept running.

### geeViz.eeCatalogHelpers: publishing data to the Earth Engine catalog

- **New `geeViz.eeCatalogHelpers` package.** Offline-safe (standard library
  only at import) helpers for text/parsing, Jsonnet rendering, image
  properties, ingest planning (`BandProfile`, `PlannedBand`, `PlannedImage`,
  `build_planned_bands`, `write_manifest_preview`), discovery, catalog
  artifacts and table schemas. Optional GDAL raster helpers
  (`convert_tif_to_cog`, `confirm_cog`, `validate_tif_for_ingest`) load GDAL
  only when called. `ingest_planned_image` lazily submits a planned image
  through `assetManagerLib`. See `docs/eecataloghelpers.md`.
- **`ingestFromGCSImagesAsBands` no longer mutates its inputs.** The caller's
  list and `properties` are copied; entries are validated (`gs://` URI,
  band name, pyramiding policy, numeric nodata) before anything is submitted.
  The manifest uses `tileset_id`, `pyramiding_policy` and `missing_data`
  (camel-case input keys are unchanged), and the `startIngestion` result is
  returned.
- **New `assetManagerLib.upload_tif`**: strict, shell-free `gcloud` upload to
  an explicit object URI that raises with diagnostics on failure (and
  `FileExistsError` rather than a silent skip when the object exists and
  `overwrite=False`).
- **New exception-raising asset operations** in `assetManagerLib`:
  `ensure_asset_folder/path/parent_asset_path`, `get_asset`,
  `get_asset_if_exists`, `list_child_asset_basenames`,
  `find_missing_collection_children`, `copy_asset`, `copy_collection`,
  `promote_assets_to_catalog`, `normalize_asset_type`, `asset_basename`.
- Legacy camel-case functions (`uploadTifToGCS`, `batchCopy`,
  `ee_asset_exists`, `create_asset` and the rest) are unchanged.

### geeViz.esriLib: uncached services draw, feature layers load faster

- **Uncached Image Services draw.** ``addEsriImageService`` used
  ``<url>/tile/{z}/{y}/{x}`` for every service, and an uncached one
  (every NAIP service on IIPP) answers 404 for every tile, so the layer
  was blank. It now reads the service metadata and draws services with no
  tile cache through ``exportImage``, re-rendered for the viewport.
- **Dynamic Map Services draw.** ``Map.addDynamicMapService`` (and so
  ``addEsriMapService`` on FEMA NFHL and other uncached MapServers) emitted
  a viewer call that fails with ``layer.startUp is not a function`` and
  never requested an image. It now goes through the viewer's working
  ``dynamicMapService`` layer path. Accepts ImageServer URLs too.
- **Feature layers ask the server for display geometry.** Under
  ``simplify="auto"`` (the default) ``addEsriFeatureService`` requests
  geometry generalized to ~5 m; a number is the tolerance in meters, and
  ``False`` still fetches exact geometry. 37 NIFC fire perimeters: 34 MB in
  ~30 s before, 6 MB in ~6 s after. Needs a georest with
  ``queryFeatureService(max_allowable_offset=...)``; with an older georest
  the fetch is exact, as before.
- The ``esri_integration`` example uses georest for search and metadata
  (the ``esriLib`` wrappers are deprecated) and NAIP_plus, because NAIP2023_CONUS
  has no Utah, so it drew nothing over Salt Lake City.

## 2026.9.4 — September 24, 2026

First PyPI release since 2026.8.1, so it carries everything stamped as
2026.8.2, 2026.9.1, 2026.9.2 and 2026.9.3 as well — including the
``fireLib`` and ``fsInsights`` subpackages and their bundled catalogs,
which had never actually shipped.

### Packaging — two dependencies that needed bounds

- **``mcp`` is bounded ``>=1.26,<2.0``.** It was declared unbounded, and a
  clean resolve now picks up 2.2.0. ``geeViz.mcp.server`` is built on
  ``mcp.server.fastmcp``, which mcp 2.0 renamed to ``MCPServer`` and moved,
  so ``import geeViz.mcp.server`` failed with ``ModuleNotFoundError`` on a
  fresh ``pip install geeviz``. Every other geeViz module imported fine,
  which is why nothing hinted at it — found by installing the built wheel
  into an empty venv and importing all 37 modules.
- **``georest`` is bounded ``>=0.2,<0.4``.** ``esriLib`` delegates through
  some of georest's private names, those can move in any release, and on a
  0.x project the minor version is the breaking boundary. 0.2.0 and 0.3.0
  are both verified.

If you installed 2026.9.3 or earlier from source and the MCP server would
not import, this is why.

### geeViz.weather — wind as one layer

- **A wind field is ONE layer that draws two things**, a speed raster and
  an animated particle flow, added by :func:`addWindLayer`. Previously
  they were two entries in the layer list that had to be toggled,
  reordered and dimmed in step by hand, and any drift between them looked
  like a rendering bug.
- **``addWindTimeLapse`` animates that pair across a collection**, with
  the colour-bar legend the time-lapse path never used to get.
- **Opacity on a two-part layer has a defined meaning now.** ``opacity``
  is the master and sets where BOTH dimmers start, so ``{"opacity": 0.8}``
  gives a speed field and a flow each at 0.8 — what setting it on any
  other layer would do. Before, neither of the two viz dicts carried
  ``opacity`` at all, so the value was dropped on the floor and setting it
  appeared to do nothing whatsoever. ``windSpeedOpacity`` overrides the
  raster alone; ``particleOpacity`` is the per-particle stroke alpha, not a
  layer dimmer. Each slider stays the single source of truth for its own
  canvas, which is why these are two numbers rather than a number and a
  multiplier — a multiplier would put a handle at 0.8 while the thing it
  controls rendered at 0.4.
- **Asking for a band before it existed says so, in Python.**
  :data:`BAND_AVAILABLE_FROM` records when a band entered a product — GFS
  ``precipitation`` and ``dewpoint_2m`` both begin 2025-01-15 — so a
  window that predates one raises here, naming the band, the date and the
  alternative, instead of failing inside Earth Engine with nothing
  identifying the cause.

### geeViz.geeView — wind particles

Fourteen fixes, nearly all of them things the tests passed straight
through because they were about where pixels land rather than what
functions return:

- **The particles drew in the wrong Google Maps pane.** They were added to
  ``overlayLayer`` (pane z-index 101) while ``map.overlayMapTypes`` render
  inside ``mapPane`` (100) — so the flow covered the satellite basemap's
  label layer and no z-index could fix it, because z-index only orders
  siblings within one stacking context. They draw in ``mapPane`` now, and
  the labels sit on top where they belong.
- **A drag reorder moved half the layer.** The viewer's reorder listener
  knew about the speed raster and not the particle canvas, so dragging a
  wind layer split the pair.
- **The raster stayed on screen after the layer was switched off**, and
  toggling a layer could leave a second copy of another layer's tiles
  behind it.
- **The time lapse froze the particles on every step.**
- **The legend rendered as a white box and the sliders as hairlines.** The
  two opacity sliders are stacked rather than scrunched side by side, use
  the panel's stock slider styling and track, are ordered the way the map
  stacks them, and are sized in ``rem`` — the viewer's root font-size
  moves between 12 and 16 px with the viewport, so the px constants they
  used before were right at one end of that range and wrong at the other.
- **A time lapse can be switched off while it is still loading.** The
  toggle appeared only once loading finished, so the answer to "I started
  this by mistake" was to wait.

### geeViz.esriLib — a patch over georest, not a fork of it

- **``georest`` is a core dependency now and ``esriLib`` is deprecated.**
  The module delegates to ``georest.restesri`` rather than carrying its own
  copy of the same code: several bodies here were byte-identical to
  georest's, which is exactly how the two would have drifted apart. 859
  lines became 775.
- **What deliberately stays on this side** is only what georest should not
  have: geeViz's SSRF guard, applied at the new call boundary so
  delegation does not quietly remove a security check; the exception
  contract callers already depend on (georest raises ``RuntimeError`` for
  an unreachable host, this module has always raised ``ConnectionError``,
  so it translates at the boundary rather than rewriting a contract people
  import); and the ``addEsri*Service`` helpers, because adding a service to
  a geeViz ``Map`` is geeViz's business, not georest's.
- ``georest`` is stdlib-only, so making it core costs an install nothing.
  It is bounded ``>=0.2,<0.4``: ``esriLib`` reaches into private names
  (``_http.fetch_json``, ``_http.build_params``,
  ``portal._resolve_portal``, ``portal._resolve_url``,
  ``portal._detect_service_type``), private names can move in any release,
  and on a 0.x project the minor version IS the breaking boundary. 0.2.0
  and 0.3.0 are both verified — the esriLib suites pass 96/96 on each.

### geeViz.eeAuth

- **A minted workload tag names the env it came from** —
  ``wl_<16hex>__<env>``. The env was already part of the hash, so two
  deployments already minted different tags; they minted two *opaque*
  ones, and a usage poller handed a hash it did not mint cannot tell
  "another deployment's traffic" from "traffic nobody attributed", because
  Cloud Monitoring is per GCP project and every deployment of a tenant
  shares one. Naming the env restores just enough legibility to answer "is
  this mine?" without a lookup, and
  :func:`~geeViz.eeAuth.tags.env_of_workload_tag` reads it back. A tag
  carrying no env reads as "cannot say", never as foreign — every tag
  minted before this change looks like that, and treating those as someone
  else's would discard real usage.

### geeViz.outputLib.charts

- **``hovertemplate`` passes through**, and the figure is no longer
  rebuilt on every call.

### geeViz.fsInsights

- **The bundled FIA evaluation catalog holds 1,143 evaluations, not
  1,129.** The catalog had been refreshed and the prose describing it had
  not, in four places.
- **``lcms_class_properties`` now says so when class names cannot be
  matched to class values.** LCMS 2025-11 publishes the ``*_class_*``
  properties as comma-delimited strings, and one Change class is literally
  named "Insect, Disease, or Drought Stress" — so a comma split yields 18
  parts for 16 classes, and every label from that entry on silently shifts
  onto its neighbour's value. Which commas are separators is not
  recoverable from the string, so the function warns and flags
  ``names_unreliable`` rather than returning a confident mapping that is
  wrong in the middle. That is the "loudly, rather than through a
  mislabeled map" its own docstring already promised.

### Documentation

- **``geeViz.weather`` has an API reference page.** So do
  ``geeViz.esriLib`` (carrying its deprecation),
  ``geeViz.eeAuth.monitoring`` and ``geeViz.geePalettes`` — all four
  existed with no entry in the reference at all.
- **Five docstrings rendered wrong and now do not.** Four were reST tables
  whose cells were wider than their ``====`` border declared, which
  docutils reports as "Malformed table" and then drops from the output
  entirely: ``weather``'s downscaling table,
  ``fireLib.spread.GEODETIC_DISTANCE``, ``fsInsights.align``'s LCMS/FIA
  comparison, and ``fsInsights.vocab``'s parameter counts. The fifth was
  an ``inventoryLib`` return-value block that needed to be a literal block.

### Examples

Every example was run. The ones that were broken:

- **``areaChart_examples``** assumed the LCMS ``*_class_*`` properties were
  lists; 2025-11 publishes them as comma-delimited strings, so building a
  DataFrame from them raised "If using all scalar values, you must pass an
  index". It normalizes them now, and does not pretend to align names it
  cannot align.
- **``report_generation_examples``** indexed ``FIRE_NAME``; the EDW MTBS
  service returns ``fire_name`` today. ArcGIS REST makes no promise about
  the case of the field names it returns, so the example matches
  case-insensitively and ``edwLib``'s docstring now says why.
- **``eeAuthExamples``** had four separate faults: it registered an OAuth
  credential with no ``project=`` (an OAuth token carries none, so every
  later call failed with "Not signed up for Earth Engine" — an account
  error message standing in for a missing argument); it called
  ``eeCreds.stop()`` with no matching ``start()``, leaving the rest of the
  notebook with no proxy; it assumed every discovered credential can serve
  EE, when an ``adc-default`` from ``gcloud`` commonly cannot; and it fell
  back to ``__file__``, which does not exist in a notebook kernel.
- Worth knowing: that notebook stops the SHARED detached proxy, so it
  cannot run in parallel with other examples. Anything running beside it
  fails with a connection error that has nothing to do with the example.

## 2026.9.2 — September 14, 2026

### geeViz.weather — new module surface

- **`getForecastData` is the one entry point for forecast data**, not a
  wind function. `variable=` takes `"wind"` (u/v), a `VARIABLES` key, a
  list of keys, or `None` for the product's own bands. `getVariable` is
  gone — it overlapped, took a raw collection, and used a second
  parameter convention.
- **One time, one name, one unit, whichever model produced the image.**
  `system:time_start` is the VALID time; the band is the variable key;
  the value is in its `CANONICAL_UNITS` unit and the image carries a
  `wx_units` property saying so. u/v in m/s, temperature and dewpoint in
  C, precipitation mm/hr, humidity and cloud percent, pressure hPa,
  specific humidity g/kg. `to_celsius` is now `normalize_units` — the
  old flag was declared and never read, so passing `False` did nothing.
- **`kt` is a supported speed unit** (`3600/1852` exactly), which is
  what METAR, TAF, NWS marine and windy.com report wind in.
- **Terrain downscaling for three more variables** —
  `downscaleTemperature`, `downscaleDewpoint`, `downscalePrecipitation`,
  joining `downscaleWind`. All Liston & Elder (2006) MicroMet. Only wind
  needs a `region`; the others depend on height above the forecast
  cell's own mean elevation, which is local.
- **A model table in the module docstring** — resolution, archive start,
  init cadence, horizon and lead step for all four products, checked
  against the live collections by `test_model_table.py`.

### geeViz.weather — fixes

- **ECMWF was declared 0.4 degrees; it is 0.25.** Everything that
  trusted `native_scale_m` sampled ECMWF at 1.6x its real cell.
- **Runs within one collection do not all reach the same distance.**
  WeatherNext interleaves 6-hourly inits reaching 360 h with 20 interim
  hourly inits that stop at 48; ECMWF reaches 360 h from 00/12 and only
  144 h from 06/18. The newest run is therefore usually one that cannot
  cover a forward window. `getForecastData` picks the newest run that
  actually reaches the end of it.
- **ECMWF precipitation returned an all-zero image, silently.** Its
  `total_precipitation_sfc` is a running total since initialization and
  is identically zero at the analysis lead a past window returns. It is
  now `precipitation_accumulated`, a different quantity, and asking for
  `precipitation` raises with the reason.
- **Bicubic resampling overshot bounded fields** — measured over CONUS,
  cloud cover ran -10.3 to 111.4 percent and precipitation to
  -1.09 mm/hr. `PHYSICAL_RANGES` clamps them after conversion.
- **The downscaled fields printed the forecast grid.** The cell-mean
  elevation was piecewise constant (0.002 m between adjacent pixels
  inside a cell, up to 986 m at its edge) while the forecast it corrects
  is bicubic — so the subtraction stamped a checkerboard worth ~8 C onto
  the output. The reference is now interpolated the same way.
- `windQueryImage` removed; its one extra capability (`directionUnits`)
  moved into `windImage`, leaving the module on one parameter
  convention.

### geeViz.geeView — wind particles

- **Toggling a layer could leave a second copy of another layer's tiles
  on the map.** The particle module took its encoded u/v raster off the
  map with `overlayMapTypes.removeAt`, which shifts every higher slot
  while the `layerId` values addressing them do not move. It now uses
  `setAt(layerId, null)`, the same call the viewer's own `turnOff`
  makes.
- The particle layer has a **legend entry**: a comet swatch in the
  particle's colour over the layer's own speed ramp at low opacity,
  drawn from the same numbers the renderer uses.

### geeViz.outputLib.charts

- **Sub-daily collections could not be charted.** The formatted date is
  used as a band name and Earth Engine rejects `:` and spaces, so
  `date_format="YYYY-MM-dd HH:mm"` died on `Invalid band name` — while
  the `"YYYY"` default silently collapsed a 31-step hourly series to one
  row. Labels are now sanitized where they are made; formats that
  already worked are unchanged.

### geeViz.eeAuth

- The proxy landing page is served at `/ee-api` as well as `/ee-api/`.
  Without the trailing slash it was a 307 with an empty body — a browser
  follows it, curl and Insomnia do not, so the first thing anyone tries
  by hand looked like a dead server.
- Worked examples on that page for curl, Insomnia/Postman, Node.js,
  Express and the Earth Engine JavaScript SDK, using a tenant and
  project that are actually registered rather than placeholders.

### Examples

- `weather_forecast_examples.ipynb` covers wind particles, variables and
  units, ensemble percentiles, terrain downscaling, forecast time lapses
  and real ensemble members.
- `WeatherNextTimeLapse.py` **removed**, folded into that notebook. It
  was built on the WeatherNext Graph and Gen collections, both
  deprecated and both stopped publishing on 2026-07-29 — and because a
  deprecated Earth Engine id keeps resolving, it exited successfully
  every time while doing nothing.

## 2026.8.2 — August 21, 2026

### geeViz.eeAuth

- **The 2026.8.1 tag-store API was never importable.** That release
  announced `mint_workload_tag`, `TagStore`, `InMemoryTagStore`,
  `SQLiteTagStore` and `default_tag_store` as public API, but none of
  them were re-exported from `geeViz/eeAuth/__init__.py` — so
  `from geeViz.eeAuth import SQLiteTagStore` raised `ImportError`
  against a release whose notes said to call it. All six names (plus
  the new `ChainedTagStore`) are now exported and in `__all__`, as are
  the two attribution ContextVars added below.
- **New `ChainedTagStore` — write to one store, read from several.**
  More than one tag store is genuinely live on a dev box: the geeViz
  agent installs a Postgres-backed store while notebooks, standalone
  scripts and `python -m geeViz.eeAuth` mint into the sqlite default.
  A tag minted under one was invisible to the other's lookup, and the
  caller got a bare `None` that reads as "never minted" when the truth
  was "you asked the wrong store" — which is how EE usage ended up
  labeled `unattributed` while its mapping sat intact in
  `~/.geeViz/workload_tags.db`. The asymmetry is deliberate:
  - `put` → **primary only**. Writing to every backend would leave two
    partial, diverging copies and turn a lookup miss into "which one is
    right?". Attribution needs exactly one writer.
  - `lookup` → **every backend in order, first hit wins**. Reads have
    no such hazard, and the answer is the same wherever it came from,
    because tags are content-addressed: same parts + same secret
    always produce the same tag.
- **`ensure_started(proxy_port=...)` now defaults to `None` = "any
  healthy proxy will do".** Two entry points asked for the proxy with
  two different ports — `import` → `robust_init` → `ensure_started()`
  → 8889, and `Map.view()` → `ensure_started(proxy_port=Map.port)` →
  8001 — and a port difference was treated as staleness, so each
  killed the other's proxy. Any browser tab still pointed at the
  previous port died with `ERR_CONNECTION_RESET`, which is precisely
  what detached mode exists to prevent, plus two spawns and a kill per
  run each waiting up to 15s on `/health`. Reusability was already
  decided by the version + tenant fingerprint `/health` reports; port
  is just where a proxy happens to be listening. Pass an explicit int
  to pin it.
- **Attribution headers are gated behind `GEEVIZ_AGENT_ATTRIB_SECRET`.**
  `X-Agent-User-Email` tells the proxy who to **bill** for EE compute
  and whose CDU cap to consume, and the `/ee-api` path skips auth for
  peers that look like loopback — a judgment made from
  `request.client.host`, which uvicorn derives from a client-supplied
  `X-Forwarded-For` under `forwarded_allow_ips="*"`. A remote caller
  could therefore present as loopback and name any victim. The header
  is now sent only alongside `X-Agent-Attrib-Secret`, a per-process
  value compared with `hmac.compare_digest`; unsigned attribution is
  rejected and falls back to anonymous.
- **The default workload-tag builder now reads attribution
  ContextVars.** `CURRENT_USER_EMAIL`, `CURRENT_SESSION_ID`,
  `CURRENT_ACTION` and `CURRENT_BILLING_TENANT` (the last overriding
  the resolver's `tenant` argument) are folded into the mint **only
  when set**, so a standalone geeViz install — where nobody sets them
  — mints exactly the same four-part tag it always did, and the hash
  changes only when a real caller identity was propagated.

### geeViz.geeView

- **`import geeViz.geeView` raised `NameError: name 'Map' is not
  defined`.** `mapper.__init__` read `Map._DEFAULT_PORT`, but
  `Map = mapper()` is constructed at module scope, so `__init__` ran
  before that name was bound. About as bad as it gets for this
  package: the import is the entry point for essentially everything.
  It was also well camouflaged — `eeUsageMonitoring.ipynb` wraps the
  import in `except Exception: pass` while resolving `PROJECT`, so the
  breakage surfaced downstream as a confusing gRPC error against the
  literal placeholder `project='your-project-id'` rather than as the
  import error it was. Reads the class attribute through `self` now.
- **The `wl_` workload tag is no longer published to the browser
  behind a proxy.** `Map.view` baked `ee.data.setWorkloadTag("wl_...")`
  into the generated viewer JS, and the default-tag path promoted the
  same value into `setDefaultWorkloadTag(...)`. Behind an eeAuth proxy
  that value is dead weight — the proxy rewrites the query string on
  every POST and attributes server-side — so emitting it changed no
  billing outcome and only exposed an internal attribution id in page
  source, where anyone opening a shared map could read it. Standalone
  geeViz still emits it: with no proxy to substitute one, that is the
  only tagging mechanism, and dropping it there would silently untag
  every notebook and script map.
- **`Map.port` no longer evicts the eeAuth proxy.** The two constants
  name different things and are unchanged — in detached mode one
  process serves both `/geeView` and `/ee-api`, but in every other
  mode geeView runs its own daemon on `Map.port` and reverse-proxies
  `/ee-api` to the eeAuth proxy on its own port, so collapsing them to
  one number would make those two servers collide. The proxy is now
  pinned to `Map.port` only when a human set it explicitly.
- **`_state._tag` is read in its own `try`.** It shared an `except`
  with the `_default` read, so a failure on that private attribute —
  its shape varies across `earthengine-api` versions — discarded an
  already-valid default and silently untagged all post-load browser
  compute.

### geeViz.mcp

- **`sal.getWDPA` → `sal.getProtectedAreas`.** The agent instructions
  listed `sal.getWDPA` among "existing helpers". No such function
  exists anywhere in the package; the real one is
  `getProtectedAreas(area=None, iucn_cat=None, desig_type=None,
  name=None)` in `getSummaryAreasLib.py`. An agent following that line
  emits a call that `AttributeError`s — which also contradicts rule 1
  of the same document: "Never guess ... function names."

## 2026.8.1 — August 13, 2026

### geeViz.eeAuth

- **New workload-tag library primitives.** `geeViz.eeAuth.tags` now
  ships:
  - `mint_workload_tag(parts: dict, *, secret: str) -> "wl_<hex>"` —
    deterministic short hash of a canonicalized parts dict. Same
    parts + secret always yield the same tag, so re-mints collapse
    to one row in whatever store you pair it with.
  - `TagStore` Protocol with `put(tag, parts)` / `lookup(tag) -> parts`.
  - `InMemoryTagStore` (dict, thread-safe) and `SQLiteTagStore`
    (file-backed at `~/.geeViz/workload_tags.db`, survives kernel
    restart, Windows-safe via explicit connection close).
  - `default_tag_store()` — lazy SQLite singleton for standalone use.
- **New `eeCreds` methods.** All in one call — mint + store + set on
  the EE SDK so subsequent `.getInfo()` / `.getMapId()` calls carry
  the tag:
  - `eeCreds.setWorkloadTag(**parts) -> str`
  - `eeCreds.lookupWorkloadTag(tag) -> dict | None`
  - `eeCreds.setTagStore(store)` / `getTagStore()`
  - `eeCreds.setTagSecret(secret)`
  - `eeCreds.clearWorkloadTag()`
  - `eeCreds.restart(mode="detached")` — stop + `ensure_started`.
  - `eeCreds.stop()` now shuts down BOTH the in-process proxy AND
    any detached subprocess, and calls `ee.Reset()` so subsequent
    EE calls fail fast with a clear "not initialized" error instead
    of hanging on the dead proxy URL.
- **Default builder respects client-set tags.** The proxy's
  `_default_workload_tag_builder` now honors a `workloadTag`
  already in `request.query_params` (from `ee.data.setWorkloadTag`
  on the Python side or baked into a `getMapId` tile URL) rather
  than blindly overwriting it. When no client tag is present, the
  fallback mints reversible richer parts (`{tenant, cred, pid,
  src=proxy-default}`) and stores them so `lookupWorkloadTag()`
  works for auto-minted tags too.
- **Sensible SDK default installed at proxy start.** `eeCreds.start()`
  and `ensure_started()` install
  `ee.data.setDefaultWorkloadTag("geeviz__<tenant>")` when no default
  is set — untagged EE calls now surface as `geeviz__<tenant>` in
  Cloud Monitoring instead of an anonymous empty bucket.
- **Proxy modes: canonical names.** `attached` / `attached_strict` /
  `detached` / `legacy`. Old names (`auto`, `proxy`) still work as
  soft-deprecated aliases.
- **`ensure_started` reports actual mode.** Previously reused an
  in-process proxy but claimed `mode="attached"` when the underlying
  proxy was actually a detached subprocess. Now reports the actual
  mode via a new `_proxy_mode` singleton attribute — critical for
  `Map.view()` deciding whether to spin up its own daemon HTTP
  server. Also handles the reverse: an explicit `mode="attached"`
  request while a detached subprocess is running now correctly kills
  the subprocess and switches modes (previously the shortcut locked
  the caller into detached).
- **Auto-respawn on port change.** `ensure_started(proxy_port=N)`
  now respawns the detached subprocess when the existing one is on a
  different port. `Map.view()` feeds `Map.port` through so
  `Map.port = 1234` with detached mode auto-respawns rather than
  silently attaching to the old port.

### geeViz.eeAuth.monitoring (new)

- **New library module** for polling Cloud Monitoring EE usage. One
  reusable primitive:
  - `EEUsageMonitor(project, cost_per_eecu_hour=0.40)` — thread-safe
    client with a lazy singleton `MetricServiceClient` (~200-500ms
    saved per poll).
  - `monitor.poll(start_time, end_time=None, grouping_seconds=3600,
    snap_to=True) -> list[dict]` returning one row per
    `(workload_tag, bucket_start)` with `eecu_seconds`, `eecu_hours`,
    `cost_usd`. `snap_to=True` (default) floors/ceils to multiples
    of `grouping_seconds` from the Unix epoch so repeated polls
    return stable buckets. Any positive `grouping_seconds` works
    (60=minute, 3600=hour, 86400=day, 900=15min, etc.).
  - Return-key rename: `hour_bucket` → `bucket_start` (accurate now
    that grouping is variable).

### geeViz.geeView

- **Per-layer workload tagging in `Map.view()`.** `addLayer`,
  `addTimeLapse`, `addSelectLayer`, `addTileLayer`,
  `addDynamicMapService`, and `addAreaChartLayer` now capture the
  Python-side `ee.data.getWorkloadTag()` at add-time and stash it
  on the layer's `idDict`. `_build_run_js` emits interleaved
  `ee.data.setWorkloadTag(<tag>)` / `resetWorkloadTag()` in the
  generated `runGeeViz()` so each layer's getMapId (and downstream
  tile fetches) attribute to that layer's tag. Also emits
  `setDefaultWorkloadTag(<Python default>)` at the top so browser-
  side compute (area charts, click-query, elevation) inherits the
  Python-side default. No changes to `lcms-viewer.min.js` — the
  emit runs before the viewer JS's own `setDefaultWorkloadTag`.
- **`Map.port` is now a property + deprecated for detached mode.**
  Setting `Map.port` in attached mode still binds the local HTTP
  daemon on that port. In detached mode (the default) the browser
  talks to the subprocess directly; the port is fed through as
  `ensure_started(proxy_port=...)` which spawns/respawns the
  subprocess on that port.
- **Cleaner terminal output.** Removed the redundant "geeViz server
  at http://..." line before `geeView URL:` — one URL, less noise.

### geeViz.mcp

- **`search_geeviz` renamed to `search_codebase`.** Doc references
  updated across `mcp.rst`, `overview.rst`, and the shipped MCP
  diagram HTML.

### geeViz.examples

- **New `eeUsageMonitoring.ipynb`** — 5 examples covering:
  0. Baseline (no tags — sees the new `geeviz__<tenant>` default)
  1. `ee.data.setWorkloadTag("literal-string")`
  2. `eeCreds.setWorkloadTag(**parts)` (reversible via `TagStore`)
  3. Custom `workload_tag_builder=...` on `eeCreds.start()` (agent
     framework pattern)
  4. Multi-tenant — `addCreds(name=...)` × 3 + per-tenant rollup
- **`geeViz_geeMap_comparison.py`** now uses
  `USDOS/LSIB_SIMPLE/2017` for the Switzerland outline instead of
  a manually-downloaded GADM shapefile — works out-of-the-box.
- **`WeatherNextTimeLapse.py` / `weather_forecast_examples.ipynb`**
  preflight-check WeatherNext access and exit-with-hint if the
  calling credential can't read the gated dataset (was raising a
  cryptic `List.get: List is empty` deep in the render pipeline).
- **`areaChart_examples.ipynb`** — 10 sankey-cell fixes: the sankey
  `chart` field is already a rendered HTML string (per the 2026.6
  contract), so `display(HTML(sankey_fig))` — not
  `.to_html(...)` on top.
- **`esri_integration.ipynb`** — None-guard `r['url'][:60]` slice
  before the "no service URL, skipping" check.
- **`report_generation_examples.ipynb`** — wrap `.copyProperties()`
  chain in `ee.Image(...)` so `add_section` gets an `ee.Image`
  instead of an `ee.Element`.

## 2026.7.4 — July 16, 2026

### geeViz.outputLib._basemaps

- **GIF title-strip auto-shrinks when the title is wider than the
  strip.** Previously, a long title (e.g. "Great Salt Lake summer
  surface reflectance, 1985 — 2024") was measured, centered, and
  drawn against a fixed font size — if it overflowed the strip
  width, the leading `G` and trailing `4` got clipped and the read
  looked broken. The bold-font path now proportionally shrinks the
  font size to fit inside `width − 2 × margin` (single verification
  pass to correct for glyph-metric slop, plus a one-step tighten
  loop for the rare case where a wide glyph dominated the estimate).
  Font size is floored at 8 px so we don't render illegibly small
  labels on very narrow strips. Affects every GIF and filmstrip
  built through `outputLib.thumbs` that carries a title.

### geeViz.getImagesLib

- **Export-filename cleanup actually runs now.** Six lines across
  `exportToAssetWrapper`, `exportToDriveWrapper`, and
  `exportToCloudStorageWrapper` had a copy-paste bug that used a
  literal JavaScript regex string as the argument to Python's
  `str.replace` — e.g. `outputName.replace("/\s+/g", "-")`. Python's
  `str.replace` does not take regex, so the calls silently did
  nothing and spaces / forward slashes passed through untouched
  into EE asset names and Drive / GCS output filenames. Rewritten
  to `re.sub(r"\s+", "-", outputName)` (whitespace → dash) and
  `outputName.replace("/", "-")` (slashes → dash); `import re` added
  to the module. Also fixes the Python 3.12+ SyntaxWarning about
  invalid `\s` / `\/` escape sequences that surfaced on every
  sphinx-autodoc pass.

### geeViz.migrateGEEAssets

- **No side effects at import time.** The module previously ran
  `ee.Initialize()` at line 3 and `batchChangePermissions(None,
  sourceRoot, ...)` at the bottom, so `import geeViz.migrateGEEAssets`
  from any tool (autodoc, an agent's tool listing, a REPL exploring
  the package) actually tried to change permissions on a hardcoded
  personal test asset — burning through the caller's EE creds and
  raising confusing 404s along the way. All script-mode logic
  (`ee.Initialize`, the `batchChangePermissions` seed call) is now
  behind an `if __name__ == "__main__":` guard. Run the migration
  the intended way with `python -m geeViz.migrateGEEAssets`.
- **`getTree` no longer trips on unreadable subtrees.** When
  `ee.data.listAssets({"parent": fromRoot})` raised (missing folder,
  permission denied), the bare `except` printed the error but left
  the local `assets` unbound; the very next `for asset in assets:`
  then raised `UnboundLocalError`, masking the original EE error.
  The except now returns the accumulated tree so far, letting the
  outer walk continue past the bad subtree instead of aborting.

### Documentation

- **`ee_auth.rst` (new page in geeViz docs)** — dedicated Earth
  Engine authentication guide. Covers the two-mode client init
  (proxy vs. direct-token), the tenant-routing story
  (`/ee-api/t/<tenant>/` URL path segment, prepended to per-session
  `runGeeViz.js` by `Map.view()`), a worked two-maps / two-tenants /
  two-billing-projects example with concrete traffic captures for
  `getMapId` / `value:compute` / `image:computePixels` / thumbnails,
  and non-Google runtime coverage (AWS Workload Identity Federation,
  Azure Managed Identity, on-prem OIDC). Ships an interactive
  drawio diagram + full-resolution PNG.
- **New per-package READMEs.** `outputLib/README.md` describes the
  charts / thumbs / reports / themes surface; `geeView/README.md`
  walks the served-frontend layout (`index.html`, per-session
  `runGeeViz.js`, `lcms-viewer.min.js`) and the JS boot order.
- **`eeAuth/README.md` expanded.** Tenant routing section rewritten
  to put the `/ee-api/t/<tenant>/` URL path prefix first (with the
  actual JS snippet `Map.view()` prepends to `runGeeViz.js` shown
  inline), adds the "How `Map.view()` pins each browser tab"
  walk-through, and the same two-tenants / two-billing-projects
  worked example that ships in the new `ee_auth.rst` doc page.
- **`mcp/README.md` — accurate alias list + related-package links.**
  The "Persistent REPL namespace" section now enumerates every
  alias `run_code` binds (`ee`, `Map`, `gv`, `gil`, `sal`, `edw`,
  `gm`, `palettes`, `cl`, `tl`, `rl`, `pd`/`pandas`, `np`/`numpy`,
  `save_file`) instead of stopping at five, so the docs match what
  `env_info(action="namespace")` actually returns.

### Docstrings — sphinx build now clean

Several module docstrings had formatting that tripped docutils on
sphinx-autodoc (invalid indentation, block quotes without trailing
blank lines, markdown code fences that RST doesn't understand,
markdown table separators being interpreted as RST substitution
references). All fixed with no behavior change:

- `eeAuth/registry.py` — blank line before the env-var convention
  bullet list.
- `eeAuth/client.py` — `tenant_context` example rewritten as a
  proper `.. code-block:: python` directive.
- `foliumView.py` — module-level `Example:` code block reformatted.
- `geePalettes.py` — replaced ` ```python ` fences with RST literal
  blocks (`Example — X::`).
- `esriLib.py` — markdown-style service-type table replaced with an
  RST grid table.
- `outputLib/charts.py` — blank line before the numbered list in
  `prepare_sankey_data`.
- `mcp/server.py` — `map_control` action-value list pulled out of
  the `Args:` block into a standalone bulleted list so napoleon
  doesn't have to parse nested bullets under an Args entry.

### Notebooks

- **`!python -m pip install geeViz` → `subprocess.check_call(...)`
  across 18 example notebooks.** The bang-syntax is a Jupyter shell
  magic, not valid Python, so pygments' Python lexer flagged every
  notebook with a highlighting warning. Rewritten to a pure-Python
  subprocess install (same semantics: install if missing, then
  import), with the surrounding `except:` tightened to
  `except ImportError:` so a stray SyntaxError elsewhere can't be
  silently swallowed by the install fallback.
- **First-cell heading promotion.** `Annual_NLCD_Viewer_Notebook`,
  `LCMAP_and_LCMS_Viewer_Notebook`, and
  `geeViewVSFoliumViewerExampleNotebook` opened with `## ` (H2)
  instead of `# ` (H1); MyST / nbsphinx flagged them as
  "Document headings start at H2, not H1." Promoted the first
  markdown heading to H1 in each.
- **`eeAuthExamples.ipynb` — Section 9 (`Map.view()` integration)
  expanded.** New markdown intro explaining that the browser tab
  is pinned to the current tenant via the `/ee-api/t/<tenant>/`
  URL path segment (not the query string), plus a new inspection
  code cell that prints `eeCreds.proxy_url`, `eeCreds.current()`,
  and the exact URL `Map.view()` would open — so readers can see
  the wiring without hunting through JS.

## 2026.7.3 — July 13, 2026

### geeViz.eeAuth

- **Colab defaults to `auto` proxy mode.** The 2026.7.1 detached-mode
  default breaks Colab: the detached proxy runs in a separate process
  and doesn't see the project id resolved by `robust_init`'s
  interactive prompt in the notebook kernel, so every `/ee-api`
  request gets signed without `x-goog-user-project` and EE returns 403
  (the viewer chrome loads but layers don't render). In Colab the
  default is now `auto` (in-process daemon-thread proxy) so
  `sync_oauth_project` after the prompt actually reaches the proxy's
  tenant registry. Desktop users still get `detached` by default;
  Colab users who want detached can opt in with
  `GEEVIZ_EEAUTH_MODE=detached` (typically after setting the project
  explicitly before importing geeViz).
- **`sync_oauth_project` now covers ADC entries.** In Colab and other
  ADC-based environments (Cloud Run, GCE, Cloud Build) the credential
  is registered as an ADC entry, not OAuth. The old sync helper only
  touched OAuth entries, so after `robust_init` prompted the user for
  a project the ADC entry's `project_id` stayed empty and downstream
  proxy calls signed without `x-goog-user-project`. ADC entries now
  get the same treatment; SA entries are still left alone (their
  `project_id` from the JSON key is authoritative). The cached
  `Credentials` object is also invalidated so the next mint re-applies
  `with_quota_project` against the new value.
- **Skip stub GCE-metadata ADC in Colab.** In fresh Colab kernels
  `google.auth.default()` hands back `compute_engine.Credentials`
  because google-auth's env probe thinks it's on GCE, but
  `metadata.google.internal` doesn't resolve. Every proxy request
  then tried to mint a token, hit 404, retried five times with
  exponential backoff, and emitted a wall of `TransportError`
  tracebacks before `ee.Authenticate(auth_mode='colab')` finished. A
  quick 0.5s ping to the metadata server now gates ADC registration
  — if the credentials are GCE-typed but the metadata server isn't
  reachable, the ADC entry isn't registered and the noisy retry loop
  disappears. Real GCE hosts (which respond in single-digit ms) are
  unaffected.
- **Success message on `robust_init`.** Every non-fast-path success
  now prints one unconditional line — e.g.
  `geeViz: Earth Engine ready (project='geeviz-geo-agent', source=interactive-auth-prompted-project)`
  — so the user gets clear confirmation the bootstrap worked,
  especially valuable after the Colab flow's mix of google-auth
  retries and the interactive project prompt. The already-initialized
  fast path stays silent so repeat imports don't spam the output.

### Notebooks

- **Github + Colab badge headers on every notebook.** Six examples
  (`eeAuthExamples`, `esri_integration`, `googleMapsLib_examples`,
  `report_generation_examples`, `thumbLib_examples`,
  `weather_forecast_examples`) were missing the standard "see
  sources / open in Colab" badge header at the top. All 24 example
  notebooks now carry the badges so anyone browsing the repo can
  jump straight into a runnable Colab session.

## 2026.7.2 — July 13, 2026

### geeViz.eeAuth

- **Project prompt retries on failure.** When the auto-resolution chain
  fails and `robust_init` has to prompt for a project id, a typo or an
  inaccessible project no longer instantly kills the import. The user
  now gets three attempts, only the working value is cached, and stale
  cached projects (deleted, access revoked, wrong Google account signed
  in) are invalidated on failure instead of poisoning future runs. Also
  addresses the common Colab pattern of authenticating with one Google
  account and typing a project owned by another.

### geeViz.geeView

- **Colab map render fix (detached-mode proxy port).** When Colab users
  explicitly opt into `GEEVIZ_EEAUTH_MODE=detached`, `Map.view()` now
  exposes the eeCreds proxy's actual port (parsed from `ee_proxy_url`,
  e.g. 8889) via `google.colab.kernel.proxyPort` instead of the default
  `self.port` (8001). Under the 2026.7.1 detached-mode default the
  in-process daemon server on 8001 wasn't started, so the old code was
  asking Colab to proxy a port where nothing was listening and the
  iframe rendered blank.

## 2026.7.1 — July 13, 2026

### MCP Server slimmed to 12 tools (21 → 12)

- **Consolidation, not deletion.** Report tools, examples, list_assets,
  and track/cancel_tasks were removed as dedicated tools; their
  functionality is now reached through the pre-loaded REPL aliases
  (`rl.build_report()`, `ee.data.listOperations()`, etc.) inside
  `run_code`. One execution primitive plus a rich namespace ended up
  more flexible than a proliferation of narrow wrappers.
- **Unified search.** `search_functions`, `get_reference_data`, and
  `examples` collapsed into a single `search_geeviz` tool that handles
  keyword lookup, signature retrieval, module listing, reference-dict
  values, and example script source. Backed by an AST-based module
  index — zero imports until a runtime value is actually requested.
- **Same feature coverage, fewer decisions for the agent.** Every
  workflow that worked before still works; there's just one obvious
  entry point per capability. The `run_code` REPL comes with `ee`,
  `Map`, `gv`, `gil`, `sal`, `cl`, `tl`, `rl`, `gm`, `edwLib`,
  and `save_file` pre-loaded.

### geeViz.eeAuth

- **Colab / hosted-notebook auth fix.** `robust_init` no longer hardcodes
  `auth_mode='localhost'` in the interactive fallback. In Colab (detected
  via `google.colab` in `sys.modules`) it uses `auth_mode='colab'` so
  the silent `google.colab.auth` flow runs; in Kaggle it uses
  `auth_mode='notebook'` for the URL/code-paste flow. Desktop dev keeps
  `auth_mode='localhost'`. Fixes `from geeViz.geeView import *`
  hanging in Colab when EE creds weren't already present (localhost from
  the Colab VM can't reach the user's browser).
- **Per-thread `httplib2.Http` cache** for `TenantAwareHttp` on top of
  the 2026.6.1 thread-safety fix — cuts fan-out warm-up latency for
  repeat parallel `getMapId` calls (e.g., iterated `Map.testLayers()`).

### geeViz.outputLib.reports

- **`Report.generate()` now raises on section failures by default.**
  Prior behavior — errors were caught per-section, stored on
  `sec.error`, and embedded as red boxes inside the rendered HTML.
  Fine for a human reviewer who reads the final report; invisible
  to an agent calling `rl.build_report(...).generate()` inside
  `run_code`, which just saw a normal string return. Now
  `generate()` raises `rl.ReportGenerationError` when any section
  (or the executive summary) errored, carrying `.errors` (per-section
  detail), `.failed_sections` (titles), and `.html` (the partial
  report that would have been written). Successful section results
  are cached, so a debug-and-retry cycle only recomputes the fixed
  sections. Pass `generate(strict=False)` for the legacy
  silent-partial behavior.
- **New `Report.errors` property** exposes the same per-section
  error dict for callers who opted into `strict=False` — poll it
  after `generate()` returns.
- **Executive-summary errors** are now tracked separately (under
  key `"__summary__"` in `errors`) rather than swallowed into the
  fallback string.

### geeViz.geeView

- **`Map.view()` cache-buster** — appends a per-call `?v=<timestamp>`
  in detached-proxy mode. Fixes the notebook regression where a second
  `Map.view()` after `Map.clearMap()` kept showing the previous cell's
  layers because the browser tab's URL hadn't changed and Chrome
  silently focused the existing tab without reloading. Each call now
  navigates to a unique URL, forcing a full re-fetch of the embedded
  `run_js` so the displayed layers always match the current
  ``mapCommandList``.

### Packaging

- **Explicit eeAuth deps in `install_requires`** — ``fastapi``,
  ``uvicorn``, ``httpx``, ``httplib2``, ``google-auth``. Previously
  pulled transitively; declaring them keeps ``import geeViz.eeAuth``
  robust to a future transitive drop by ``earthengine-api`` or
  ``google-cloud-storage``.

## 2026.6.2 — June 23, 2026

- **`eeAuth` and `outputLib` package inclusion bug fix

## 2026.6.1 — June 10, 2026

### geeViz.eeAuth — detached default + same-port `/geeView`

- **`GEEVIZ_EEAUTH_MODE=detached` is the new default** (was `auto`). The
  proxy is spawned as a separate `python -m geeViz.eeAuth` background
  subprocess identified by a state file at
  `<tmp>/.geeViz_eeauth_proxy.json` (PID, port, tenant fingerprint,
  version). It survives the calling script's exit, so multi-`Map.view()`
  scripts no longer block, and re-running the same script reuses the
  existing proxy without re-spawning or re-authenticating. Override with
  `GEEVIZ_EEAUTH_MODE=auto` for the legacy in-process daemon-thread
  proxy (dies with the script).
- **Same-port architecture** — the detached proxy now mounts the
  geeView static tree at `/geeView/*` on the same port as `/ee-api/*`
  (8889 by default). The browser tab loads from
  `http://127.0.0.1:8889/geeView/` and makes EE calls back to
  `http://127.0.0.1:8889/ee-api/t/<tenant>/v1/...` on the same origin.
  No daemon-thread HTTP server, no CORS hop, no port juggling.
- **Path-prefix tenant routing** — the FastAPI proxy (`eeAuth.server`)
  now parses `/ee-api/t/<tenant>/<rest>`, strips the prefix, and routes
  the request as that tenant. The legacy daemon-thread server used to
  own this responsibility; moving it onto the FastAPI proxy is what
  unblocks the same-port architecture above. A bare `/ee-api/t/<tenant>`
  (no trailing segment) returns `204` as a tenant-ack ping.
- **Thread-safe `TenantAwareHttp`** — the EE SDK's shared HTTP transport
  now uses per-thread `httplib2.Http` instances (via `threading.local()`).
  Parallel `getMapId` fan-out — for example `Map.testLayers()` with its
  `ThreadPoolExecutor(max_workers=8)` — no longer hits the
  `'NoneType' object has no attribute 'close'` /
  `WinError 10038: not a socket` socket race that the previous
  single-instance transport produced.
- **Clean Windows spawn** — the detached subprocess now uses
  `CREATE_NO_WINDOW` (0x08000000) instead of `DETACHED_PROCESS`. The
  brief cmd-window flash that appeared on first `Map.view()` is gone.
- **Standalone runner mounts `/geeView`** — `python -m geeViz.eeAuth`
  now mounts both `/ee-api/*` and `/geeView/*` on its listening port,
  so a Cloud-Run-deployed proxy can serve a `Map.view()` export the same
  way the auto-spawned local proxy does. Default port aligned to `8889`
  (the agent UI uses `8888`, so they coexist).

### Map.view()

- **Detached by default** — `Map.view()` defaults to
  `GEEVIZ_EEAUTH_MODE=detached`, opens the browser to
  `<proxy_base>/geeView/`, and returns immediately (no `time.sleep(3)`
  to keep an in-process daemon alive). The browser tab is fully
  self-sufficient and survives script exit.
- **Skips the in-process daemon HTTP server** when running against a
  detached proxy. `_ensure_server(self.port)` is only called for Colab,
  Workbench/Cloud Run `/proxy/<port>/` deployments, and the legacy
  fallback path.
- **Skips `_set_ee_api_upstream`** in detached mode — the page is
  same-origin to `/ee-api/`, so no reverse-proxy hook is needed.
- **Multi-`Map.view()` scripts** — each call writes a per-session
  `runGeeViz.js` and opens a tab; the script can exit before the
  browser finishes loading and the detached proxy continues serving.

### Documentation

- **`examples/eeAuthExamples.ipynb` refreshed** — TL;DR, Section 1
  (zero-config), Section 9 (`Map.view()` integration with the new
  same-port architecture), Section 10 (added the `detached` mode and
  the full four-mode comparison table), Section 11 (in-process vs
  detached lifecycle, state-file inspection), Section 13 (standalone
  CLI on port 8889 with both header-based and path-prefix tenant
  examples), and the Quick Reference table all updated.
- **Sphinx docs** — `eeAuthExamples` notebook now appears under a new
  "Authentication & Multi-Tenant Proxy" section in `examples.rst`. The
  `modules.rst` eeAuth prose rewritten to reflect the detached default,
  same-port architecture, path-prefix routing, and thread-safe
  transport. New "Authentication & Multi-Tenant Proxy" section added
  to `overview.rst`.

## 2026.5.1 — May 29, 2026

### geeViz.eeAuth (new package)

- **Multi-tenant EE auth proxy** — a single Python process can now serve
  Earth Engine on behalf of many service accounts concurrently, bypassing
  the `ee.Initialize()` global-credential limitation. `Map.view()`
  auto-starts the proxy on first use; multi-credential workflows use
  `eeCreds.addCreds(...).use("<name>")` to switch tenants in-process.
- **`EECreds` class** — discover, register, switch, and introspect
  credential entries. Singleton `eeCreds` is the main entry point.
- **`eeCreds.discover()` env-var autodetection** — finds whatever
  credentials are present: `$GOOGLE_APPLICATION_CREDENTIALS`,
  `~/.config/earthengine/credentials`, gcloud ADC, `$GEE_SERVICE_ACCOUNT_B64`,
  per-tenant `$GEE_<NAME>_SERVICE_ACCOUNT`, and the new keyless paths
  below. Idempotent — safe to call repeatedly.
- **`eeCreds.robust_init()`** — the canonical EE bootstrap. Decision
  tree: try eeAuth proxy → EE refresh token → ADC fallback → interactive
  `ee.Authenticate`. Replaces the bespoke env-var dance previously
  scattered across consumers.

### Keyless authentication paths (security: no SA keys on disk)

- **`eeCreds.addADC()`** — register the runtime's Application Default
  Credentials as a tenant entry. On Cloud Run with an attached service
  account, on GKE with workload identity, or on AWS via Workload Identity
  Federation, this is the path that boots the proxy without any JSON key.
- **`eeCreds.addImpersonation(target_email, name)`** — mint tokens by
  impersonating a target service account at request time via
  `google.auth.impersonated_credentials`. No key material held; the
  runtime's ADC source must hold `roles/iam.serviceAccountTokenCreator`
  on the target.
- **WIF (Workload Identity Federation) support** — `external_account`
  credential JSON (from `gcloud iam workload-identity-pools create-cred-config`)
  is recognized by `_classify` and routes through the ADC path. Use for
  AWS-hosted agents that federate into GCP.
- **`GEE_<NAME>_SA_EMAIL=<email>` env-var pattern** — discover keyless
  per-tenant impersonation from env. Coexists with the legacy
  `GEE_<NAME>_SERVICE_ACCOUNT=<b64>` keyed pattern. Optional companion
  `GEE_<NAME>_PROJECT=<id>` overrides the quota project per tenant.
- **Bare SA-email auto-routing** — `eeCreds.addCreds("svc@p.iam.gserviceaccount.com", "name")`
  detects the email shape and routes to `addImpersonation` so the same
  one-liner registers both keyed and keyless tenants.

### MCP Server

- **`_init_ee_credentials` replaced** with `geeViz.eeAuth.robust_init()`.
  ~60 lines of bespoke SA-key/inline-JSON/ADC dispatching collapse to one
  call that handles every discovery source uniformly (B64, per-tenant SA
  env vars, WIF, impersonation, ADC). Standalone MCP usage (e.g. Claude
  Code via stdio) and chat-UI proxy mode both work without changes.
- **Project derivation from `GEE_SERVICE_ACCOUNT_B64`** in proxy mode —
  decodes the SA JSON's `project_id` directly when `$GEE_PROJECT` isn't
  set, eliminating a translation env var.

### geeViz.esriLib (new module)

- **Esri Feature Service integration** — query, download, and convert
  ArcGIS Online / Portal feature services into `ee.FeatureCollection`
  objects. Bridges the ArcGIS data layer with geeViz / Earth Engine
  analysis workflows.
- **`docs/esri-integration-design.md`** — architecture and conversion
  patterns between Esri JSON, GeoJSON, and EE.
- **`examples/esri_integration.ipynb`** — worked examples.

### outputLib.themes (new module)

- Centralized chart theming primitives shared across
  `outputLib.charts` and `outputLib.reports`.

### Testing

- **`geeViz/eeAuth/tests/`** — new package: `test_eeCreds.py`,
  `test_discovery_and_modes.py`, `test_library.py`. Covers WIF,
  impersonation, ADC fallback, env-var discovery, and the new keyless
  shapes end-to-end.
- New `geeViz/tests/`: `test_add_tile_layer.py`,
  `test_apply_theme.py`, `test_esriLib.py`, `test_export_layer_json.py`,
  `test_no_adk_template_collisions.py`, `test_search_geeviz_repl.py`,
  `test_auto_date_format.py`, `test_continuous_histogram.py`,
  `test_empty_chart_detector.py`, `test_multi_output_reducer.py`.

### Examples

- **`examples/eeAuthExamples.ipynb`** — walks through single-credential
  usage, multi-credential workflows, the proxy lifecycle, and the
  keyless paths above.

### geeView, getImagesLib, getSummaryAreasLib, outputLib

- Misc improvements, bug fixes, and chart/report polish across modules
  (see commit log for details).

## 2026.4.2 — April 21, 2026

### geeView

- **`Map.view()` display logic reworked**: Notebooks now default to IFrame only (no extra browser tab). Scripts default to browser only. If one is explicitly set, only that one opens. Both can be enabled by setting both to `True`.
- **`Map.testLayers()` autoViz validation**: When `autoViz: True`, validates that image bands have matching `<bandName>_class_values/names/palette` properties. Returns error (not just warning) when no band has class properties — the map will break without them. Also detects orphaned properties set for wrong band names.

### outputLib.charts

- **`save_chart_html()` simplified**: Removed `deepcopy` and theme re-application that was corrupting Plotly binary data (`bdata`). Now uses `fig.write_html()` directly. Removed `theme`, `sankey`, `bg_color`, `font_color` params (charts are already themed by `summarize_and_chart`).
- **`_safe_write_file` encoding fix**: Now uses `encoding="utf-8"` for text writes, fixing `UnicodeEncodeError` on Windows (cp1252) for characters like `→`.

### outputLib.thumbs

- **GIF date labels larger**: `date_font_size` now defaults to 1.4× `label_font_size` (was equal), making year labels more prominent than scalebar ticks.
- **Pydoc fixes**: Corrected `crs` default (EPSG:3857, not None), `inset_on_map` default in `generate_filmstrip` (False, not True), and documented missing params (`burn_in_geometry`, `geometry_outline_color`, `clip_to_geometry`, etc.).

### MCP Server

- **`run_code` `stream_stdout` param**: New `stream_stdout=True` option streams print output to a file that the agent frontend can poll in real-time. Default `False` (backward compatible).
- **Agent instructions updated**: `search_datasets` and other MCP tools are now documented as tools (not Python functions) in COMMON MISTAKES to prevent `NameError` in `run_code`.

## 2026.4.1 — April 15, 2026

### MCP Server — Map Test Action and Tool Fixes

- **`map_control(action="test")`** — new action that captures a PNG of the geeView map via headless Chrome DevTools Protocol (CDP). Returns `tile_errors` (HTTP 4xx/5xx on EE tile URLs) and `console_messages` (JS errors/warnings) for programmatic error detection. Used as an internal quality gate: agents call `test` before `view`, fix any tile errors silently, then show the clean map to the user. Requires `websocket-client` (`pip install websocket-client`); falls back to simple `--screenshot` if not installed. Screenshot PNGs are saved to `generated_outputs/` with timestamps.
- **Restored `@app.tool` decorators** for `cancel_tasks` and `get_streetview` — both were defined but not exposed as MCP tools since the 27→21 consolidation
- **Updated all MCP documentation** — tool counts, stale tool name references (`get_api_reference`, `view_map`, `get_thumbnail`, `extract_and_chart`, `geocode`, etc.) updated to current names across `mcp/README.md`, `mcp/agent-instructions.md`, `mcp.rst`, `geeViz.mcp.server.rst`, and `server.py` help text


### Map Viewer — file:// Support (No HTTP Server Required for Scripts)

- **`Map.view()` now opens `geeView/index.html` directly via `file://` URL** in plain Python scripts — no HTTP server, no subprocess, no port management. The access token and project id are passed via the same `?accessToken=…&projectID=…` URL query string the viewer has always used.
- **In notebooks (VS Code, Jupyter)**, `Map.view()` spins up a lightweight in-process threaded `http.server` (daemon thread) for iframe display, since VS Code's webview blocks `file://` in iframes. The server auto-picks a free port if the preferred one is held by another process.
- **`run_local_server()` rewritten** — replaced `subprocess.Popen(['python', '-m', 'http.server'])` with an in-process `ThreadingTCPServer`. No more subprocess management, orphan PIDs, or chdir side effects.
- **`buildgeeViz.py` patches for `file://` compatibility** — the build script now applies three targeted edits to the viewer assets: (1) replaces the XHR-based `$.getScript()` runtime loader in `lcms-viewer.min.js` with a `document.createElement('script')` DOM loader that works under `file://`; (2) strips the dead `require(...)` Node fallback from `changeDetectionLib.js`; (3) fixes the protocol-relative jQuery-UI CSS URL (`//code.jquery.com/...` → `https://code.jquery.com/...`).
- **New method: `Map.refresh()`** — re-runs the last `view()` call with a freshly minted access token.
- **Backward compatible.** Existing example scripts and notebooks that call `Map.view()` work unchanged. `Map.port`, `Map.proxy_url`, `IS_COLAB`, `IS_WORKBENCH`, `run_local_server()`, `isPortActive()` all still exist.

### Sankey Charts — Direct D3 Rendering (no Plotly)

- **`chart_type='sankey'`** is now the preferred way to request Sankey diagrams (replaces `sankey=True`)
- **New function: `chart_sankey_d3()`** — builds D3 Sankey HTML directly from `prepare_sankey_data()` output, skipping Plotly entirely
- `summarize_and_chart()` now returns a **dict** (`{"df": ..., "chart": ...}`) instead of a tuple. Sankey returns `{"df": ..., "chart": sankey_html, "matrix": ...}`. All thumbnail/GIF/filmstrip functions now return `{"bytes": ..., "format": "png"|"gif", "html": ...}` instead of `{"thumb_bytes": ...}` or `{"gif_bytes": ...}`
- `summarize_and_chart(chart_type='sankey')` returns `sankey_html` as a self-contained D3 HTML string with native SVG `linearGradient` links
- **New function: `sankey_iframe()`** — wraps sankey HTML in a `data:text/html;base64` iframe for Jupyter notebook display
- `transition_periods` now uses flat year lists `[1990, 2000, 2024]` instead of nested ranges `[[1990,1995], [2000,2005]]`
- Removed old `chart_sankey()` (Plotly builder) and `_sankey_to_html_plotly()` — all sankey rendering is now pure D3
- Download filename for sankey PNG reflects the chart title

### Chart Improvements

- **`band_names` accepts strings** — `summarize_and_chart`, `zonal_stats`, `get_obj_info`, and `auto_viz` now accept `band_names='Land_Use'` or `'NDVI,NBR'` (comma-separated) in addition to lists. Strings are automatically split into lists.
- **`max_x_tick_labels`** (default 10) and **`max_y_tick_labels`** params on `chart_time_series`, `chart_multi_feature_timeseries`, and `summarize_and_chart` — auto-thins tick labels using nice strides (1, 2, 5, 10, 20, 50...)
- **`%` suffix** on y-axis tick labels when `y_label` contains `%` (e.g. "% Area")
- **X-axis dead space fix** — `range` constrained to `[min - 0.5, max + 0.5]` for integer axes
- **`class_visible`** now works for multi-feature time series subplots and grouped bar/donut charts (was only applied to single-geometry charts)
- **Download filename** for Plotly charts reflects the chart title (patched `fig.show()` and `fig.to_html()` with `toImageButtonOptions`)

### Thumbnail Improvements

- **Expanded EE region** for basemap compositing — EE thumbnail request now covers the same geographic extent as the basemap (including padding margin), eliminating the gap where only basemap showed
- **CRS-aware north arrow** — `crs` parameter now propagated through `_assemble_with_cartography` so grid convergence angle is computed and the arrow rotates for projected CRS
- **CRS-aware inset map** — extent indicator drawn as a projected polygon (not axis-aligned rectangle) when using projected CRS like EPSG:5070
- **Multi-feature grid inset fix** — inset now uses union of all feature bounds; grid expands vertically when legend fills the column to make room for inset below
- **Uniform cell sizing** — grid cells use max width/height across all frames, centered with padding (different-shaped features no longer cut off)
- **`clip_to_geometry`** now works for multi-feature grids (was always clipping)
- **`ee.Feature` / `ee.Element` support** — `fc.first()` (returns `ee.Element`) now works in `generate_thumbs()`, `summarize_and_chart()`, and all thumbnail functions
- **`auto_viz` fix** — `red/green/blue` band names no longer hardcode `min:0, max:255`; properly delegates to `auto_viz_continuous` for data-driven stretch

### Roads Data Expansion (`getSummaryAreasLib`)

- **`getRoads(area, source='tiger', year=2024)`** — expanded from TIGER 2016 only:
  - `source='tiger'` (default): TIGER roads, years 2012-2025 via community catalog
  - `source='grip'`: GRIP4 (Global Roads Inventory Project), 7 regional shards with road type classification (`GP_RTP`: 1=Highway through 5=Local)

### MCP Server Optimization (27 → 21 tools)

- **Removed 5 tools** that were thin wrappers around `run_code`: `get_thumbnail`, `extract_and_chart`, `edw_query`, `geocode`, `get_catalog_info` — saves ~3,200 tokens of schema overhead per conversation. `inspect_asset` now includes catalog metadata (title, provider, keywords, viz params)
- Use `run_code` with `tl.generate_thumbs()`, `cl.summarize_and_chart()`, `edwLib.query_features()`, `gm.geocode()` instead
- **Agent instructions rewritten** — 414 lines → 59 lines (86% reduction) as compact rules + pitfalls format; no examples (model uses `get_api_reference` and `examples` tools on demand)
- **`inspect_asset` rewrite** — catalog metadata (`date_range`, `title`, `provider`) extracted from `ee.data.getInfo` instantly (no compute); live queries (count, bands, dates) run in daemon threads with 10-second timeout; never hangs on large collections like S2
- **`run_code` idle timeout** — timeout now tracks inactivity (no new stdout/stderr output for 120s) instead of total elapsed time; long-running code that keeps printing can run indefinitely

### New Example Files

- **`WeatherNextTimeLapse.py`** — deterministic (Graph) and 64-member ensemble (WeatherNext 2) forecast time lapses with temperature, wind, precipitation, MSLP, 500 hPa height, SST, and ensemble spread
- **`weather_forecast_examples.ipynb`** — comprehensive notebook covering GFS, ECMWF IFS, WeatherNext Graph, and WeatherNext 2 with model comparison difference maps
- Consolidated `getSummaryAreasExampleNotebook.ipynb` into `getSummaryAreas_thumb_and_chartingLib_examples.ipynb` — every section now includes thumbnail generation with varied basemaps, CRS projections, inset maps, geometry burn-in, and Sankey charts alongside time series

### Documentation

- **`modules.rst`**: Added `outputLib.themes` module; updated outputLib as parent section
- **`overview.rst`**: Added `edwLib`, `googleMapsLib`, `outputLib.themes`; updated autosummary list
- **`examples.rst`**: Added sections for charting/thumbnails, reports, Google Maps, weather forecasts, pandas integration
- **`installation.rst`**: Expanded API key setup with step-by-step instructions for both Gemini and Google Maps Platform keys
- **`mcp.rst`**: Updated tool count to 22; added 40+ example questions across 9 categories
- **`README.md`**: Updated MCP tools table, API key instructions, tool count
- **`superSimpleGetS2`** docstring: marked as preferred S2 function
- **`getSentinel2Wrapper`** docstring: marked as deprecated in favor of `superSimpleGetS2`
- Removed stale `mcp/edw.py` (duplicate of `edwLib.py`)

## 2026.3.3 —  March 26, 2026

### New: Google Maps Platform Integration (`geeViz.googleMapsLib`)

- **New module: `geeViz.googleMapsLib`** — 24 functions for ground-truthing remote sensing analysis using Google Maps Platform APIs:
  - **Geocoding**: `geocode()`, `reverse_geocode()`, `validate_address()`
  - **Places**: `search_places()`, `search_nearby()`, `get_place_photo()`
  - **Street View**: `streetview_metadata()`, `streetview_image()`, `streetview_panorama()` (auto-stitches 360° from multiple frames), `streetview_html()`
  - **AI Analysis**: `interpret_image()` (Gemini vision for object inventory), `label_streetview()` (bounding box detection), `segment_image()` / `segment_streetview()` (SegFormer pixel-level semantic segmentation)
  - **Elevation**: `get_elevation()`, `get_elevations()`, `get_elevation_along_path()`
  - **Environment**: `get_air_quality()`, `get_solar_insights()`, `get_timezone()`
  - **Maps & Roads**: `get_static_map()`, `snap_to_roads()`, `nearest_roads()`
- Requires `MAPS_PLATFORM_API_KEY` in `.env` with desired APIs enabled
- Available as `gm` in the MCP REPL namespace

### New: USFS EDW Library (`geeViz.edwLib`)

- **New module: `geeViz.edwLib`** — USFS Enterprise Data Warehouse REST API client, moved from `mcp/edw.py` to root package for direct use in scripts/notebooks
  - `search_services()`, `get_service_info()`, `get_layer_info()`, `query_features()`
  - Keyword aliases (e.g. "riparian" finds stream/watershed services)
  - Available as `edw` in the MCP REPL namespace

### MCP Server Consolidation (38 → 27 tools)

- **Consolidated tool groups** to reduce tool count and simplify the API:
  - `view_map` + `get_map_layers` + `clear_map` → **`map_control(action=...)`**
  - `export_to_asset` + `export_to_drive` + `export_to_cloud_storage` → **`export_image(destination=...)`**
  - `delete_asset` + `copy_asset` + `move_asset` + `create_folder` + `update_acl` → **`manage_asset(action=...)`**
  - `get_example` + `list_examples` → **`examples(action=...)`**
  - `get_version_info` + `get_namespace` + `get_project_info` → **`env_info(action=...)`**
  - `search_edw` + `get_edw_service_info` + `query_edw_features` → **`edw_query(action=...)`**
- **New MCP tools**: `get_streetview`, `search_places`, `geocode` (now uses Google Geocoding API with Nominatim fallback)
- **Tool annotations**: All 27 tools have `ToolAnnotations` (readOnlyHint, destructiveHint, openWorldHint) for client auto-approval
- `geocode` tool now uses Google Geocoding API for accurate street address resolution, with OSM Nominatim as fallback

### Report Improvements

- **`chart_types` parameter** on `add_section()` — accepts a list of chart types per section (e.g. `["sankey", "line+markers"]`). Replaces the old `sankey=True` + `sankey_only` pattern
- **Snake-case API**: `addSection` → `add_section`, `generateTable` → `generate_table`, `generateChart` → `generate_chart`
- `line_width` and `marker_size` parameters on `chart_time_series()` and `summarize_and_chart()`

### Thumbnail & Chart Fixes

- **Inset map colors** match geometry outline/fill colors (no longer hardcoded red)
- **Legend swatch** correctly renders fill color opacity (RRGGBBAA hex alpha)
- **Scalebar/north arrow** show without basemap in `generate_thumbs()`
- **Donut chart margins** tightened
- **Projected geometry basemap fix** — `_get_bounds_4326` transforms to EPSG:4326 before fetching tiles
- `simple_buffer()` added to `getSummaryAreasLib` — lightweight metric square buffer in EPSG:3857

### Documentation

- **5 new RST docs**: `geeViz.edwLib`, `geeViz.googleMapsLib`, `geeViz.outputLib.charts`, `geeViz.outputLib.thumbs`, `geeViz.outputLib.reports`
- Updated `modules.rst` with all new modules
- Updated MCP server RST with current 27 tools
- **New example notebooks**: `report_generation_examples.ipynb` (6 report scenarios), `mcp_with_gemini_tutorial.ipynb` (MCP + Gemini agent loop)

## March 23, 2026

### New: Output Library Reorganization & New Features (`geeViz.outputLib`)

- **Moved `geeViz.chartingLib` to `geeViz.outputLib.charts`.** The old `geeViz.chartingLib` import path continues to work for backward compatibility, but new code should use `from geeViz.outputLib import charts as cl`.
- **New module: `geeViz.outputLib.thumbs`** — thumbnail, GIF, filmstrip, and map+chart generation with basemaps, legends, scalebars, and inset maps. Available as `tl` in the MCP REPL namespace.
- **New module: `geeViz.outputLib.reports`** — automated report generation with parallel EE data fetching, charts, tables, thumbnails, GIFs, and LLM narratives. Available as `rl` in the MCP REPL namespace.
- **New chart types in `summarize_and_chart`:** `"donut"` (thematic pie/donut chart) and `"scatter"` (scatter plot with optional thematic coloring via `thematic_band_name`).
- **New function: `generate_map_chart()`** in `geeViz.outputLib.thumbs` — produces a combined map thumbnail + chart (bar/donut/scatter for `ee.Image`, delegates to GIF for `ee.ImageCollection`).
- **Gamma support in `auto_viz` continuous stretch** — new `gamma` parameter (default 1.6) for gamma correction when auto-detecting continuous visualization parameters.

## March 12, 2026

### New Features

### New: Summary Areas Library (`geeViz.getSummaryAreasLib`)

- **New module: `geeViz.getSummaryAreasLib`**
  15 functions returning filtered `ee.FeatureCollection` objects for common study and summary areas. Every function accepts an `area` parameter (`ee.Geometry`, `ee.Feature`, or `ee.FeatureCollection`) and returns spatially filtered results.
    - **Admin boundaries:** `getAdminBoundaries(area, level=0|1|2|3|4)` — unified function supporting countries (0), states (1), counties (2), sub-districts (3), localities (4). Sources: geoBoundaries v6 (default, official), FAO GAUL 2015, FAO GAUL 2024, FieldMaps humanitarian. Companion `getAdminNameProperty(level, source)` returns the correct name column for any source.
    - **US-specific:** `getUSStates()`, `getUSCounties()` (with `state_fips`/`state_abbr` filters), `getUSUrbanAreas()`, `getUSCensusBlocks()`, `getUSBlockGroups()`, `getUSCensusTracts()`
    - **USFS units:** `getUSFSForests()`, `getUSFSDistricts()` (with `forest_name`/`region` filters), `getUSFSRegions()`
    - **Infrastructure:** `getRoads()`, `getBuildings()` (VIDA Combined, Microsoft, or Google Open Buildings sources)
    - **Protected areas:** `getProtectedAreas()` (with `iucn_cat`/`desig_type` filters)
    - **MCP integration:** Available as `sal` in the MCP REPL namespace; discoverable via `get_api_reference` and `search_functions`
    - **Example notebook:** `getSummaryAreasExampleNotebook.ipynb` demonstrates all 15 functions with map visualization, area charting, and inline chartingLib charts

### New: Multi-Feature Time Series Charting (`chartingLib`)

- **Per-feature time series subplots:** `summarize_and_chart()` now supports passing `feature_label` with an `ee.ImageCollection` and a multi-feature `ee.FeatureCollection`. Produces one time series subplot per feature using a single `reduceRegions` call on the stacked image (efficient — one EE call regardless of feature count).
    - Returns `(dict, Figure)` where `dict` is `{feature_name: DataFrame}` with per-feature time series data
    - Works for both thematic data (frequencyHistogram) and continuous data (mean/median)
    - New functions: `chart_multi_feature_timeseries()`, `_pivot_multi_feature_timeseries()`
    - For `ee.Image` + `feature_label`, the existing grouped bar chart behavior is unchanged

### Bug Fixes

#### `chartingLib` Fixes

- **`frequencyHistogram` + `reduceRegions` on multi-band images:** Fixed `Reducer.setOutputs: Need 1 output names` error when using `frequencyHistogram` with stacked (multi-band) images. `setOutputs()` is now only called for single-band images; for multi-band images, EE auto-names outputs by band name.
- **Feature property leakage in grouped bar charts:** Fixed a bug where numeric feature properties (e.g. `ALAND`, `AWATER` from census tracts) were included as chart columns alongside image band values. The fallback column detection now prefers columns matching image band names before falling back to all numeric columns.

---

# geeViz 2026.3.2 Release Notes

## March 5, 2026

### New Features
### New: Inline Zonal Summary & Charting Library (`geeViz.chartingLib`)

- **New module: `geeViz.chartingLib`**
  A Python pipeline for running zonal statistics on `ee.Image` / `ee.ImageCollection` objects and producing Plotly charts directly in notebooks. Mirrors the logic from the geeView JS frontend area-charting module.
    - **Auto-detection:** Automatically detects thematic vs. continuous data from `class_values`, `class_names`, `class_palette` image properties.
    - **Chart types:** Time series (line/stacked), bar, and Sankey transition diagrams.
    - **Area formats:** Percentage, Hectares, Acres, or raw Pixels.
    - **Sankey charts** return both a source-target-value table and a transition matrix (from-class × to-class).
    - **Convenience function:** `summarize_and_chart()` orchestrates zonal stats and charting in one call.
    - **Lower-level API:** `get_obj_info()`, `zonal_stats()`, `chart_time_series()`, `chart_bar()`, `chart_sankey()`, `prepare_sankey_data()` for full control.
    - **Color ramp interpolation:** Palette colors are interpolated across all bars when fewer colors than classes are provided.
    - **`palette` parameter:** Matches the map-based `palette` convention for specifying custom colors.

### Bug Fixes

#### `chartingLib` Fixes

- **`.toBands()` prefix handling:** Fixed a bug in `prepare_for_reduction()` where non-mosaic ImageCollections (collections with fewer images than x-axis labels) failed to rename bands correctly. `.toBands()` prefixes each band with `system:index_`, which for real collections produces non-numeric prefixes like `LC09_038029_20230613_`. The cleanup code assumed numeric prefixes (`0_`, `1_`). Now pre-computes expected band names (`label----band`) and renames directly.
- **`copyProperties` in mosaic branch:** Added `.copyProperties(filtered.first())` to the mosaic path so that image properties (e.g. `class_values`, `class_names`, `class_palette`) are preserved through the mosaic operation. Mirrors the JavaScript area-charting implementation.
- **Sankey chart transition periods:** Fixed `p2 = transition_periods[i]` → `transition_periods[i + 1]` in the Sankey data preparation. The copy-paste error caused each period to be compared to itself rather than the next period, producing empty/incorrect transition diagrams.

#### Local Server Port Collision

- **`geeViz.geeView`**: Fixed a bug where the local HTTP server could be running on the correct port but serving files from a different directory (e.g. a previous project or working directory). The old code only checked `isPortActive(port)` and assumed the existing server was correct. Now `_ensure_server(port)` tracks the server's PID and root directory in a temp-file state (`~/.geeViz_server_{port}.json`), detects mismatched directories, and automatically kills and restarts the server when needed.
- **`geeViz.foliumView`**: Updated to use the same `_ensure_server()` helper for consistent server management.

### MCP Server Enhancements

- **Tool consolidation (33 → 30 tools):** Merged and renamed tools to reduce agent confusion:
    - `save_script` + `save_notebook` → **`save_session`** — single tool with `format="py"` or `format="ipynb"` parameter.
    - `list_functions` merged into **`search_functions`** — accepts optional `query` and/or `module` params. `module` only = list all functions in that module (old `list_functions`), `query` only = search all modules, both = search within a specific module.
    - `get_collection_info` merged into **`inspect_asset`** — new optional `start_date`, `end_date`, and `region_var` params. For ImageCollections, returns `image_count`, `first_date`, `last_date`, and per-band details.
    - `get_dataset_info` renamed to **`get_catalog_info`** — clarifies distinction from `inspect_asset` (live EE metadata vs. STAC catalog documentation).
- **New MCP tool: `extract_and_chart`** (replaces `zonal_summary`)
  Wraps `chartingLib.summarize_and_chart` for AI agents — returns both a structured `summary` (JSON records) and `chart_html` (interactive Plotly HTML). Auto-detects thematic vs. continuous data, supports bar, time series, Sankey, and grouped bar charts.
- **`run_code` improvements:**
    - Now `async` with progress heartbeats every ~10 seconds to keep MCP client connections alive during long-running computations.
    - Static analysis warnings: detects `.getInfo()` inside loops and `.getInfo()` on collections without `.limit()` before execution.
    - Improved timeout messages with actionable hints.
    - Properly restores `sys.stdout`/`sys.stderr` after timeout to prevent stream capture leaks.
- **`chartingLib` added to introspectable modules:** `get_api_reference` and `search_functions` now support the `chartingLib` module.
- **`run_code` subprocess:** Server process is now launched with a list argument (`subprocess.Popen(list)`) instead of `shell=True` for improved safety and reliability.

### Documentation Updates

- **`geeViz.chartingLib`** added to Sphinx API reference (`modules.rst`), module overview (`overview.rst`), and homepage feature list (`index.rst`).
- **MCP server docs (`mcp_server.rst`):** Replaced verbose inline tool reference with a link to the auto-generated API docs at `geeViz.mcp.server`. Added "Why MCP?" comparison table showing 22 common GEE tasks and how the MCP tools compare to a vanilla coding agent.
- **MCP tool count updated** to 30 across all docs, agent instructions, README, and module docstrings.
- **Agent instructions (`agent-instructions.md`, `copilot-instructions.md`):** Added Rule 7 (never write manual `reduceRegion` — use `extract_and_chart` or `chartingLib.summarize_and_chart`). Fixed chartingLib example pattern to return structured JSON + HTML instead of `fig.show()`/`print(df)` which are useless to agents. Updated tool list and descriptions for consolidated tools.
- **`README.md`:** Added `chartingLib` to Key Features and MCP tools table. Updated tool count and descriptions.
- **`release-notes.md`:** Added this release entry.

### Example Notebook Updates

- **`examples/areaChart_examples.ipynb`:** Now demonstrates both map-based (`canAreaChart`) and inline (`chartingLib`) approaches side-by-side for every example, including NLCD mode, MTBS Burn Severity, LCMS multi-band, composites time series, and version comparison with Sankey.

### Build & Packaging

- **`setup.py`:** Added `plotly` and `mcp` to `install_requires`. Added `mcp/*.py` and `mcp/*.md` to `package_data`. Centralized version string management across all `__init__.py` files. Added `mcp` and `stac` keywords.
- **`LICENSE`:** Updated copyright year to 2026.

---

# geeViz 2026.3.1 Release Notes

## March 1, 2026

### Major Update: MCP Server Integration

- **New: MCP (Model Context Protocol) server package**  
  Introduced `geeViz.mcp`, a robust, modular backend server for advanced Earth Engine workflows. The MCP server exposes 33 execution and introspection tools via an HTTP/REPL interface, enabling:
    - Interactive code execution in a persistent Python REPL.
    - Introspection and browsing of live GEE assets (images, collections, tables, folders).
    - Dynamic querying of Earth Engine API signatures and assets.
    - Bulk asset management: copy, move, delete, export, upload, and inspect.
    - Visualization endpoints: generate satellite thumbnails (PNG/GIF), region previews, time series charts, and more for faster AI-assisted exploration.
    - Enhanced error handling and unified tool endpoints.
    - Easy integration with Python, LLMs, or browser-based/UIs for rapid interactive development.

  The MCP server enables powerful, scriptable workflows and is usable both as a standalone server and a module. See `geeViz/mcp/README.md` for setup and tool documentation.


---
# geeViz 2025.10.2 Release Notes

## October 14, 2025


### Bug fixes

- `geeViz.cloudStorageManager` project_id in `geeViz.geeView` missing. Updated to use the `ee.data._get_state()` method.

---
# geeViz 2025.10.1 Release Notes

## October 14, 2025


### Bug fixes

- `geeViz.geeView.rubustInitializer` auto auth bug fix. Integrated new `ee.data._get_state()` state management method for getting the current project.

---
# geeViz 2025.4.3 Release Notes

## April 18, 2025

### New Features

- **Additional Pydocs** - Added/updated pydocs throughout the package.

---

# geeViz 2025.4.3 Release Notes

## April 17, 2025

### Bug fixes

- `geeViz.geeView.simpleSetProject` bug fix.It would not create the credential directory if it did not already exist. Not it creates it.

---

# geeViz 2025.4.2 Release Notes

## April 17, 2025

### New Features

- **`assetManagerLib.ingestFromGCSImagesAsBands()`** - New function for ingesting multiple images as bands of a single Earth Engine image asset. Takes a list of dictionaries, with each dictionary containing a key/value for the 'gcsURI' of the input image, and optional keys/values for 'pyramidingPolicy', 'noDataValue', and 'bandName'.
- **`assetManagerLib.uploadToGEEAssetImagesAsBands()`** - New wrapper function for uploading multiple images to gcloud and manifesting them as bands of a single Earth Engine image asset. Takes a dictionary in which keys are file paths to each image, and values are dictionaries with keys/values for 'pyramidingPolicy', 'noDataValue', and 'bandName'.
- **`assetManagerLib.uploadTifToGCS()`** - New function for uploading individual tifs to gcloud. Uses `gcloud storage` command instead of `gsutil`.
- **`assetManagerLib.create_image_collection()`** - This function now takes an optional dictionary as a parameter that defines properties to set for the image collection.

- **`examples.LCMS_Levels_Viewer_Notebook` updates** - In preparation for the v2024.10 release of LCMS, the new levels that will be published are now supported and better-documented in the notebook.

---

# geeViz 2025.4.1 Release Notes

## April 16, 2025

### New Features

- **geeView area charting chartType setting** - Can now set the `chartType` (`vizParams["areaChartParams"]["chartType"]`) to "line", "bar", "stacked-line", and "stacked-bar". This is only used for `ee.ImageCollection` objects. For `ee.Image` objects, the chartType is always "bar". See pydoc for `Map.addLayer`, `Map.addTimeLapse`, and `Map.addAreaChartLayer` for details.

### Bug fixes

- `geeViz.geeView.robustInitializer()` bug fix. Method was broken by some updates to the GEE API returning a number for a project ID. This is now fixed. The new `robustIntializer()` is far simpler than the prior versions, so it will not handle as many scenarios as before. The overall stability should be improved though.

---

# geeViz 2025.3.6 Release Notes

## March 31, 2025

### Bug fixes

- `geeViz.geeView` `Map.view()` bug fix for Google Colab. Updated to handle the new Google Colab proxy syntax. The old syntax should work still should they switch back in the future.

---

# geeViz 2025.3.5 Release Notes

## March 31, 2025

### New Features

- **New `examples.LANDTRENDRVizNotebook.ipynb`** - Adapted the `examples.LANDTRENDRViz.py` script to a notebook format. Use this to learn how to take exported LandTrendr outputs and visualize them and use them for change detection.

- **New `examples.Aboveground_Biomass_Viewer_Notebook.ipynb`** - Shows how the visualize and summarize the ESA CCI Global Forest Above Ground Biomass dataset using `geeViz`.

---

# geeViz 2025.3.4 Release Notes

## March 21, 2025

### Bug fixes

- `geeViz.geeView` auto-authentication/initialization create directory bug fix. In the past, this module would always try to create a `.config` directory. Not it only does this if it is using the standard refresh token auth method.

- `examples.LANDTRENDRWrapperNotebook` study area bug fix. The `studyArea` was called on before it was declared in the first example. This was removed.

---

# geeViz 2025.3.3 Release Notes

## March 17, 2025

### New Features

- `getImagesLib.simpeWaterMask` `elevationImagePath` `ee.Image | ee.ImageCollection` support - You can now provide an `ee.Image` or `ee.ImageCollection` type input for the `elevationImagePath` parameter. Previously, this had to be a string. Since some elevation assets are `ee.ImageCollections` supporting additional types was needed.

---

# geeViz 2025.3.2 Release Notes

## March 5, 2025

### New Features

- **`getImagesLib.superSimpleGetS2` `studyArea` Optional** - You no longer have to provide a studyArea for the `getImagesLib.superSimpleGetS2` method. This allows for global, map extent focused applications to use this method. When using this method, only the `.filterDate` method will render an output, so `startJulian` and `endJulian` are ignored. Ideally the `startDate` and `endDate` will suffice.

- **`examples.LANDTRENDRWrapperNotebook.ipynb` Improved Markdown** - Improved the markdown for the `examples.LANDTRENDRWrapperNotebook.ipynb` for easier understanding of what is going on.

- **`examples.timeLapseExample.py` Updates** - Updated the assets and visualization methods in `examples.timeLapseExample.py`

---

# geeViz 2025.3.1 Release Notes

## March 3, 2025

### Bug fixes

- `geeViz layer indexing` simplification. Layer IDs are always the name with an index only appended if a layer with the same name was already added.

---

# geeViz 2025.1.6 Release Notes

## January 23, 2025

### Bug fixes

- `phEEnoViz` module bug fix with colormap causing method to fail. See `examples.phEEnoVizWrapper.py` for a working example of how to use this powerful tool.

- `Map.turnOnAutoAreaCharting` bug fix. Occasionally the tool would not activate when this method was called. This method has now been moved to a setTimeout callback, so it should activate more consistently.

---

# geeViz 2025.1.5 Release Notes

## January 23, 2025

### New Features

- **geeviz.org logo integration** - Updated geeViz branding logo

---

# geeViz 2025.1.4 Release Notes

## January 15, 2025

### New Features

- **geeviz.org migration** - Migrated documentation from https://gee-community.github.io/geeViz/build/html/index.html to the geeviz.org domain

---

# geeViz 2025.1.3 Release Notes

## January 9, 2025

### Bug fixes

- `examples.LCMS_Levels_Viewer_Notebook` import of the `lcmsLevelLookup` script path didn't work in Colab. Not it's imported as part of the geeViz module.

---

# geeViz 2025.1.2 Release Notes

## January 9, 2025

### New Features

- **getImagesLib.getClimateWrapper Exporting** - You can now specify whether you'd like to export to Google Cloud Storage or an Earth Engine asset with the `getImagesLib.getClimateWrapper` function.

---

# geeViz 2025.1.1 Release Notes

## January 9, 2025

### New Features

- **LCMS Classification Levels Notebook** - A new example notebook showing how to crosswalk (remap) LCMS classes to various levels of thematic detail is now provided in `examples.LCMS_Levels_Viewer_Notebook`. This is intended to serve as a companion to a forthcoming LCMS manuscript.

---

# geeViz 2024.11.4 Release Notes

## November 26, 2024

### Bug fixes

- Follow-on bug fix - Area Charting Tools UI is not only visible if an area charting layer has been added to the map. Previously, the UI would show an older area charting UI if no area charting layers had been added the map.

---

# geeViz 2024.11.3 Release Notes

## November 25, 2024

### New Features

- **geeViz.geeView Enanced Image Area Charting** - geeViz.geeView aera charting for thematic images now tries to optimize the orientation of the bar chart based on the length of the class labels. Any chart with long class label lengths will be a horizontal bar chart. Short class labels will remain a vertical bar chart as it has always been. Also, the Plotly `autoMargin` functionality is now used for these charts.

### Bug fixes

- Area Charting Tools UI is not only visible if an area charting layer has been added to the map. Previously, the UI would show an older area charting UI if no area charting layers had been added the map.

---

# geeViz 2024.11.2 Release Notes

## November 11, 2024

### New Features

- **geeViz.geeView Enanced Error Handling** - geeViz.geeView no longer falls back on default credentials if loading fails. The error messaging has been improved to help users navigate likely causes of loading failures so they can continue to use the same credentials on the Python and javaScript side (using a temporary access token) of geeViz.geeView.

### Bug fixes

- `examples.CCDCVizNotebook` endYear bug fix. The endYear was set to 2024, but needed set to 2022 for the first few code blocks.

---

# geeViz 2024.11.1 Release Notes

## November 8, 2024

### New Features

- **CCDC Feathering Documentation** - The ability to combine two CCDC raw array `ee.Image` outputs for prediction and change detection has been streamlined and included in examples `examples.CCDCVizNotebook` and `examples.CCDCViz`, along with improved Pydocs.

- **Annual NLCD Example Notebook** - New notebook for Annual NLCD has been included in `examples.Annual_NLCD_Viewer_Notebook`. This notebook walks through how to visualize, summarize, and explore Annua NLCD products.

---

# geeViz 2024.10.1 Release Notes

## October 25, 2024

### New Features

- **geeView UI Layout Enhancements** - UI has had minor enhancements to improve use of space and alignment.

- **upload_to_gcs overwrite setting** - `assetManagerLib.upload_to_gcs` `overwite` parameter. By default, it is now set to `False`. This can be a breaking change since before it was unset, leaving it to essentially be `overwrite = True`.

- **cloudStorageManager new functions** - `cloudStorageManager.list_files`, `cloudStorageManager.bucket_exists`, and `cloudStorageManager.create_bucket` functions to facilitate various cloud storage tasks.

- **geeView query yLabel setting** - Can now set the `yLabel` (`vizParams["queryParams"]["yLabel"]`) to label the y axis of a query chart. See pydoc for `Map.addLayer` and `Map.addTimeLapse` for details.

- **geeView minZoomSpecifiedScale** - Can now set min zoom level to start changing zonal stats reduction scale changes (`vizParams["areaChartParams"]["minZoomSpecifiedScale"]`). This is useful to avoid memory errors, but ideally, can be set to a lower zoom level if possible. See pydoc for `Map.addLayer` and `Map.addTimeLapse` for details.

---

# geeViz 2024.9.3 Release Notes

## September 20, 2024

### New Features

- **Doc updates** - Continued work improving Documentation website. Numerous function-wise examples added to the code.

- **GEE Palettes Integration** - Converted Gena's EE Palettes json to a Python script/module. Use the module as `import geeViz.geePalettes as palettes`

### Bug fixes

- `Map.addLayer` and `Map.addTimeLapse` functions now create a copy of the `viz` param dictionary. If you passed a dictionary, and then reused that in another layer call, the `layerType` key was then populated and wouldn't be updated, this resulting in an object type error. By creating a copy, the dictionary isn't changed outside the function.

---

# geeViz 2024.9.2 Release Notes

## September 18, 2024

### New Features

- **Doc updates** - Continued work improving Documentation website.

- **Simple Sentinel-2** - `getImagesLib.superSimpleGetS2` is a super lightweight function to get analysis-ready Sentinel-2 data integrating the cloudScore+ algorithm. This may be a better option than existing functions that support out-dated legacy methods that are no longer needed since cloudScore+ works so well.

---

# geeViz 2024.9.1 Release Notes

## September 6, 2024

### New Features

- **Doc updates** - Continued work improving Documentation website.

- **MapBiomas Example Rework** - The MapBiomas example script and notebook now integrate a full mosaic of all study areas and the ability to collapse to lower levels of the classification hiearchy.

---

# geeViz 2024.8.3 Release Notes

## August 28, 2024

### New Features

- **Doc updates** - Continued work improving Documentation website - logo bug fix..

---

# geeViz 2024.8.2 Release Notes

## August 28, 2024

### New Features

- **Doc updates** - Continued work improving Documentation website.

- **New and Updated Example Notebooks** - Global Landcover notebook added and updates to MapBiomas example notebook and script.

---

# geeViz 2024.8.1 Release Notes

## August 23, 2024

### New Features

- **Doc updates** - Continued work improving Documentation website. Notably integrating notebook examples into doc website.

### Bug fixes

- Function parameter reordering bug fix for `getImagesLib.getS2`

---

# geeViz 2024.7.1 Release Notes

## July 1, 2024

### New Features

- **CloudScore+ cs_cdf band support** - You can now utilize the `"cs_cdf"` band from the cloudScore+ algorithm in any of the Sentinel-2 image prep functions in the `getImagesLib` (`getS2`, `getProcessedSentinel2Scenes`, `getProcessedLandsatAndSentinel2Scenes`, `getSentinel2Wrapper`, `getLandsatAndSentinel2HybridWrapper`) by specifying `cloudScorePlusScore = "cs_cdf"`.

- **LayerType optimizing** - The specification of the `layerType` insize the visualization pareters in a `Map.addLayer` function is now largely unnecessary since an efficient object type method has been added.

### Bug fixes

- Area charting add layer bug fix for adding area chart layers without delcared object type.

---

# geeViz 2024.5.3 Release Notes

## May 15, 2024

### New Features

- **Larger Area Charts for Downloading** - Area charts no automatically scale by 2x for downloading

- **Sankey Charts Filtering** - Any class less than a specified percentage (`sankeyMinPercentage` - default : `0.5%`) won't be shown in the sankey chart. This helps clean up largely meaningless transitions from being shown.

- **Composite uploading support** - `assetManagerLib.uploadToGEEImageAsset` now supports composite uploading using the `"GSUtil:parallel_composite_upload_threshold` setting.

### Bug fixes

- Sentinel-2 QA bands being set to null instead of 0 since ~Feb 2024 bug fixed. QA bands are no longer required to have values for a pixel to be valid.

---

# geeViz 2024.5.2 Release Notes

## May 1, 2024

### Bug fixes

- Google Colab bug fix - earthengine-api changed `ee.oauth._in_colab_shell()` to `ee.oauth.in_colab_shell()`. Backward compatability supported for older function name.

---

# geeViz 2024.5.1 Release Notes

## May 1, 2024

### Bug fixes

- Area charting bug fixes and time lapse uneven dates slider bug fix.

---

# geeViz 2024.4.1 Release Notes

## April 4, 2024

### New Features

- **Area Charting Example Notebook** - There is now an area chart example notebook that walks through many examples of the available methods for charting zonal stats of ee images and imageCollections.

### Bug fixes

- Area charting bug fixes for various data types including thematic images.

---

# geeViz 2024.3.1 Release Notes

## March 22, 2024

### Bug fixes

- You can now use `Map.addLayer` or `Map.addTimeLapse` with an image collection where `"canAreaChart" : True` and `"reducer : ee.Reducer.frequencyHistogram()` but no `bandName_class_values`, `bandName_class_names`, `bandName_class_palette` are provided. Previously, this would not work.

- Fixed bug where `areaChartParams` `reducer` was not being handled properly for `Map.addTimeLapse` calls.

---

# geeViz 2024.3.1 Release Notes

## March 21, 2024

### New Features

- **Documentation for geeViz** - We are working on including docstrings and corresponding documentation. The site is located here: <https://gee-community.github.io/geeViz/build/html/index.html>

- **Map Layer area charting option** - Can now include any map layer for area summarizing using the `"canAreaChart" : True` inside the `viz` parameters dictionary. The `lcmsViewerExample.py` and new `mapBiomasViewerExample.py` include the area charting functionality.

- **Map Biomas Example** - There is an example of how to visualize and explore the Map Biomas land use / land cover datasets provided in `mapBiomasViewerExample.py`.

- **Linearly Interpolated Color Ramp** - A function to linearly interpolate a set of hex colors given a starting set of colors, and min and max values (`geeview.get_poly_gradient_ct`). This is useful for charting values.

### Bug fixes

- When querying layers, if `"autoViz" :True` or a `queryDict` is provided, but there is a queried value that is returned not found in that dictionary, the value will be shown instead. Previously, this would result in an error.

---

# geeViz 2024.2.3 Release Notes

## February 8, 2024

### New Features

- **Map Layer Drag Reordering Deactivation Option** - Can now deactivate layer reordering using `Map.setCanReorderLayers(False)`.

### Bug fixes

- Layer reordering with > 10 layers bug fixed. Sorting > 10 would sort 1,10,11,2,3,....etc. `geeVector` layerType is now frozen and cannot be reordered. This is because Google Maps API doesn't treat vector layers the same as raster overlays.Support for reordering vectors on the map is not supported.

---

# geeViz 2024.2.2 Release Notes

## February 7, 2024

### New Features

- **Map Layer Drag Reordering** - Can now reorder non-timelapse map layers by clicking and dragging the layer up or down. This feature still can be buggy depending on the underlying layer type.

- **CCDC output smart join method** - The `batchFeatherCCDCImgs` will take two time series of CCDC coefficients (typically created using `predictCCDC`), and linearly weight which coefficients are being used across a user-specified transition period (`featherStartYr`,`featherEndYr`). This allows for a smooth way of splicing together two sets of CCDC outputs with a generous overlapping time period. An example script of how to use this will be provided in a future release once this function solidifies a bit.

---

# geeViz 2024.2.1 Release Notes

## February 7, 2024

### Bug fixes

- The reducer in `batchSimpleLTFit` was hard-coded to `.max` for reducing any multi-image inputs for a given band/index. This resulted in nulls or errors in overlapping areas if LandTrendr arrays were being mosaicked. There is now a parameter `mosaicReducer` that can be set to handle overlapping values as you see fit. For array formatted outputs, it has to be `ee.Reducer.firstNonNull()` or `ee.Reducer.lastNonNull()` (default) since GEE doesn't handle array reductions well for imageCollection reductions.

---

# geeViz 2024.1.1 Release Notes

## January 19, 2024

### New Features

- **Improved cloudStorage Support** - Can now manage cloudStorage assets with the `cloudStorageManagerLib.py` module.

- **Improved `exportToCloudStorageWrapper`** - The `exportToCloudStorageWrapper` now can overwrite running tasks or existing cloudStorage blobs if `overwrite = True` is specified. Additionally, support for TFrecords is not handled.

- **geemap integration** - We are starting to use the `geemap` package when possible. There is a new example script `geeViz_and_geemap.py` that we will be building on to illustrate using geemap with geeViz. The first example illustrates how you would take a shapefile, use `geemap` to convert it to an ee object, and the use that in a `geeViz` workflow.

### Bug fixes

- If `ee.Initialize(project='someProjectID')` is called on prior to importing geeViz, that project will automatically be used

---

# geeViz 2023.12.6 Release Notes

## December 21, 2023

### New Features

- **Easier Colab Availability** - Colab links are now provided in each notebook in the examples folder.

### Bug fixes

- 'addLayer' Viz params `reducer` bug fix. When a reducer within a `viz` dictionary is passed to the map with a `addLayer` call more than once, geeViz would try to serialize it again resulting in an error. It now accepts it and assumes it's already been serialized.

---

# geeViz 2023.12.5 Release Notes

## December 21, 2023

### Bug fixes

- Fixed bug when `ee.oauth.get_credentials_path()` folder didn't exist already and geeViz tried to store the selected project within it. The folder is now created if it does not exist. This is needed when `ee.Authenticate` does not automatically make the folder.

---

# geeViz 2023.12.4 Release Notes

## December 21, 2023

### Bug fixes

- Fixed bug where project was not read in if ee was initialized outside of geeViz. `setProject` is run when geeView is imported which sets the `project_id` to the project provided in `ee.Initialize` if it was provided.

---

# geeViz 2023.12.3 Release Notes

## December 21, 2023

### New Features

- **Enhanced project support** - More robust handling of projects for authentication, as well as geeViz viewer authentication. The same project you are using in Python is now used in `geeView`.

### Bug fixes

- `geeView` query of collections with over 5000 image\*bands values would not query. Reverted to older getRegion-based query method.

---

# geeViz 2023.12.2 Release Notes

## December 8, 2023

### New Features

- **Color name support** - Colors for `vizParams` `palette` and `classLegendDict` can now be provided as standard w3 color name strings.

- **simpleLTFit batchSimpleLTFit multBy support** - Better support for ingesting landTrendr array vertex outputs that are multiplied by 10000 using the `multBy` parameter in the `simpleLTFit` `batchSimpleLTFit` functions. E.g. if the fitted vertex values were multiplied by 10000, set `multBy = 0.0001`.

---

# geeViz 2023.12.1 Release Notes

## December 4, 2023

### New Features

- **Simplified simpleLANDTRENDR** - the `simpleLANDTRENDR` function has been reworked to be more streamlined, but still provide the same functionality. Steps it uses are now available as stand-alone functions. These include the following new functions: `runLANDTRENDR, multLT, LTLossGainExportPrep, and addLossGainToMap` and the following previously existing functions: `simpleLTFit and convertToLossGain`. The `LANDTRENDRViz.py`, `LANDTRENDRWrapper.py`, and `LANDTRENDRWrapperNotebook.ipynb` examples have all been updated to utilize these reworked functions.

- **setQueryPrecision for Charting** - The precision of query outputs is now handled better. It can be changed by using the `Map.setQueryPrecision` function. Any floating point number will be constrained by the maximum of `chartPrecision` or `chartDecimalProportion*len(someFloatingPointNumber)`. The default is `3` and `0.25` respectively. E.g. if the number is `0.12345`, `max[3,ceiling(len(0.12345)*0.25)] = 3`, so the final number would be `0.123`.

- **setQueryDateFormat for Charting** - The date format can be changed by using the `Map.setQueryDateFormat` function or `queryDateFormat` property within the viz params for a `Map.addLayer` or `Map.addTimeLapse` call. E.g. if you want to only show the year in a chart, you'd put `Map.setQueryDateFormat('YYYY')` or if you need hours and minutes, `Map.setQueryDateFormat('YYYY-MM-dd HH:mm')`

### Bug fixes

- ImageCollection query bug when some pixels were null, but there was a `queryDict` provided is now fixed

---

# geeViz 2023.10.1 Release Notes

## October 31, 2023

### New Features

- **cloudScore+ For Sentinel-2** - cloudScore+ is now available for cloud and cloud shadow masking for Sentinel-2. It is available for all Sentinel-2 functions/wrappers/examples.

- **mosiac time lapses** - if an input imageCollection for an `addTimeLapse` call has multiple images per date, you can now have them mosaicked on-the-fly by using `{'mosaic':True}` in the viz parameters.

- **Reducers for imageCollections in addLayer** - When adding an imageCollection with `Map.addLayer`, you can now specify the reducer that is used to reduce the imageCollection to a single image to show on the map. Use `{'reducer':ee.SomeReducer()}` in the viz params.

### Bug fixes

- Improved Y axis label overcrowding image query charting robustness

---

# geeViz 2023.9.1 Release Notes

## September 20, 2023

### New Features

- **queryDict Chart Y Tick Labels** - Charting any imageCollection from a `Map.addLayer` or `Map.addTimeLapse` call will automatically use the `queryDict` `viz` parameter (e.g. `Map.addLayer(someLayer,{"queryDict":{1:"Trees",2:"Grass",3:"Water"}},"SomeLayerName")`) to label the Y axis ticks with class names. If class names are too long, they will be shortened. The max character length and the max characters per line in a Y axis tick label can be changed using `Map.setYLabelMaxLength` and `Map.setYLabelBreakLength` respectively.

### Bug fixes

- Improved array and mixed array and traditional image query charting robustness

---

# geeViz 2023.8.7 Release Notes

## August 24, 2023

### New Features

- **extractPointValuesToDataFrame** - `gee2Pandas.extractPointValuesToDataFrame` function extract values as a Pandas data frame. Will handle images or imageCollections automatically.

### Bug fixes

- Minor bug fixes

---

# geeViz 2023.8.6 Release Notes

## August 23, 2023

### New Features

- **imageArrayPixelToDataFrame** - `gee2Pandas.imageArrayPixelToDataFrame` function to easily visualize image array values as a Pandas data frame.
- **new_interp_date** - `changeDetectionLib.new_interp_date` experimental function to interpolate dates. This method is likely no faster than the previous method (`changeDetectionLib.linearInterp`), but does extrapolate in a more expected manner.

### Bug fixes

- Minor bug fixes

---

# geeViz 2023.8.5 Release Notes

## August 17, 2023

### New Features

- **setZoom** - `setZoom` function to set the zoom level of the map within `geeView.Mapper` . This functionality is also avail
  able in the `centerObject` function where the zoom level can optionally be set.

- **Date Interpolation now optional for annualizing CCDC** - `annualizeCCDC` and `getTimeImageCollectionFromComposites` functions now can have the linear interpolation turned off. Turning interpolation off will speed up creating outputs, but will result in null values where any date image data are missing.

### Bug fixes

- Minor bug fixes

---

# geeViz 2023.8.4 Release Notes

## August 10, 2023

### Bug fixes

- Minor bug fixes

---

# geeViz 2023.8.3 Release Notes

## August 9, 2023

### Bug fixes

- Minor bug fixes

---

# geeViz 2023.8.2 Release Notes

## August 7, 2023

### New Features

- **robust_featureCollection_to_df** - `robust_featureCollection_to_df` in the `gee2Pandas` module will handle large featureCollection conversion to a Pandas dataframe.

### Bug fixes

- `create_asset` will now handle nested folder creation with `recursive = True`.

---

# geeViz 2023.8.1 Release Notes

## August 3, 2023

### New Features

- **verbose parameter** - `getImagesLib` Landsat and Sentinel 2 functions now can be less verbose when run. This helps clean up the console. By defult, `verbose = False`.

### Bug fixes

- `assetManagerLib` has improved error handling when various operations cannot be performed - likely due to permissions errors.

---

# geeViz 2023.7.5 Release Notes

## July 28, 2023

### New Features

- **geeView Vertex AI Workbench lab Support** - `geeView` can now be used in Vertex AI notebooks. This support may present authentication bugs depending on how you are authenticating to GEE. You must provide the URL from which the lab is being run as the variable `proxy_url`. This can be set as `MapObject.proxy_url = https://code-dot-region.notebooks.googleusercontent.com/`. If it is not provided before a `.view()` call is made, the user will be prompted to enter it. This attribute will stick with the Map object for the duration of its existence.

---

# geeViz 2023.7.4 Release Notes

## July 24, 2023

### New Features

- **exportToAssetWrapper overwrite support in wrappers** - `getLandsatWrapper`, `getSentinel2Wrapper`, and `getLandsatAndSentinel2HybridWrapper` can now be run with `overwrite` set to `True` or `False`. It will check to see if the asset either exists or is currently being exported. If set to `True` it will stop the export or delete the existing asset and restart it. If set to `False`, it will not start the export.

---

# geeViz 2023.7.3 Release Notes

## July 24, 2023

### New Features

- **exportToAssetWrapper overwrite support** - `exportToAssetWrapper` can now be run with `overwrite` set to `True` or `False`. It will check to see if the asset either exists or is currently being exported. If set to `True` it will stop the export or delete the existing asset and restart it. If set to `False`, it will not start the export.

---

# geeViz 2023.7.2 Release Notes

## July 19, 2023

### New Features

- **geeView Colab Support** - `geeView` can now be used in Google Colab notebooks. This support may present authentication bugs depending on how you are authenticating to GEE.

---

# geeViz 2023.7.1 Release Notes

## July 14, 2023

### New Features

- **More robust authentication and initialization** - There are many inconsistencies being introduced for authenticating and initializing to GEE. A new function (`geeViz.geeView.robustInitializer`) attempts to handle some of these scenarios. It is not solid though and if you know your particular environment setup, it is best to authenticate and initialize before importing geeViz. There is also difficulty with authenticating on the javaScript client for geeView for some GEE accounts. If the javaScript instance fails to initialize, it will fall back on an existing auth proxy. Since this uses an account different from your own, it may result in errors in accessing assets for viewing in geeView. This can be solved by sharing assets publically.

### Bug fixes

- `changeDetectionLib.getTimeImageCollectionFromComposites` has been updated to fill in a blank image for any missing years and allow a year range to be specified to allow for interpolation and extrapolation. The unused parameters of `startJulian` and `endJulian` are no longer used.

---

# geeViz 2023.6.1 Release Notes

## June 13, 2023

### New Features

- **Folium based simple GEE object viewer** - A Folium-based GEE object viewer is now available (`foliumView.py`). The syntax is very similar to geeView. It tends to load faster, but be quite buggy with layer ordering, and lacks the ability to query values of layers. Examples are provided to help use it (`examples\foliumViewer.ipynb`,`examples\geeViewVSFoliumViewerExampleNotebook.ipynb`)

- **GEE2Pandas data science helper module** - A new module geared toward going between traditional data formats (csv, Excel, dbf, json, etc) and GEE (`gee2Pandas.py`). Functions are provided to go from a Pandas dataframe to GEE featureCollection and back. An example is provided (`examples\gee2PandasExample.ipynb`)

### Bug fixes

- geeView layer names with odd characters are now accepted (`e.g. / \ `)

---

# geeViz 2023.4.1 Release Notes

## April 11, 2023

### New Features

- **Default Query Output Location Change** - Query outputs are not placed in the side pane where the legend is located.

  - To back to using the default on-map infoWindow use: `Map.setQueryToInfoWindow()`

- **Improved Upload To Asset Capabilities** - Can now upload tifs to gee assets more easily and handle setting a number of paramters (`assetManagerLib.uploadToGEEImageAsset`) and (`assetManagerLib.ingestImageFromGCS`)

### Bug fixes

- All MODIS collections have been updated to newer 061 collections
- Query box size now reflects the chosen scale

---

# geeViz 2023.3.1 Release Notes

## March 22, 2023

### New Features

- **Query (inspector) parameters setting** - Can now set the click query projection (crs, scale and/or transform), and query box color parameters.
  - To set the query box color: `Map.setQueryBoxColor(hexColor)`
  - To set the query crs: `Map.setQueryCRS(crs)`
  - To set the query transform: `Map.setQueryTransform(transform)` (note: this will set the scale to null)
  - To set the query scale: `Map.setQueryScale(scale)` (note: this will set the transform to null)
- **LandTrendr Array Image Support** - Can now export the raw LandTrendr array image output for vertex values only as well as RMSE (`changeDetectionLib.rawLTToVertices`). Functions to annualize vertex-only array images are now available too (`changeDetectionLib.simpleLTFit` with `arrayMode = True`. See the LANDTRENDRWrapper example script for a detailed example.
- **Improved `Map.addLayer` error handling** - Any ee object added using a `Map.addLayer` call that fails to load will show an error and not load onto the map rather than stopping the entire map from loading.

### Bug fixes

- Landsat and Sentinel 2 resampling was set for all bands, including the qa bits. This resulted in speckling around the edges of cloud, cloud shadow, and snow masks. Now, the resampling method remains nearest neighbor for any qa bit band for both Landsat and Sentinel 2. This bug does not exist for MODIS since all masking is performed on continuous bands or the underlying mask of the thermal data.

---

# geeViz 2023.1.3 Release Notes

## January 26, 2023

### New Features

- **Join Collections Using Different Field Names** - The `joinFeatureCollections` and `joinCollections` functions now optionally support different field names between the two collections. e.g. `joinFeatureCollections(primaryFC,secondaryFC,'primaryFieldName','secondaryFieldName')`

---

# geeViz 2023.1.2 Release Notes

## January 18, 2023

### New Features

- **Sentinel 1 Basic Processing** - Integration of Guido Lemoine's shared GEE adaptation of the Refined Lee speckle filter from [this script](https://code.earthengine.google.com/2ef38463ebaf5ae133a478f173fd0ab5) as coded in the SNAP 3.0 S1 Toolbox. This can be found in the `getS1` function in the `getImagesLib`.

---

# geeViz 2023.1.1 Release Notes

## January 17, 2023

### Bug fixes

- When loading very large/complicated outputs into geeView, it would often not load the first time. This bug has been fixed to the page properly loads even with very large/complicated EE objects. It can take a while to load the page however.

---

# geeViz 2022.7.2 Release Notes

## July 8, 2022

### New Features

- **geeView Service Account Options** - geeView can now utilize a service account key for authentication to GEE. For general guidance for setting up a service account, [see this](https://developers.google.com/earth-engine/guides/service_account). This service account must be white-listed using [this tool](https://signup.earthengine.google.com/#!/service_accounts). Be sure to download the json key to a local, unshared location. To have geeView use a service account key, specify the path to the json key file as the `serviceKeyPath` attribute of the Map object (e.g. `Map.serviceKeyPath = r"c:\someFolder\keyFile.json"`). This will cause geeView to use that file to gain access to GEE instead of using the default persistent refresh token. If it fails, geeView will then try to use the persistent credential method.

---

# geeViz 2022.7.1 Release Notes

## July 6, 2022

### New Features

- **geeView Token Options** - geeView now tries to utilize the default location GEE refresh token instead of a proxy. It cannot use private keys from service accounts. You can however specify a different location of the refresh token from the default (e.g. `Map.accessToken = r'C:\someOtherFolder\someOtherPersistentCredentials`).
  If geeView fails to find a refresh token, it will fall back to utilizing the default proxy location. If that fails, a message will appear. It is best to simply ensure there is a working refresh token available (most easily created using `earthengine authenticate` or `ee.Authenticate()`).

---

# geeViz 2022.6.1 Release Notes

## June 17, 2022

### New Features

- **Landsat 9 Integration** - Landsat 9 is now included for all Collection 2 Landsat functions.
- **Specify geeView port** - You can now specify which port to run geeView through by specifying it (e.g. `Map.port = 8000`).

---

# geeViz 2022.4.2 Release Notes

## April 15, 2022

### New Features

- **GFS Time Lapse Example** - A new example script illustrating how to visualize the GFS forecast model outputs.

### Bug fixes

- When running geeViz from inside certain IDEs (such as IDLE), the use of sys.executable to identify how to run the local web server would hit on the pythonw instead of python executable. If it finds a pythonw under the sys.executable variable, it now forces it to use the python (without a w).

---

# geeViz 2022.4.1 Release Notes

## April 1, 2022

### New Features

- **Improved LandTrendr decompression method.** - A new function called batchSimpleLTFit has been added to the changeDetectionLib to help provide a faster method for decompressing the LandTrendr stacked output format into a usable time series image collection with all relevant metrics from LandTrendr.

- **LANDTRENDRViz example script.** - A new example script that demonstrates how to visualize and post-process LandTrendr outputs.

- **Common projection info dictionary** - In order to help organize common projections, a common_projections dictionary is now provided in the getImagesLib module.

### Bug fixes

- Landsat Collection 2 Level 2 data often have null values in the thermal band. Past versions of geeViz forced all bands to have data (some earlier scenes would have missing data in some but not all bands). This would result in null values in all bands over any area the new Collection 2 surface temperature algorithm could not compute an output. In order to handle this, for Landsat data, all optical bands found in TM, ETM+, and OLI sensors (blue, green, red, nir, swir1, swir2) must have data now, thus allowing a null thermal value to carry through.
- Related to the bug fix above - The medoidMosaicMSD function would still result in a null output if any band had null values. In order to fix this, the min reducer was swapped with the qualityMosaic function and the sum of the squared differences is multiplied by -1 so the qualityMosaic function can function properly. This results in almost the identical result. As the sum of the squared differences approaches 0 for more than a single observation for a given pixel, this method can result in a slightly different pixel choice, but should not make any substantive differences in the final composite.
- Removed the layerType key from the vizParams found within the getImagesLib. If imageCollections were added to the map using addLayer or addTimeLapse, they would not render if using any of the vizParams (vizParamsFalse and vizParamsTrue) since the layer type was explicitly specified as geeImage. You can add the relevant property back into those dictionaries in order to speed up map rendering. Example scripts that make use of these vizParams dictionaries have been updated. e.g. getImagesLib.vizParamsFalse['layerType']= 'geeImage' or getImagesLib.vizParamsFalse['layerType']= 'geeImageCollection'

---

# geeViz 2022.2.1 Release Notes

## February 14, 2022

### New Features

- **LCMAP_and_LCMS_Viewer Script and Notebook.** - A new example viewer that displays two US-wide change mapping products - Land Change Monitoring, Assessment, and Projection (LCMAP) produced by USGS and the Landscape Change Monitoring System (LCMS) produced by USFS. Land cover, land use, and change outputs from each product suite are displayed for easy comparison. The notebook facilitates the comparison by bringing in each set of data from the data suites into separate viewers.

- **Task Tracking in Example Scripts** - While the taskManagerLib is not new, the task tracking functionality available within that module was added to the example scripts that export data.

### Bug fixes

- Fixed bug in pulling CCDC most recent loss and gain year out. It now behaves in a similar manner as the most recent loss and gain outputs.

---

# geeViz 2021.12.1 Release Notes

## December 27, 2021

### New Features

- **Time Lapse Charting** - Any time lapse that is visible will be charted if double-clicked using "Query Visible Map Layers" tool.
- **Landsat Collection 2 Support** - Landsat Collection 2 is now used by default for all getLandsat methods. Collection 1 is still available by specifying landsatCollectionVersion = 'C1'. Specify 'C2' (which is the default) if you would like to use Collection 2.

---

# geeViz 2021.11.1 Release Notes

## November 19, 2021

### New Features

- None

### Bug fixes

- Fixed endDate for all filterDate calls. Previously, it had been assumed this was inclusive of the day of the endDate, when the GEE filterDate method is exclusive of the day of the endDate. Since the assumption is that all dates specified are inclusive, the current fix involves advancing all endDates provided to any filterDate function by 1 day.

---

# geeViz 2021.10.1 Release Notes

## October 15, 2021

### New Features

- **LANDTRENDRWrapper Notebook** - A new example of how to use LandTrendr in a Jupyter Notebook format. This is very similar to the script, but provides a little more detail of the resources available to run LandTrendr.

### Bug fixes

- geeView would not work in ArcPro Miniconda Python builds (and perhaps others). The new fix addresses this issue and allows it to run from Miniconda Python builds based from ArcPro

---

# geeViz 2021.8.1 Release Notes

## August 26, 2021

### New Features

- **Smarter GEE initialization** - All modules that call upon ee.Initialize will now check to ensure GEE hasn't already been initialized. If it hasn't, it will initialize.

### Bug fixes

- GEE occasionally wouldn't recognize an imageCollection as such when adding a TimeLapse. An explicit cast to imageCollection was now made.

---

# geeViz 2021.7.2 Release Notes

## July 28, 2021

### New Features

- **Back and foward view buttons** - Users can go backward and forward views within the geeView viewer.

### Bug fixes

- Fixed export wrappers exporting empty areas with GEE update to export methods

---

# geeViz 2021.7.1 and prior Release Notes

### New Features

- **Notebook examples** - Several examples are now available in an interactive notebook format under the examples module.
- **CCDC updates** - Updates to CCDC annualizing functionality.
- **MODIS Processing** - Similar pre-processing (cloud and cloud shadow masking) functionality that has been available for Landsat and Sentinel 2 now available for MODIS data.
