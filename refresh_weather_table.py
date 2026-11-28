"""Re-measure the weather model archive facts and write them into weather.py.

The model table in ``weather.py`` (its docstring and ``MODELS``) states when
each model's archive starts and which months it is missing. Those are
facts about feeds nobody here controls: WeatherNext filled in all of 2025
after the table said it was absent. This measures them against the live
collections and rewrites the three places they appear:

* ``MODELS[key]["archive_start"]``: the date of the earliest image,
* ``MODELS[key]["archive_gaps"]``: [start, end) spans of whole empty months,
* the docstring table's archive cell (``*`` when a model has gaps) and its
  "Measured ... on" date.

Run it from the workspace root with Earth Engine reachable::

    python -m geeViz.refresh_weather_table          # show what changed
    python -m geeViz.refresh_weather_table --write  # and write it

Everything else in the table (resolution, cadence, horizons, lead steps)
is checked by ``tests/test_model_table.py`` and fails loudly when it
drifts; those numbers change with a model version, which needs a person.
"""
import datetime
import pathlib
import re
import sys

WEATHER_PY = pathlib.Path(__file__).with_name("weather.py")
# the docstring table shortens a key that would widen its first column
TABLE_NAMES = {"weathernext_stations": "weathernext_st"}


def _month_starts(first, last):
    """The first of every month from ``first``'s month to ``last``'s."""
    y, m = first.year, first.month
    out = []
    while (y, m) <= (last.year, last.month):
        out.append(datetime.date(y, m, 1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def gaps_from_months(months, present, last_full=None):
    """[start, end) ISO spans of consecutive empty months.

    ``months`` are month starts and ``present`` says which hold an image.
    An empty run at the end (the current month, not yet published) is not
    a gap unless it ends before ``last_full``.
    """
    gaps, start = [], None
    for m, has in zip(months, present):
        if not has and start is None:
            start = m
        if has and start is not None:
            gaps.append((start.isoformat(), m.isoformat()))
            start = None
    if start is not None and last_full is not None and start < last_full:
        gaps.append((start.isoformat(), last_full.isoformat()))
    return gaps


def measure(key, today=None):
    """``{"archive_start": "YYYY-MM-DD", "archive_gaps": [...]}``, live."""
    import ee
    import geeViz.weather as wx
    coll = ee.ImageCollection(wx.MODELS[key]["collection"])
    first = coll.limit(1, "system:time_start", True).aggregate_array("system:time_start").getInfo()
    if not first:
        raise RuntimeError(f"{key}: the collection is empty")
    start = datetime.datetime.fromtimestamp(first[0] / 1000, datetime.timezone.utc).date()
    today = today or datetime.date.today()
    this_month = today.replace(day=1)
    bounds = _month_starts(start, this_month + datetime.timedelta(days=31))
    months = bounds[:-1]
    sizes = ee.List([coll.filterDate(a.isoformat(), b.isoformat()).limit(1).size()
                     for a, b in zip(months, bounds[1:])]).getInfo()
    return {"archive_start": start.isoformat(),
            "archive_gaps": gaps_from_months(months, [n > 0 for n in sizes], last_full=this_month)}


def _block_span(src, key):
    """(start, end) of ``"key": {...}`` inside MODELS, by brace depth."""
    m = re.search(r'\n    "%s": \{' % re.escape(key), src)
    if not m:
        raise ValueError(f"MODELS has no {key!r} block")
    depth, i = 0, m.end() - 1
    while True:
        c = src[i]
        depth += c == "{"
        depth -= c == "}"
        i += 1
        if depth == 0:
            return m.start(), i


def apply(src, measured, today):
    """``weather.py`` source with the measured facts written in.

    ``measured`` is ``{key: measure(key)}``; ``src`` uses ``\\n`` line ends.
    """
    for key, facts in measured.items():
        a, b = _block_span(src, key)
        block = src[a:b]
        block = re.sub(r'("archive_start": )"[0-9-]+"', r'\1"%s"' % facts["archive_start"], block, count=1)
        # drop the old gaps (and the comment lines just above them)
        block = re.sub(r'(?:\n {8}# [^\n]*)*\n {8}"archive_gaps": [^\n]*', "", block)
        if facts["archive_gaps"]:
            line = '\n        "archive_gaps": %r,' % [tuple(g) for g in facts["archive_gaps"]]
            note = "\n        # [start, end) whole months with no images, measured %s." % today
            block = re.sub(r'(\n {8}"archive_start": [^\n]*)', lambda m: m.group(1) + note + line, block, count=1)
        src = src[:a] + block + src[b:]
        # the docstring row: ``key`` <resolution> <archive> ...
        cell = facts["archive_start"][:7] + ("*" if facts["archive_gaps"] else "")
        # the cell keeps its column width (padding included), so the
        # columns after it stay aligned
        src = re.sub(r"(\n``%s``\s+\S+\s+)(\S+ +)" % re.escape(TABLE_NAMES.get(key, key)),
                     lambda m: m.group(1) + cell.ljust(len(m.group(2))), src, count=1)
    src = re.sub(r"Measured against the live collections on \d{4}-\d{2}-\d{2}",
                 "Measured against the live collections on %s" % today, src, count=1)
    return src


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    import geeViz.geeView  # noqa: F401  (initializes Earth Engine)
    import geeViz.weather as wx
    today = datetime.date.today()
    measured = {key: measure(key, today) for key in wx.MODELS}
    for key, facts in measured.items():
        old = {k: wx.MODELS[key].get(k, [] if k == "archive_gaps" else None) for k in facts}
        old["archive_gaps"] = [tuple(g) for g in old["archive_gaps"]]
        new = dict(facts, archive_gaps=[tuple(g) for g in facts["archive_gaps"]])
        print(f"{key}: " + ("unchanged" if old == new else f"{old} -> {new}"))
    raw = WEATHER_PY.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    out = apply(raw.replace("\r\n", "\n"), measured, today.isoformat())
    if crlf:
        out = out.replace("\n", "\r\n")
    if "--write" in argv:
        WEATHER_PY.write_bytes(out.encode("utf-8"))
        print(f"wrote {WEATHER_PY}")
    else:
        print("dry run: pass --write to update weather.py")


if __name__ == "__main__":
    main()
