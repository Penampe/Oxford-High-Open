# SPDX-License-Identifier: GPL-3.0-or-later
"""Recreate the High Street grid from EA SP50nw ZIPs and the OSTN15 grid.
Usage: python tools/elevation.py INPUT_DIR (see docs/elevation.md).
No network access. No image, metadata or arbitrary ZIP members extracted.
"""
import sys
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pyproj
from PIL import Image


def digest(data):
    return hashlib.sha256(data).hexdigest()


def crop(src, key):
    with ZipFile(src / (key + ".zip")) as z:
        data = z.read({"dtm": "SP50nw_DTM_1m.tif", "dsm": "SP50nw_LZ_DSM_1m.tif"}[key])
    print(key, digest(data))
    with Image.open(io.BytesIO(data)) as img:
        if (img.size != (5000, 5000) or img.mode != "F" or
            img.tag_v2[33550][:2] != (1., 1.) or
            img.tag_v2[33922] != (0., 0., 0., 450000., 210000., 0.) or
            27700 not in img.tag_v2[34735]):
            raise ValueError("Expected SP50nw pixel-area 1 m float32 in EPSG:27700")
        # Top left pixel centre E451100.5, N206499.5. Preserve every float bit.
        band = np.asarray(img.crop((1100, 3500, 2400, 4150)), dtype="<f4")
        if not (50 < band.min() < band.max() < 150):
            raise ValueError("Unexpected range or NoData")
        print("window", band.shape, band.min(), band.max(), digest(band.tobytes()))
        return band


def fit(src):
    grid = "uk_os_OSTN15_NTv2_OSGBtoETRS.tif"
    print("OSTN15", digest((src / grid).read_bytes()))
    pyproj.datadir.append_data_dir(str(src))
    tr = pyproj.Transformer.from_crs(4258, 27700, always_xy=True)

    def samples(step, off):
        xx, yy = np.meshgrid(np.arange(-1060 + off, 300., step), np.arange(-370 + off, 350., step))
        x, y = xx.ravel(), yy.ravel()
        e, n = tr.transform(-1.246 + x / 69060, 51.752 + y / 111260)
        if grid not in tr.get_last_used_operation().definition:
            raise ValueError("OSTN15 grid transformation unavailable")
        return np.column_stack((np.ones_like(x), x, y, x*x, x*y, y*y)), np.column_stack((e, n))

    a, b = samples(20, 0)
    coef = np.linalg.lstsq(a, b, rcond=None)[0].round(13)
    c, d = samples(5, 2.5)
    max_error = np.linalg.norm(c @ coef - d, axis=1).max()
    print("max fit residual (m)", max_error)
    if max_error >= .05:
        raise ValueError("Fit too loose")
    return coef


def main(src):
    target = Path(__file__).resolve().parents[1] / "ref" / "elevation.npz"
    np.savez_compressed(target, dtm=crop(src, "dtm"), dsm=crop(src, "dsm"), transform=fit(src))
    print(target.name, digest(target.read_bytes()))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
