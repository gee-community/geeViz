"""The weather table refresher: gap detection and the rewrite of weather.py.

No Earth Engine: ``measure`` is the only live part, and
``test_model_table.py`` checks the facts it writes against the live
collections.
"""
import datetime
import pathlib

from geeViz import refresh_weather_table as r

D = datetime.date
WEATHER = (pathlib.Path(r.__file__).with_name("weather.py")
           .read_bytes().decode("utf-8").replace("\r\n", "\n"))


def months(n, start=D(2024, 1, 1)):
    return r._month_starts(start, D(start.year + (start.month - 1 + n - 1) // 12, (start.month - 1 + n - 1) % 12 + 1, 1))


def test_empty_months_inside_the_archive_are_gaps():
    m = months(6)
    got = r.gaps_from_months(m, [1, 0, 0, 1, 0, 1], last_full=D(2024, 7, 1))
    assert got == [("2024-02-01", "2024-04-01"), ("2024-05-01", "2024-06-01")]


def test_the_current_month_not_yet_published_is_not_a_gap():
    m = months(3)
    assert r.gaps_from_months(m, [1, 1, 0], last_full=D(2024, 3, 1)) == []
    # but a feed that stopped months ago is
    assert r.gaps_from_months(m, [1, 0, 0], last_full=D(2024, 3, 1)) == [("2024-02-01", "2024-03-01")]


def test_a_filled_gap_is_removed_from_models_and_the_table():
    out = r.apply(WEATHER, {"weathernext": {"archive_start": "2024-01-01", "archive_gaps": []}}, "2030-01-02")
    a, b = r._block_span(out, "weathernext")
    assert '"archive_gaps"' not in out[a:b]
    assert "\n``weathernext``     0.1°        2024-01    every 1h" in out
    assert "Measured against the live collections on 2030-01-02" in out
    # the other models are untouched
    assert out[:a].count('"archive_start"') == WEATHER[:WEATHER.index('\n    "weathernext": {')].count('"archive_start"')


def test_a_new_gap_and_start_are_written_and_the_columns_stay_aligned():
    gaps = [("2026-03-01", "2026-05-01")]
    out = r.apply(WEATHER, {"weathernext_stations": {"archive_start": "2025-06-01", "archive_gaps": gaps}}, "2030-01-02")
    a, b = r._block_span(out, "weathernext_stations")
    block = out[a:b]
    assert '"archive_start": "2025-06-01"' in block
    assert "\"archive_gaps\": [('2026-03-01', '2026-05-01')]," in block
    row = next(l for l in out.split("\n") if l.startswith("``weathernext_st``"))
    old = next(l for l in WEATHER.split("\n") if l.startswith("``weathernext_st``"))
    assert "2025-06*" in row and len(row) == len(old) and row.index("every") == old.index("every")
    # the written block is valid Python with the facts in it
    ns = {}
    exec("x = {" + block.strip() + "}", ns)
    spec = ns["x"]["weathernext_stations"]
    assert spec["archive_gaps"] == gaps and spec["archive_start"] == "2025-06-01"
