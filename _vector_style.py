"""Vector styling as the geoView viewer draws it, for code that renders a
layer without the viewer (geeView previews and layer exports, the agent's
export previews).

The viewer's own code is georest ``engine/viz.js`` (``vectorClasses``,
``prepareViz``) and ``engine/layers.js`` (``styleByClass``); keep these in
step with it.

A viz may carry ``styleParams`` (the arguments of
``ee.FeatureCollection.style()``) and ``classProperty`` with ``class_values``,
``class_names`` and ``class_palette`` lists, which color each feature by that
property and give the layer a class legend.
"""
import ee

# The viewer's styleParams defaults (prepareViz, geeVectorImage)
STYLE_DEFAULTS = {"color": "000000FF", "fillColor": "000000AA", "width": 2, "pointSize": 3}


def vector_classes(viz):
    """The classes of a vector colored by one of its properties.

    ``viz["classProperty"]`` names the property; ``class_values``,
    ``class_names`` (default: the values) and ``class_palette`` are lists
    that pair each value with a legend name and a color. Returns
    ``[{"value", "label", "color"}]`` (color as hex without ``#``), or None
    when there is no ``classProperty``. Raises ValueError when the lists do
    not line up.
    """
    if not isinstance(viz, dict) or viz.get("classProperty") is None:
        return None
    values = list(viz.get("class_values") or [])
    palette = list(viz.get("class_palette") or [])
    names = list(values) if viz.get("class_names") is None else list(viz["class_names"])
    prop = viz["classProperty"]
    if not values:
        raise ValueError(f"classProperty {prop!r} needs class_values, a list of the property's values")
    if len(palette) != len(values):
        raise ValueError(f"class_palette has {len(palette)} colors for {len(values)} class_values")
    if len(names) != len(values):
        raise ValueError(f"class_names has {len(names)} names for {len(values)} class_values")
    return [{"value": v, "label": str(n), "color": str(c).lstrip("#")} for v, n, c in zip(values, names, palette)]


def hex8(color):
    """A hex color as RRGGBBAA (3, 4, 6 or 8 digits, ``#`` optional), as the
    viewer's qcHex does; anything else is returned unchanged."""
    h = str(color).lstrip("#")
    if not h or not all(c in "0123456789abcdefABCDEF" for c in h):
        return color
    if len(h) == 3:
        return "".join(c * 2 for c in h) + "FF"
    if len(h) == 4:
        return "".join(c * 2 for c in h)
    if len(h) == 6:
        return h + "FF"
    return h


def style_by_class(fc, prop, classes, style):
    """``fc.style()`` with each class's features in that class's color,
    outline and fill (the fill keeps ``style["fillColor"]``'s alpha).
    ``ee.Filter.eq`` matches values as Earth Engine compares them, so 2 finds
    a property stored as 2.0. Features in no class are not drawn."""
    fc = ee.FeatureCollection(fc)
    alpha = str(style.get("fillColor", "000000AA"))[6:8] or "AA"

    def setter(s):
        return lambda f: f.set("dz_style", s)

    parts = []
    for c in classes:
        hexc = hex8(c["color"])[:6]
        parts.append(fc.filter(ee.Filter.eq(prop, c["value"])).map(setter({"color": hexc, "fillColor": hexc + alpha})))
    styled = parts[0]
    for p in parts[1:]:
        styled = styled.merge(p)
    return styled.style(**{**style, "styleProperty": "dz_style"})


def style_viewer_vector(fc, viz):
    """The RGBA image the viewer draws for a vector with ``styleParams`` or
    ``classProperty``, or None when the viz has neither (the caller then
    applies its own outline or style-key rules)."""
    classes = vector_classes(viz)
    sp = viz.get("styleParams") if isinstance(viz, dict) else None
    if not classes and not isinstance(sp, dict):
        return None
    style = dict(STYLE_DEFAULTS)
    style.update({k: v for k, v in (sp or {}).items() if v is not None})
    for k in ("color", "fillColor"):
        style[k] = hex8(style[k])
    if classes:
        return style_by_class(fc, viz["classProperty"], classes, style)
    return ee.FeatureCollection(fc).style(**style)
