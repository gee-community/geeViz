"""A chart card's image downloads as PNG, SVG or HTML: a line chart (Plotly)
and a Sankey chart (d3). Live: the page loads Plotly and d3 from their CDNs.
"""
import json
from urllib.parse import urlencode

import pytest

pytestmark = pytest.mark.live

CDNS = ("https://cdn.plot.ly/", "https://cdn.jsdelivr.net/npm/d3")

LINE = {
    "id": "l:chart", "layerId": "l", "title": "LCMS over time", "meta": "2015-2016, 30 m", "kind": "chart",
    "actions": ["table", "png", "expand"],
    "data": {
        "layerName": "LCMS", "columns": ["Trees", "Grass/Forb"],
        "rows": [{"x": "2015", "values": [41.25, 12.5]}, {"x": "2016", "values": [40, 13]}],
        "colors": ["#005e00", "#ffff00"], "isCollection": True, "isThematic": True, "chartType": "line",
        "xLabel": "Year", "yLabel": "% Area", "areaFormat": "Percentage", "unitText": "%",
        "nominalScale": 30, "areaLabel": "Boulder", "areaKey": "k", "precision": {},
        "settings": {"chartType": "line", "barChartMaxClasses": 20, "rangeSlider": False, "hovermode": "closest",
                     "showGrid": True, "chartLabelMaxWidth": 40, "chartLabelMaxLength": 100},
    },
}
SANKEY = {
    "id": "s:sankey", "layerId": "s", "title": "LCMS Land Cover transitions", "meta": "2016-2022, 30 m", "kind": "sankey",
    "actions": ["table", "png", "expand"],
    "data": {
        "layerName": "LCMS", "band": "Land_Cover", "periods": ["2016-2018", "2020-2022"],
        "links": [{"source": "2016-2018 Trees", "target": "2020-2022 Trees", "value": 50},
                  {"source": "2016-2018 Trees", "target": "2020-2022 Grass", "value": 5},
                  {"source": "2016-2018 Grass", "target": "2020-2022 Grass", "value": 45}],
        "matrix": {"2016-2018 → 2020-2022": {"index": ["Trees", "Grass"], "columns": ["Trees", "Grass"], "values": [[50, 5], [0, 45]]}},
        "classNames": ["Trees", "Grass"], "classValues": [1, 2], "classPalette": ["#005e00", "#ffff00"],
        "minPercentage": 0, "areaFormat": "Percentage", "unitText": "%", "nominalScale": 30,
        "areaLabel": "Boulder", "areaKey": "k", "precision": {},
    },
}


@pytest.fixture
def chart_page(delta_server, _browser):
    ctx = _browser.new_context(viewport={"width": 1500, "height": 900}, accept_downloads=True)
    ctx.route("**/*", lambda route: route.continue_()
              if route.request.url.startswith(delta_server) or route.request.url.startswith(CDNS) else route.abort())
    page = ctx.new_page()
    page.goto(delta_server + "/geoview.html?" + urlencode({"delta-test": "shell"}))
    page.wait_for_function("window.__delta !== undefined && window.Plotly && window.d3 && window.d3.sankey")
    yield page
    ctx.close()


def _save(page, rid, label, tmp_path):
    page.click(f'#results-mount .card-r[data-rid="{rid}"] [data-act="png"]')
    with page.expect_download() as info:
        page.click(f'#results-mount .card-r[data-rid="{rid}"] .dl-formats[data-what="image"] button:text-is("{label}")')
    d = info.value
    path = tmp_path / rid.replace(":", "_") / d.suggested_filename
    path.parent.mkdir(exist_ok=True)
    d.save_as(path)
    return d.suggested_filename, path


def test_a_chart_saves_as_png_svg_or_html(chart_page, tmp_path):
    page = chart_page
    page.evaluate("__delta.api.addLayer({}, {canAreaChart: true}, 'LCMS', true)")
    page.evaluate("__delta.store.set({tool: 'chart'}, 'test')")
    page.evaluate("(rs) => __delta.store.set({where: 'Boulder', results: rs}, 'test')", [LINE, SANKEY])
    page.wait_for_function("document.querySelector('#results-mount .card-r[data-rid=\"l:chart\"] .js-plotly-plot')"
                           " && document.querySelector('#results-mount .card-r[data-rid=\"s:sankey\"] svg')")
    labels = page.evaluate("[...document.querySelectorAll('#results-mount .card-r[data-rid=\"l:chart\"] .dl-formats[data-what=\"image\"] button')].map(b => b.textContent)")
    assert labels == ["PNG", "SVG", "HTML"]
    # opening the image formats closes the table's
    page.click('#results-mount .card-r[data-rid="l:chart"] [data-act="table"]')
    page.click('#results-mount .card-r[data-rid="l:chart"] [data-act="png"]')
    shown = page.evaluate("[...document.querySelectorAll('#results-mount .card-r[data-rid=\"l:chart\"] .dl-formats')].map(r => [r.dataset.what, !r.hidden])")
    assert shown == [["table", False], ["image", True]]
    page.click('#results-mount .card-r[data-rid="l:chart"] [data-act="png"]')

    for rid, stem in (("l:chart", "LCMS Boulder (30m)"), ("s:sankey", "LCMS Boulder (30m)")):
        name, path = _save(page, rid, "PNG", tmp_path)
        assert name == stem + ".png" and path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", (rid, name)
        name, path = _save(page, rid, "SVG", tmp_path)
        svg = path.read_text(encoding="utf-8")
        assert name == stem + ".svg" and "<svg" in svg and ("LCMS over time" in svg if rid == "l:chart" else "LCMS Land Cover transitions" in svg), rid
        name, path = _save(page, rid, "HTML", tmp_path)
        html = path.read_text(encoding="utf-8")
        assert name == stem + ".html" and html.startswith("<!doctype html>"), rid
        if rid == "l:chart":
            assert "cdn.plot.ly/plotly-" in html
            fig = json.loads(html.split("const figure = ", 1)[1].split(";\n", 1)[0])
            assert [t["name"] for t in fig["data"]] == ["Trees", "Grass/Forb"]
        else:
            assert "<svg" in html and "<title>LCMS Land Cover transitions</title>" in html

    # the saved page draws the chart on its own
    saved = page.context.browser.new_context().new_page()
    saved.goto((tmp_path / "l_chart" / "LCMS Boulder (30m).html").as_uri())
    errors = []
    saved.on("pageerror", lambda e: errors.append(str(e)))
    saved.wait_for_selector("#chart .main-svg", timeout=30000)
    assert errors == [], errors
    assert saved.evaluate("document.querySelectorAll('#chart .scatterlayer .trace').length") == 2
