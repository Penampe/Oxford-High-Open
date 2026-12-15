# Oxford elevation study

**© Environment Agency copyright and/or database right 2022. All rights reserved.**
Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

The two cropped elevation grids in `ref/elevation.npz` are from England's Environment Agency [1 m Composite Digital Terrain Model](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) and [1 m Composite Digital Surface Model, last return](https://environment.data.gov.uk/dataset/9ba4d5ac-d596-445a-9056-dae3ddec0178). Keep the credit and licence link when using the elevations or products incorporating them. The archive is a standalone EA extract. Its creation uses no OSM data.

## What the survey shows

The Environment Agency's 2022 composite contains observations from different years. The `lidar_used_in_merging_process` polygons in both SP50nw metadata GeoPackages place this entire crop within P_10719, flown on **15 March 2020**. The two other survey polygons in that 5 km tile lie west of the crop. The publisher quotes a vertical RMSE of 15 cm for the contributing surveys. Derived roof heights, registration to street features, thin structures and interpolated terrain have additional uncertainties.

The bridge centreline comes from the endpoints of OSM way 39380970. The [site controls](../data/anchors.json) and [profile](../data/grade.csv) are included. The table below samples the centreline itself. The profile uses a five-point median across it.

The road initially falls west from the bridge and rises through the college district. These measurements along the modelled route are in metres relative to Ordnance Datum Newlyn. Street positions are approximate, based on [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Use the deck surface over the river. At station −80 the terrain below it is 56.36 m, about 3.57 m lower than the deck.

| Station (m) | Local XY (m) | Band | Elevation (m) |
| ---: | --- | --- | ---: |
| −80 | 33.30, −131.05 | DSM | 59.93 |
| 100 | −100.38, −10.66 | DTM | 58.19 |
| 380 | −361.69, 78.78 | DTM | 60.90 |
| 440 | −420.68, 81.68 | DTM | 61.60 |
| 840 | −807.46, −1.22 | DTM | 65.62 |

### How the model uses the measurements

`src/grade.py` samples five lanes across the carriageway at 1 m intervals between stations 90 and 855. The median of those five values is smoothed with a Gaussian kernel of 6 m standard deviation. The model adopts a local origin elevation of about 58.16 m and eases into the measured grade over the first 48 m of this interval. The maximum fitted rise at the western end is about 7.43 m. The western apron follows this longitudinal profile by easting. The bridge, river and eastern approach retain their original artistic datum. Cross-street slopes, courtyard ground, roof dimensions and individual building bases remain approximations. The DSM is a reference for comparing masses. It is not meshed as the street surface.

The following heights give a guide to the scale of the major masses. Each value is the 90th percentile of DSM minus DTM over a rectangular sample in scene coordinates, evaluated at 0.25 m intervals by bilinear interpolation. The native resolution remains 1 m. Roof shape, nearby trees, chimneys, parapets and uncertain registration affect the comparison. The numbers are not architectural survey dimensions. Small statues, railings, pinnacles and spires can vanish between sample points.

| Sample | Local x limits | Local y limits | P90 above terrain |
| --- | --- | --- | ---: |
| The Queen’s College, west range | −379 to −370 | 92 to 110 | 16.23 m |
| South screen, entrance | −354 to −343 | 86 to 95 | 7.73 m |
| The Queen’s College, east range | −325 to −316 | 88 to 110 | 16.25 m |
| University College, main gate | −418 to −409 | 62 to 71 | 15.74 m |
| University College, middle range | −405 to −385 | 64 to 68 | 11.47 m |
| University College, Radcliffe gate | −381 to −373 | 59 to 70 | 16.04 m |

## Query and validate offline

Run `python tools/elevation_check.py` from the source root with NumPy installed. It checks the raw array digests, a position control, terrain elevations, scalar and vector agreement and bounds handling, then recomputes the roof table.

Import `levels` from `src` using Python with NumPy or Blender’s bundled Python. Call `ground(x, y)` for bare-earth elevation, `surface(x, y)` for the last-return surface and `height(x, y)` for the difference. Scalars and broadcastable arrays are supported. Signed differences can be slightly negative. The query raises `ValueError` outside the sampled pixel centres. The DSM includes trees, traffic and structures. For grade fitting, smooth the road centreline and explicitly handle bridges. All elevations are absolute ODN metres unless a difference is specified. Blender's artistic datum and final grading may differ.

## Recreate the data file

Download these three inputs to a separate directory. Only the cropped float grids and the fitted local transform ship here.

| Save as | Source | SHA-256 of the uncompressed TIFF |
| --- | --- | --- |
| `dtm.zip` | [EA SP50nw terrain](https://environment.data.gov.uk/tiles/collections/survey/lidar_composite_dtm/2022/1/SP5005) | `359eff1fbeab130cde4816b53e2c7b520fc6e513453f5ecddeef9a290b3cc14c` |
| `dsm.zip` | [EA SP50nw last return](https://environment.data.gov.uk/tiles/collections/survey/lidar_composite_last_return_dsm/2022/1/SP5005) | `4f985d00550aa21e330c73c01269cc7084156f28cb1eb4f4219f0d0a208e5af1` |
| `uk_os_OSTN15_NTv2_OSGBtoETRS.tif` | [Ordnance Survey OSTN15 via PROJ](https://cdn.proj.org/uk_os_OSTN15_NTv2_OSGBtoETRS.tif), [source notes and BSD-2-Clause terms](https://github.com/OSGeo/PROJ-data/blob/master/uk_os/uk_os_README.txt) | `5d6ed64d2119952c4c559fa1fccbc594b6520fc3ec3ef2fc10be13202c4384fa` |

Run `python tools/elevation.py INPUT_DIR`. This command writes `ref/elevation.npz`. The extraction used Python 3.12, Pillow 12.3.0, NumPy 2.3.5 and pyproj 3.8.0 with PROJ 9.8.1. The runtime lookup needs only NumPy. Neither PROJ nor its OSTN15 file is distributed here. The [grid attribution and terms](../LICENSES/OSTN15-BSD-2-Clause.txt) are retained for the coordinate fit. © Copyright and database rights Ordnance Survey Limited 2016. All rights reserved. Different compression libraries and linear algebra implementations can affect the container checksum. Check the individual arrays with the offline test.

Each band preserves the source float32 samples. The crop extends from 451100 to 452400 E and 205850 to 206500 N in EPSG:27700. The first pixel centre is (451100.5, 206499.5). Array rows progress south and columns east. The two arrays each hold 650 × 1300 samples. No resampling or void filling was used to produce them.

The scene axis convention is inverted to longitude −1.246 + x/69060 and latitude 51.752 + y/111260. Those geographic positions are treated as ETRS89 for the local OSTN15 transformation into British National Grid. This assumption ignores epoch differences and uncertainty in mapping positions. A quadratic fit stores the conversion in six coefficients per axis using the basis (1, x, y, x², xy, y²). A separate check at 5 m intervals offset from the 20 m fit lattice gave a maximum discrepancy below 0.001 m **against that transformation**. This only measures the numerical approximation. It does not establish the absolute accuracy of any modelled location.
