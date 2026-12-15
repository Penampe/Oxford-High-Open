# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline validation of the two elevation windows and example architectural profiles."""
import hashlib
from pathlib import Path
import sys

import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
import levels


expected = {
    "dtm": "86c9785d30592ef252b8b576e431fc3066e1b7a3ab969eee8fa16ad441b90049",
    "dsm": "4dcfdd1dc92a2235adc288f8dc99a7beaaedf4b0c86a48b6c6da10283b331a59",
}


def check():
    with np.load(root / "ref" / "elevation.npz", allow_pickle=False) as z:
        assert set(z.files) == {"dtm", "dsm", "transform"}
        for key, digest in expected.items():
            a = z[key]
            assert a.shape == (650, 1300) and a.dtype == "<f4"
            assert hashlib.sha256(a.tobytes()).hexdigest() == digest
            assert np.all(np.isfinite(a))
            print(key, a.shape, float(a.min()), float(a.max()))
    np.testing.assert_allclose(levels.grid(0., 0.), [452144.700836, 206191.158407], atol=.001, rtol=0)
    x = [33.33, -100.35, -361.65, -420.64, -807.42]
    y = [-131.07, -10.69, 78.78, 81.69, -1.24]
    g = levels.ground(x, y)
    np.testing.assert_allclose(g, [56.36, 58.18, 60.90, 61.60, 65.62], atol=.02)
    np.testing.assert_allclose(levels.surface(x[0], y[0]), 59.93, atol=.02)
    for func in (levels.surface, levels.ground, levels.height):
        np.testing.assert_allclose([func(i, j) for i,j in zip(x,y)], func(x,y))
        for p in [(-2000, 0), (0, 500)]:
            try:
                func(*p)
            except ValueError:
                continue
            raise AssertionError("Out-of-bounds query accepted")
    print("Position and elevation checks passed")


def roofs():
    boxes = (
        ("Queen's west wing", -379, -370, 92, 110),
        ("Queen's gate", -354, -343, 86, 95),
        ("Queen's east wing", -325, -316, 88, 110),
        ("Univ main gate", -418, -409, 62, 71),
        ("Univ middle range", -405, -385, 64, 68),
        ("Univ Radcliffe gate", -381, -373, 59, 70),
    )
    for title, a, b, c, d in boxes:
        x, y = np.meshgrid(np.arange(a, b, .25), np.arange(c, d, .25))
        p90 = np.percentile(levels.height(x, y), 90)
        print(f"{title:23s}  P90 {p90:5.2f} m above terrain")


if __name__ == "__main__":
    check()
    roofs()
