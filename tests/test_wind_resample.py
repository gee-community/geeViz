"""Earth Engine wind takes ``resample`` like georest's COG wind: bilinear by
default; "nearest", "bilinear", "bicubic" or "cubic". Earth Engine applies it
to the forecast's own cells, in the u/v tiles that both the speed colors and
the particles read; under nearest the client adds no smoothing either."""
import pytest

ee = pytest.importorskip("ee")

import geeViz.weather as wx  # noqa: E402


def _served(viz=None):
    img = ee.Image([1, 2]).rename(["u", "v"])
    return wx.windTiles(img, viz).serialize().lower()


@pytest.mark.parametrize("viz, mode", [({}, "bilinear"), ({"resample": "bilinear"}, "bilinear"),
                                       ({"resample": "bicubic"}, "bicubic"), ({"resample": "cubic"}, "bicubic"),
                                       ({"resample": "Bilinear"}, "bilinear")])
def test_the_tiles_are_resampled_bilinear_unless_told_otherwise(viz, mode):
    served = _served(viz)
    assert f'"{mode}"' in served
    other = "bicubic" if mode == "bilinear" else "bilinear"
    assert f'"{other}"' not in served


@pytest.mark.parametrize("viz", [{"resample": "nearest"}, {"resample": "near"}, {"resample": None}])
def test_nearest_keeps_the_cells(viz):
    served = _served(viz)
    assert '"bilinear"' not in served and '"bicubic"' not in served


def test_an_unknown_resample_is_refused():
    with pytest.raises(ValueError, match="resample"):
        _served({"resample": "lanczos"})


@pytest.mark.parametrize("viz, client", [({}, "bilinear"), ({"resample": "nearest"}, "nearest"), ({"resample": "near"}, "nearest"),
                                         ({"resample": None}, "nearest"), ({"resample": "cubic"}, "bicubic")])
def test_the_client_is_told_so_it_does_not_smooth_nearest(viz, client):
    speed_viz, particle_viz = wx._wind_vizzes(viz)
    merged = wx._merged_viz(viz, speed_viz, particle_viz, ee.Image(1))
    assert merged["windResample"] == client
