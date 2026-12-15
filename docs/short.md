# After Rain　雨后的牛津

这支短片用了六个八秒镜头。完整工程的第四个场景保留了每帧相机位置、骑车动作、巷口铺石和环境声，整条高街仍在镜头外延伸。完整版已附影片 `After-Rain.mp4`，也可修改 04 场景后重新导出。下面的时间以影片第一帧为零。

| 秒 | 帧 | 机位 | 镜头和声音 |
| ---: | ---: | --- | --- |
| 0–8 | 1–256 | Magdalen Bridge | 28.5 mm 沿石栏前行，树枝退出画面，水声留在栏外。 |
| 8–16 | 257–512 | The High | 36 mm 朝向 Queen’s 圆顶，黄色雨衣从近处经过。轮胎和花鼓声由右向左，随距离衰减。 |
| 16–24 | 513–768 | South screen | 18.8 mm 从斜侧移向正门，视线落到门后的前院。伞面雨声与脚步靠近。 |
| 24–32 | 769–1024 | University College | 22.4 mm 沿主门轴线从拱下返回街道，车声与雨声逐渐变亮。 |
| 32–40 | 1025–1280 | Queen’s Lane | 25 mm 从巷内望向高街，经过石墙、窄路缘与路桩。 |
| 40–48 | 1281–1536 | Carfax | 48 mm 把视线从门洞抬向表盘，留下钟声的余音。 |

拍摄范围是建筑外部。第二镜头采用原创几何、轮组转动、曲柄和腿部两段逆运动学，动作已写入关键帧。其余行人保持静态。巷口两处加铺区域与路桩只在第四场景中出现。声音是按镜头设计的合成音效，未使用实地录音。三种材质状态未作气象或水文标定。

## Surface settings

The interactive comparison uses the same camera at frame 325. All three images share the overcast lighting. The presets change the water film, the exposed road grain, reflections, ripple marks, masonry roughness and strength of runoff stains. River water, lighting, figures and sound are independent. The clearing state is an artistic interpretation of partial drying.

Run in a writable project copy using Blender 5.3. Each command saves a separate working file and refuses to overwrite a previous one. The third command restores the default wet controls on a preset copy. Ordinary edits elsewhere are preserved. If one of the controlled nodes has been customized, the script stops without applying a preset.

```sh
blender -b Oxford-Open.blend --python-exit-code 1 -P tools/weather.py -- dry
blender -b Oxford-Open.blend --python-exit-code 1 -P tools/weather.py -- clearing
blender -b Oxford-clearing.blend --python-exit-code 1 -P tools/weather.py -- fresh
```

Use `tools/film.py -- surfaces` to render the three JPEGs in `Surfaces/`. The comparison and the gallery images are read locally by the guide. The slider changes the clipping boundary. It does not interpolate the renders.

## Making the short film

The source build first produces five scenes (master, 02, 03, 05, 06). Run `tools/film.py -- edit` on that base as described in the [README](../README.md). This adds scene 04 and saves `After-Rain-work.blend`. For the complete distribution, all six scenes are already available in `Oxford-Open.blend`. Keep `Rain.wav` next to the scripts' project root and the data files in place.

With the six-scene file open in background mode, use `tools/film.py -- scout rider` to review the cyclist. To print the entire film, run the following from the project root.

```sh
blender -b After-Rain-work.blend --disable-autoexec --python-exit-code 1 -P src/preview.py -- frames short
python -B tools/encode.py short
```

The exporter enables a shutter of 0.38 frame only for shot two, frames 257–512. It renders 1,536 individual 1920 × 1080 PNGs and mixes the Blender sound strips to 48 kHz stereo. The edit command created the sound from synthetic rain and the [foley generator](../tools/foley.py). The encoder adds the visible credits over the moving image. When changing scene or sound, keep the previous `proofs/frames/short` take separately. The base and short builds supply the camera tables used by the film guide.

[Open the camera atlas](../Oxford-Atlas.html) · [Credits](../NOTICE.md) · [Rebuilding the edition](release.md)
