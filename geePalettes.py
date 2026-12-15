"""
Use Gena's EE Palettes in Python
Written by Gennadiy Donchyts
Adapted to Python by Ian Housman
Palettes Source: https://github.com/gee-community/ee-palettes

The palettes live in georest (``georest.palettes``), which works without Earth
Engine; this module re-exports them, so code using geePalettes is unchanged.

The palettes are organized into dictionaries based on their source or theme, 
such as `cmocean`, `colorbrewer`, `misc`, and more. Each palette contains 
color codes in hexadecimal format.

Example — access a palette::

    from geePalettes import cmocean

    # Access the 'Thermal' palette with 7 colors
    thermal_palette = cmocean["Thermal"][7]
    print(thermal_palette)
    # Output: ['042333', '2c3395', '744992', 'b15f82', 'eb7958', 'fbb43d', 'e8fa5b']

Example — use a palette in a matplotlib plot::

    import matplotlib.pyplot as plt

    colors = cmocean["Thermal"][7]
    plt.bar(range(len(colors)), [1] * len(colors),
            color=[f"#{c}" for c in colors])
    plt.show()
"""

# The palettes (and their MIT notice) live in georest.palettes; the same objects here.
from georest.palettes import (  # noqa: E402,F401
    _PaletteGroup,
    cmocean,
    colorbrewer,
    crameri,
    kovesi,
    matplotlib,
    misc,
    niccoli,
)
