# SPDX-License-Identifier: GPL-3.0-or-later
"""1 m grid query in scene metres, +X east, +Y north.
EA data © Environment Agency copyright and/or database right 2022. All rights reserved.
Open Government Licence v3.0. See docs/elevation.md for sources and interpretation.
"""
from pathlib import Path

import numpy as np

with np.load(Path(__file__).resolve().parents[1] / "ref" / "elevation.npz", allow_pickle=False) as _archive:
    _dtm, _dsm = _archive["dtm"], _archive["dsm"]
    _east, _north = _archive["transform"].T.tolist()
if _dtm.shape != (650, 1300) or _dtm.shape != _dsm.shape:
    raise ValueError("Unexpected elevation crop")


def _poly(x, y, c):
    return c[0] + x * (c[1] + x*c[3] + y*c[4]) + y*(c[2] + y*c[5])


def grid(x, y):
    """Convert a local XY point to easting and northing in EPSG:27700."""
    if np.isscalar(x) and np.isscalar(y):
        x, y = float(x), float(y)
    else:
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
    return _poly(x, y, _east), _poly(x, y, _north)


def _sample(x, y, values):
    east, north = grid(x, y)
    u = east - 451100.5
    v = 206499.5 - north
    if isinstance(u, float):
        if not (0 <= u <= 1299 and 0 <= v <= 649):
            raise ValueError("Location outside the High Street survey extract")
        i, j = min(1298, int(u)), min(648, int(v))
        a, b = u - i, v - j
        return ((1-b)*((1-a)*float(values[j, i]) + a*float(values[j, i+1])) +
                b*((1-a)*float(values[j+1, i]) + a*float(values[j+1, i+1])))
    if not np.all((u >= 0) & (u <= 1299) & (v >= 0) & (v <= 649)):
        raise ValueError("Location outside the High Street survey extract")
    i, j = np.minimum(1298, u.astype(int)), np.minimum(648, v.astype(int))
    a, b = u - i, v - j
    return ((1-b)*((1-a)*values[j, i] + a*values[j, i+1]) +
            b*((1-a)*values[j+1, i] + a*values[j+1, i+1]))


def ground(x, y):
    """Bare-earth terrain elevation in metres above Ordnance Datum Newlyn."""
    return _sample(x, y, _dtm)


def surface(x, y):
    """Last-return surface elevation in metres above Ordnance Datum Newlyn."""
    return _sample(x, y, _dsm)


def height(x, y):
    """Surface minus ground in metres. Includes vegetation and vehicles."""
    return surface(x, y) - ground(x, y)
