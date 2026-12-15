# Validation · Oxford High Open 0.5.0-rc.1

These are measurements on the local 0.5.0-rc.1 build, after writing a separate sanitized Blender file and reopening it in Blender 5.3.0. See [the elevation study](elevation.md) and [release checklist](release.md) for the boundaries of these checks.

| Check | Result |
| --- | --- |
| Model | 4,545 objects in the master scene. The complete file has 4,588 objects, 1,224 meshes and 6,225,405 polygons, counted once per mesh. It has 112 materials, 128 lights and 45 animation actions |
| Camera data | 28 stills, one 24 fps walk, one retimed route, two gate cameras, six short film cameras, twelve School to Market cameras and eight carving cameras (58 total) |
| Packed files | 27 Poly Haven images checked against SHA-256, three locally generated weathering maps and three synthesized stereo WAV files in the complete edition |
| Street | 1,801 samples at eight-frame intervals on the 24 fps master, about 920.61 m |
| Carriageway | 31,399 vertical probes, every 0.5 m across the central 8 m between stations −83 and 840. No unexpected ridges above 55 mm or dips below 60 mm |
| Main entrances | 105 centre points per gate at 0.25 m separation. Continuous support and 0.38 m horizontal clearance on the sampled axes |
| Gate shots | 896 poses, support and five clearance probes per pose, no flagged samples |
| Market and Schools | 950 positions on each of four paths into the market, 514 at the gate on Merton Street. No flagged support or clearance probes. No duplicate shells with replaced footprint IDs |
| School to Market | 1,536 camera centres, support and 0.34 m clearance in six directions, all passed. Twelve correct camera bindings and one full-length stereo strip |
| After Rain | Six camera bindings checked on reload, 1,536 frames and a synchronized sound strip. One keyframed bicycle and rider in shot 2 |
| Stone carving | 1,024 poses tested in seven directions for 0.21 m of clearance. Eight sight lines hit the intended architectural groups at mid-shot. All eight camera bindings verified. |
| Westward rise | 7.435 m maximum above the local eastern datum, calculated from five across-road samples per station |
| Software | Only the built-in font is used. The seven embedded text blocks are credits, documentation, the prompt and an asset register. No linked libraries, scripted drivers or auto-executing text modules. All verification and rendering scripts are external and opt-in |

## Rebuilding the same view

A clean source-only copy rebuilt all six scenes offline. On this system the six camera and grade tables, model audit, site anchors, 40-plate register and embedded guide data were identical after recomputation. The [camera register](../data/plates.json) links 11 master frames, 12 views from scene 05 and 17 analytical close-ups. It includes 40 poses even though some lenses are generated only for export.

The two builds also matched on the following checks. The first covers the design scripts and inputs. The second hashes selected content on reopening the binary, including mesh coordinates and connectivity, UVs, material assignments, object transforms, node settings, lights, lenses, keyframes, sign lettering, image colour spaces and embedded image and sound bytes.

| Check | SHA-256 |
| --- | --- |
| [Design inputs](../src/inputs.py) | `9f2d3afdadab77440fda2d38a6190283295b772c1ef51bc3739b9048fe500a07` |
| [Selected scene properties](../tools/scene_signature.py) | `ef3532ef418881b8c3c5a11e99fed479cf2f87ce5b102266344419c22853bb43` |

The comparison excludes some Blender state, such as editor layout, and does not imply identical binary or render files on other platforms. The [audit data](../data/audit.json) and [site controls](../data/anchors.json) are included for inspection.

## Movement

The timing comparison uses the same newly graded camera track for both versions. Compute distance from consecutive camera centres and angular travel from consecutive normalized viewing directions. Measure their change over a sliding 0.5 s interval. The values are maxima from those windows, sampled at 0.05 s intervals.

| Profile | Distance | Peak linear speed | Peak angular speed |
| --- | ---: | ---: | ---: |
| Former 120 s timing on this scene | 920.61 m | 10.86 m/s | 22.40°/s |
| 4,254 poses at 32 fps | 920.61 m | 7.89 m/s | 10.56°/s |

The first and last poses span 132.90625 s. Including the final frame, encoded playback lasts 132.9375 s. The short edit moves faster than a pedestrian. For pedestrian pace select the ten-minute master scene. The separate gate film samples the stair heights and filters the vertical movement over successive frames.

## Recheck

Run `src/inspect_scene.py -- verify` as described in the README. The additional command `blender -b Oxford-Open.blend --python-exit-code 1 -P tools/avenues.py -P tools/clearance.py -- verify` scans the passages and the road surface separately, including the edges of junctions that the camera does not cross. The code makes point and ray tests. It cannot certify arbitrary navigation, swept volumes, exact real-world dimensions or the accuracy of unseen sides. The site uses a simplified grade outside the street corridor. The low-density rear plots and the bridge approaches do not inherit a full terrain mesh.

`tools/movie_check.py` reloads one export in a new Blender session, verifies the frame count, frame rate, resolution and audio length, decodes five frames and checks the mixed PCM for stereo channels, clipping and silent seconds. Use the file stem and expected frame count as arguments, for example `-- Stone-Carving 1024` or `-- Oxford-Rain-32fps 4254`.

`python tools/stream_audit.py` tests the distribution’s MP4 sample counts, audio and video time bases, compressed access units and presentation intervals. A unique bitstream does not guarantee a visibly different image. Each of the new sequences was rendered from animated cameras.

## Films and players

The five exports cover 9,246 native images at 32 fps. They run for 288.9375 seconds in total. The maximum sample count is 40 with a relative noise threshold of 0.025. The lossless frame exporter checks the PNG dimensions and chunk CRCs. The movie encoder trims the last audio block to 1,500 samples per stereo channel per picture before AAC encoding. The MP4 check allows a small codec priming tolerance. The title panel covers the lower edge during the last seven seconds.

[The Node check](../tools/test_walk.cjs) exercises 40 images, 40 chapter buttons, 12 panoramas, audio controls, rain comparison, speed, frame stepping and plan motion with simulated DOM events. Angle interpolation takes the short arc. Poses jump at edit boundaries. Only the map arrow is interpolated.

[The optional browser test](../tools/test_browser.cjs) uses a local Chromium browser without network access. The atlas was checked at widths from 320 through 1,440 pixels, and the WebGL player was checked on desktop and mobile viewports. Browser playback and GPU projection are device-dependent. A device without WebGL falls back to the unfolded panorama.

The path tests cover absolute names, UTF-8 names and mixed Windows separators. They also insert stale bytes after the visible file name and check that the reader rejects them. The complete archive audit examines the known image, sound and render path fields inside the Blender file.

The archive audit checks hashes and file types, the OSM field selection, all three elevation arrays, seven licence or notice files, the viewer source and bundled data. These checks are useful for detecting unintended changes. They cannot establish ownership, permission for an undocumented input, physical accuracy or the availability of a public download.
