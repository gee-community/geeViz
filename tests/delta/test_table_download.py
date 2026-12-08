"""An area chart's table downloads as CSV, Excel, Markdown or JSON.
Offline: the shell stub, a chart result set directly in the store.
"""
import json
import zipfile

SHELL = {"delta-test": "shell"}

CHART = {
    "id": "l:chart", "layerId": "l", "title": "LCMS over time", "meta": "2015-2016, 30 m", "kind": "chart",
    "actions": ["table", "png", "expand"],
    "data": {
        "layerName": "LCMS", "columns": ["Trees", "Grass/Forb"],
        "rows": [{"x": "2015", "values": [41.25, 12.5]}, {"x": "2016", "values": [40, None]}],
        "colors": ["#005e00", "#ffff00"], "isCollection": True, "isThematic": True, "chartType": "line",
        "xLabel": "Year", "yLabel": "% Area", "areaFormat": "Percentage", "unitText": "%",
        "nominalScale": 30, "areaLabel": "Selected Counties Boulder", "areaKey": "k", "settings": {}, "precision": {},
    },
}


def _formats(page):
    return page.evaluate("""() => { const r = document.querySelector('#results-mount .dl-formats');
      return {shown: !!r && !r.hidden && r.getClientRects().length > 0,
              labels: r ? [...r.querySelectorAll('button')].map(b => b.textContent) : [],
              expanded: document.querySelector('#results-mount [data-act="table"]').getAttribute('aria-expanded')}; }""")


def _download(page, label, tmp_path):
    page.click('#results-mount [data-act="table"]')
    with page.expect_download() as info:
        page.click(f'#results-mount .dl-formats button:text-is("{label}")')
    d = info.value
    path = tmp_path / d.suggested_filename
    d.save_as(path)
    return d.suggested_filename, path


def test_the_table_button_offers_the_formats_and_each_downloads(delta_page, tmp_path):
    page = delta_page(SHELL)
    page.evaluate("__delta.api.addLayer({}, {canAreaChart: true}, 'LCMS', true)")
    page.evaluate("__delta.store.set({tool: 'chart'}, 'test')")
    page.evaluate("(r) => __delta.store.set({where: 'here', results: [r]}, 'test')", CHART)
    assert page.evaluate("document.querySelector('#results-mount [data-act=\"csv\"]')") is None
    f = _formats(page)
    assert not f["shown"] and f["expanded"] == "false"
    page.click('#results-mount [data-act="table"]')
    f = _formats(page)
    assert f["shown"] and f["expanded"] == "true"
    assert f["labels"] == ["CSV", "Excel", "Markdown", "JSON"]
    page.click('#results-mount [data-act="table"]')  # closes it again
    assert not _formats(page)["shown"]
    page.click('#results-mount [data-act="table"]')
    page.focus('#results-mount .dl-formats button')
    page.keyboard.press("Escape")  # Escape closes it, back on the toggle
    assert not _formats(page)["shown"]
    assert page.evaluate("document.activeElement.dataset.act") == "table"

    stem = "LCMS Selected Counties Boulder (30m)"
    name, path = _download(page, "CSV", tmp_path)
    assert name == stem + ".csv"
    assert path.read_text(encoding="utf-8") == "Year,Trees,Grass-Forb\n2015,41.25,12.5\n2016,40,\n"
    assert not _formats(page)["shown"]  # a download closes the row

    name, path = _download(page, "Markdown", tmp_path)
    assert name == stem + ".md"
    md = path.read_text(encoding="utf-8").splitlines()
    # a heading, what the numbers are, then the table lined up (the CSV's "Grass-Forb" is the real name here)
    assert md[:3] == ["### LCMS over time", "", "Selected Counties Boulder, 2015-2016, % of area, 30 m grid"]
    assert [l for l in md if l.startswith("|")] == ["| Year | Trees | Grass/Forb |", "| ---- | ----: | ---------: |",
                                                    "| 2015 | 41.25 |       12.5 |", "| 2016 | 40.00 |            |"]

    name, path = _download(page, "JSON", tmp_path)
    assert name == stem + ".json"
    assert json.loads(path.read_text(encoding="utf-8"))[1] == {"Year": 2016, "Trees": 40, "Grass/Forb": None}

    name, path = _download(page, "Excel", tmp_path)
    assert name == stem + ".xlsx"
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert 'name="LCMS over time"' in z.read("xl/workbook.xml").decode("utf-8")
        assert '<c r="B2"><v>41.25</v></c>' in z.read("xl/worksheets/sheet1.xml").decode("utf-8")
    # the stub blocks third-party loads (fonts, Plotly); nothing else may fail
    errors = [e for e in page.delta_errors if not e.startswith("Failed to load resource")]
    assert errors == [], errors
