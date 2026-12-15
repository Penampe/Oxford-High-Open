# Geographic data supplied with Oxford High Open

Both the source and complete downloads contain this directory, the edited base maps in `ref/`, a separate EA elevation crop and the code for reproducing the transformations. These are ordinary local files. No API key or account is required.

**Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).** The OSM extracts, the geographic database derived from them and recoverable OSM geometry are available under [ODbL 1.0](../LICENSES/ODbL-1.0.txt). This includes the map component of the generated scenes and pages and map coordinates in code.

**© Environment Agency copyright and/or database right 2022. All rights reserved.** The separate terrain and surface grids are offered under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Retain this attribution for elevations and profiles. The ODbL applies to the derivative database and the OGL notice remains attached to the EA content. See the [elevation study](../docs/elevation.md) and [OSTN15 notice](../LICENSES/OSTN15-BSD-2-Clause.txt).

## Files

| File | Meaning |
| --- | --- |
| [Eastern extract](../ref/oxford.osm) and [western extract](../ref/west.osm) | Edited OSM XML. Geographic IDs and ordered geometry survive the filtering of tags and user metadata. Western copy wins on overlapping node and way IDs. |
| [Elevation grids](../ref/elevation.npz) | Two 650 × 1,300 EA grids and the local coordinate fit. These grids can be opened independently of the map. |
| [Site controls](anchors.json) | Coordinates in metres and way IDs for the bridge, road, gate axes, riverbanks and market entrances. See [anchors.py](../src/anchors.py). |
| [Street grade](grade.csv) | 766 stations, from 90 through 855. `EA_m_ODN` is the cross-road median above Ordnance Datum Newlyn. `model_delta_z` is the smoothed relative rise applied to the model. |
| [Continuous route](pace.csv) | 4,254 frames. Elapsed seconds, master frame, camera XYZ and quaternion in WXYZ order. |
| [College passages](gates.csv), [six studies](short.csv), [western street](west.csv), [sculpture film](carving.csv) | One pose per four frames. Frame numbering starts at 1. Columns are frame, east, negative north and heading clockwise from north in degrees. |
| [Virtual lenses](plates.json) | 40 camera positions, rotations, headings, pitches, focal lengths, vertical shifts and source frames or close-up IDs. Positions use the Blender axis convention. |
| [Scene checks](audit.json) | Master camera samples, 28 still positions, scene totals, test results and packed filenames. |
| [Viewer data](guide.json) | Building outlines, simplified route, elevations, chapter times and all five camera tracks. Identical to the data embedded in the film guide. |

The model origin is 51.752° N, 1.246° W. Positive X points east and positive Y points north. SVG coordinates reverse the Y sign. The high street path in `guide.json` gives seconds, X, negative Y, cumulative camera distance, relative rise and heading. Distances describe the model. Do not use it for navigation or access decisions.

## Reproduce

1. Run `python -B tools/guide_data.py` from the repository root to compare the supplied layers with the OSM snapshots and CSVs. The check uses the standard library.
2. After a [scene build](../README.md), run the Blender inspection and camera register commands in the [release procedure](../docs/release.md), then run `python -B tools/guide_data.py --export`. Inspect the new files under `proofs/export/` before replacing a published edition. Source tables remain untouched.
3. Run `python -B tools/walk.py --from-data` to rebuild the guide from the included source tables. Running it without that switch uses the freshly generated tables under `proofs/`. Movies and the rain comparison require their own exports.

Project code is separately licensed. See [NOTICE](../NOTICE.md) and [provenance](../docs/provenance.md). When posting a film, a page or a derived database separately, provide an accessible download of the corresponding machine-readable data or an equivalent permitted by [ODbL section 4.6](https://opendatacommons.org/licenses/odbl/1-0/). A matching source archive is the simplest way to keep the inputs and transformations together.
