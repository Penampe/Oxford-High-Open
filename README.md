# Oxford High Open

**Magdalen Bridge to Carfax, after rain** · Blender 5.3 · 0.5.0-rc.1 · [中文导览](docs/zh.md) · [Camera atlas](Oxford-Atlas.html) · [创作提示词](docs/prompt.md) · [Rights review](docs/review-en.md) · [中文审查记录](docs/review-zh.md) · [Reuse and credits](NOTICE.md)

![Rain on the High, looking west from Magdalen Bridge](docs/images/bridge.jpg)

Cross the Cherwell towards Magdalen’s Great Tower. The High curves past the Examination Schools, the gates of The Queen’s and University colleges, St Mary’s and Brasenose. At the Covered Market, a low passage opens into a line of warm shops. The continuous camera stays on the street all the way to Carfax.

This editable model follows roughly **921 metres** of Oxford’s High Street. We used **6.3 Astra** for AI assistance with programming and creative work. The roads, river, colleges, shops and courts share one coordinate system. The street grade uses open elevation data. Architectural proportions, access, interiors, people and weather are artistic estimates. The market stock, the reader, dial maker, oxlip panel and the wheat urns on the church porch are inventions. See the [model notes](docs/carving.md) before using a detail as historical evidence.

## First visit

| Download | Start here |
| --- | --- |
| Complete edition | Extract the folder. Open `index.html` in a current browser for the five films, synchronised street plan, 40 rendered stills and three rain settings. Open `Oxford-360.html` for 12 draggable panoramas with optional sound. All media are local. |
| Blender project | Open `Oxford-Open.blend` from the complete edition. Textures, computed rain masks and stereo sound are packed. Automatic script execution can stay off. Use the scene menu, timeline markers and camera view. Explore freely in the 3D viewport. |
| Source edition | Open `Oxford-Atlas.html` after extraction to browse 40 stills by virtual camera and landmark. Includes all generators, inputs, [map tables](data/README.md) and documentation. |

In the atlas, click the map to see the nearest virtual lens, its direction, local XYZ and frame or plate ID. The master has static views from frame 1 and a slower, ten-minute trip starting at 337. The other scenes are cut for **1920 × 1080 at 32 fps**. The films have independent frames, with no interpolated pictures. The master includes the route used to time scene 02.

| Scene | Film in the complete edition | Duration |
| --- | --- | ---: |
| 02 | `Oxford-Rain-32fps.mp4` · Magdalen Bridge to Carfax, continuous | 132.94 s |
| 03 | `Through-the-Gates.mp4` · Enter The Queen’s College and leave University College | 28 s |
| 04 | `After-Rain.mp4` · [Six slow studies](docs/short.md) including a passing cyclist | 48 s |
| 05 | `School-to-Market.mp4` · [Twelve views](docs/west.md) ending beneath the market clock | 48 s |
| 06 | `Stone-Carving.mp4` · [Eight details](docs/carving.md) from Danby Gate to Oriel | 32 s |

![Inside the third avenue of the Covered Market](docs/images/arcade.jpg)

## Build the six scenes

Start from a fresh writable copy of the **source** edition. Use Blender 5.3.0 with its bundled Python and NumPy. The command `blender` below stands for your local executable. The offline archive checks and external encoder script use Python 3.11 or newer. NumPy is optional for the archive check. Run from the project root with assertions enabled.

```sh
python -B tools/release_audit.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/sound.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/build.py
blender -b Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/film.py -- edit
blender -b After-Rain-work.blend --disable-autoexec --python-exit-code 1 -P tools/avenues.py -P tools/clearance.py -P src/inspect_scene.py -- verify
```

The first Blender file contains five scenes. The edit command adds scene 04 in `After-Rain-work.blend` and leaves the base intact. See the [release procedure](docs/release.md) for the path-clean copy, checks and archive layout. Blender files, movies and exported pages are generated outputs. Keep work in a separate copy from the downloaded archive.

## Print a film

Cycles uses OptiX when available, with a CPU fallback. Each release frame is rendered to a lossless PNG with a fixed seed, adaptive sampling up to 40 samples and denoising. The exporter mixes the actual Blender timeline. The separate encoder needs FFmpeg with libx264, AAC and drawtext, and a locally installed font. No external encoder is required to build the scenes. A short test uses its own folder. Keep the lossless intermediates on a disk with room for tens of gigabytes if you plan to render all 9,246 frames.

```sh
blender -b After-Rain-work.blend --disable-autoexec --python-exit-code 1 -P src/preview.py -- frames high sample
python -B tools/encode.py high --sample
blender -b After-Rain-work.blend --disable-autoexec --python-exit-code 1 -P src/preview.py -- frames stone
python -B tools/encode.py stone
```

Choose `high`, `gates`, `short`, `west` or `stone`. Pass `--ffmpeg PATH` or `--font PATH` to the encoder if needed. Add `span=1-64` to the Blender export to limit the range. Repeat the same export after interruption. It verifies PNG structure and source fingerprints. Move an incomplete frame aside before retrying. A changed scene, exporter or sampling setup needs a fresh take. The raw intermediates lack visible credits. Use the credited print for sharing and provide access to the matching data.

[Export stills, panoramas and viewers](docs/release.md) · [Test results](docs/validation.md) · [Elevation](docs/elevation.md) · [Contributing](CONTRIBUTING.md)

## From Edinburgh to Oxford

[w1379’s Edinburgh Through the Lens](https://github.com/w1379/Edinburgh-Through-the-Lens) inspired this project from the outset. The first Oxford brief was adapted from [w1379’s published prompt](https://github.com/w1379/Edinburgh-Through-the-Lens/blob/main/docs/prompt.md). With the author’s permission, the [Oxford version](docs/prompt.md) is included under CC BY 4.0 with attribution.

本项目从一开始就受 w1379 的《Edinburgh Through the Lens》启发。最初的牛津提示词改写自作者公开的爱丁堡提示词。感谢作者同意我们在注明来源的前提下，将改写稿随项目开源。

## Reuse

Software, including the viewers, is [GPL-3.0-or-later](LICENSE). Original artwork, audio, writing and the adapted brief are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) where rights are held. Poly Haven assets are CC0. See [NOTICE](NOTICE.md) for the components, attribution and scope, [provenance](docs/provenance.md) for source records, and the rights review in [English](docs/review-en.md) or [中文](docs/review-zh.md) for the treatment of historical and modern features.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [corresponding geographic data and generation method](data/README.md) ship in both editions. Keep a working offer for the matching data with separately published media.

© Environment Agency copyright and/or database right 2022. All rights reserved. [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
