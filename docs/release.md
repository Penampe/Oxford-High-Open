# Building and checking a release

Use a fresh writable **source** tree and keep the downloaded archives intact. The release has two entry points. The smaller archive can open the [camera atlas](../Oxford-Atlas.html) without a renderer. The complete archive adds the six-scene file, five credited films, the route player, the panorama player and the larger stills. Both include the [machine-readable data and transformation source](../data/README.md).

## Check a download first

Run one of the following from the extracted root with ordinary Python 3.11 or later, before generating any local output. Python assertions must be enabled. The base checks need only the standard library. NumPy adds independent terrain lookups.

```sh
python -B tools/release_audit.py
python -B tools/release_audit.py --complete
```

Use the second command when expecting the complete download. It requires the complete manifest, checks all five MP4 tracks, validates the credited page templates and checks the embedded panorama images and sound. Both commands reject unexpected files and links, apart from local Git state and Python cache files. The [registry](../tools/registry.py) defines the permitted paths. A checksum can detect a changed file. Verify the origin of the archive and its checksum separately.

## Reconstruct the scene

1. Follow the [build commands](../README.md) to create `Oxford-Open.blend` and its six-scene working successor `After-Rain-work.blend`. Keep the generated WAV files and camera tables.
2. For the distribution copy, use the cleaner below on the freshly generated uncompressed Blender 5.3 file. The cleaner checks the format, normalises resource separators and inspects the padding after the first NUL in the known file paths. It aborts on unrecognised residue. A separate check repeats this inspection inside the complete download. Never apply this operation to an artist’s working file. Reopen and verify the result.
3. Export the 40 camera records, then regenerate the derived data. The supplied data are unchanged by these commands.

```sh
python -B tools/sanitize.py --self-test
python -B tools/sanitize.py --film
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/avenues.py -P tools/clearance.py -P src/inspect_scene.py -- verify
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/register.py
python -B tools/guide_data.py --export
```

Optional exact comparison on the reference platform uses `blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/scene_signature.py -- verify`. Omit `-- verify` to print component hashes without requiring a match. See [test scope](validation.md).

## Render from the complete scene

The following commands export images into `proofs/` and `Surfaces/`. The still exporters do not save the scene. Use a working copy with no previous frames or photographs, or keep those outputs separately. The comparison shows dry, clearing and recently wet conditions on the same geometry.

```sh
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/gallery.py -- edition
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/west_stills.py
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/carvings.py
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/gallery.py -- exhibition
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/west_stills.py -- prints
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/film.py -- surfaces
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P tools/panoramas.py
```

For each of `high`, `gates`, `short`, `west` and `stone`, substitute its name for `high` in the following pair. Keep the exact same scene and exporter for a resumed take. The 12-frame test has its own `sample` option documented in the README. The encoder uses local FFmpeg with libx264, AAC and drawtext. No codec, font or executable is distributed in the project.

```sh
blender -b dist/Oxford-Open.blend --disable-autoexec --python-exit-code 1 -P src/preview.py -- frames high
python -B tools/encode.py high
```

Each take keeps its own capture description, stereo mix and verified PNG sequence under `proofs/frames/`. If encoding stops early, keep the incomplete `print.mp4` separately before retrying. The finished MP4 is only promoted after timing and sample checks. The credits appear over the final seven seconds. Never share an intermediate sequence without the appropriate notices and map data offer.

## Review files and rebuild the players

Check any new source, permission and attribution. Retain [w1379’s credit](prompt.md), review the [component notes](provenance.md) and update the [file list](../tools/registry.py) deliberately. Use the following mapping after inspecting the rendered plates. Work only in the maintainer copy.

| From | Destination |
| --- | --- |
| `proofs/gallery/`, 11 edition plates | `docs/images/` |
| `proofs/landmarks/`, 12 standard plates | `docs/images/`. Keep `library.jpg`, `parade.jpg` and `schools-front.jpg` in the render folder for the complete package. |
| `proofs/carvings/`, 17 plates | `docs/carvings/` |
| `proofs/export/` | `data/`, keeping its README. Check differences in camera records, coordinates and audit results. |

The atlas and guide use data and photographs from this edition. If editing the model, update the matching inputs in the tables, view titles, pictures and checks. Regenerate the manifests only after checking the changes.

```sh
python -B tools/atlas.py
python -B tools/walk.py
python -B tools/tour.py
python -B tools/guide_data.py
python -B tools/stream_audit.py
node tools/test_walk.cjs
python -B tools/inventory.py
```

The Node test uses no packages. For a separate browser pass install Playwright outside the source tree, make it available to Node and optionally set `BROWSER_EXE` to an installed Chromium browser. Run `node tools/test_browser.cjs atlas` in a source edition or `node tools/test_browser.cjs complete` with all media. This starts a headless browser with networking disabled. Set `QA_SHOTS` to an external directory only if you want screenshots. Use `tools/movie_check.py` in Blender for the separate [playback and PCM tests](validation.md).

## Package

Run from the reviewed working directory. Use a new output directory outside the source tree. Each call creates a fresh folder and a ZIP. The script checks the staged tree, member paths and CRCs. It prints the SHA-256 of the ZIP. Keep both hashes in a separate `SHA256SUMS.txt`. Source and complete trees share the same `SHA256SUMS`. The latter also has `MEDIA-SHA256SUMS`.

```sh
python -B tools/distribute.py --output ../release
python -B tools/distribute.py --output ../release --complete
```

Extract the actual ZIPs into empty folders and rerun the two checks at the top of this document. The complete tree additionally needs the browser, Blender and audio checks. Keep the Git repository limited to the clean source folder and publish the media as separate release assets.

## Before publishing

- Retain [the credits and component licences](../NOTICE.md). Check the Oxford prompt attribution, project origin, modifications, covered rights and visible notices in all output formats. Keep private correspondence, study files, reference photography, account data, binary dependencies and caches outside both packages.
- Offer the matching source with its ODbL data free of charge. Link that version alongside any separate public film, image or player. Verify that the files can actually be downloaded without signing in and that their hashes match. The map credit and the offer of corresponding data are separate steps.
- Identify AI assistance and use the applicable platform disclosure controls. Do not imply endorsement by an institution or by a reference author. Resolve any newly identified rights issue before release.
- A local package check has no publishing side effect. Public availability and links must be checked on the actual host.
