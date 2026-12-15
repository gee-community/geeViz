"""A vector colored by one of its properties: ``classProperty`` names it, and
``class_values``, ``class_names`` and ``class_palette`` pair each value with a
legend name and a color. The viewer (georest) draws it and builds the legend
from the viz; geeViz's own renderers (previewMap, testLayers, exportLayerJson,
all via ``_style_vector``) must color it the same way, and ``addLayer`` refuses
lists that do not line up before anything is drawn.

The pixel checks need Earth Engine.
"""
import pytest

import geeViz.geeView as gv

ee = gv.ee

CLASSES = {
    "classProperty": "k",
    "class_values": [1, 2],
    "class_names": ["one", "two"],
    "class_palette": ["ff0000", "#0000ff"],
}


def test_vector_classes_pairs_values_names_and_colors():
    assert gv.mapper._vector_classes({}) is None
    assert gv.mapper._vector_classes(CLASSES) == [
        {"value": 1, "label": "one", "color": "ff0000"},
        {"value": 2, "label": "two", "color": "0000ff"},
    ]
    # names default to the values
    got = gv.mapper._vector_classes({"classProperty": "k", "class_values": ["a"], "class_palette": ["0f0"]})
    assert got == [{"value": "a", "label": "a", "color": "0f0"}]


@pytest.mark.parametrize("bad, why", [
    ({"class_values": []}, "class_values"),
    ({"class_palette": ["ff0000"]}, "class_palette has 1"),
    ({"class_names": ["one"]}, "class_names has 1"),
])
def test_mismatched_class_lists_are_refused_by_addLayer(bad, why):
    m = gv.mapper()
    fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([0, 0]), {"k": 1})])
    with pytest.raises(ValueError, match=why):
        m.addLayer(fc, {**CLASSES, **bad}, "bad")
    assert m.idDictList == []


def _pixel(img, lon, lat):
    return img.reduceRegion(ee.Reducer.first(), ee.Geometry.Point([lon, lat]), 30).getInfo()


@pytest.mark.live
def test_style_vector_colors_each_class():
    fc = ee.FeatureCollection([
        ee.Feature(ee.Geometry.Point([0, 0]).buffer(3000), {"k": 1}),
        ee.Feature(ee.Geometry.Point([0.2, 0]).buffer(3000), {"k": 2.0}),  # a float still matches 2
        ee.Feature(ee.Geometry.Point([0.4, 0]).buffer(3000), {"k": 3}),   # in no class
    ])
    img, mode = gv.mapper._style_vector(fc, {**CLASSES, "styleParams": {"fillColor": "000000FF"}})
    assert mode == "styled"
    one = _pixel(img, 0, 0)
    two = _pixel(img, 0.2, 0)
    none = _pixel(img, 0.4, 0)
    assert (one["vis-red"], one["vis-green"], one["vis-blue"]) == (255, 0, 0), one
    assert (two["vis-red"], two["vis-green"], two["vis-blue"]) == (0, 0, 255), two
    # a feature in no class is not drawn, as it is in no legend entry
    assert none.get("vis-red") is None, none


@pytest.mark.live
def test_style_vector_honors_styleParams():
    # styleParams is what the viewer draws; the static renderers ignored it
    fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([0, 0]).buffer(3000))])
    img, mode = gv.mapper._style_vector(fc, {"styleParams": {"color": "00ff00", "fillColor": "00ff00FF"}})
    assert mode == "styled"
    px = _pixel(img, 0, 0)
    assert (px["vis-red"], px["vis-green"], px["vis-blue"]) == (0, 255, 0), px


def test_the_addLayer_docs_describe_class_colored_vectors():
    doc = gv.mapper.addLayer.__doc__
    for key in ('"classProperty"', '"styleParams"'):
        assert key in doc, key
