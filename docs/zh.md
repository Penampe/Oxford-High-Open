# 雨后的牛津 · 从 Magdalen Bridge 到 Carfax

[English overview](../README.md) · [中文审查记录](review-zh.md) · [Rights review](review-en.md)

从 Magdalen Bridge 出发，沿 High Street 向西走约 921 米，就到 Carfax。雨刚停，路灯和窗户的暖光映在石墙脚下的积水里。沿街走过 Examination Schools，右手边是 The Queen’s College 的圆顶门楼，街对面是 University College。

过了这两座学院，往北看是 University Church of St Mary the Virgin，往南看是 Oriel College。再往西，经过 Brasenose College 和 Lincoln College Library，就能看到 Covered Market 的入口。《School to Market》的镜头会从这里拐进 Avenue 3，穿过低矮的门洞，一直走到吊钟下。《High Street》的连续镜头则沿街走到 Carfax。

![沿 High Street 向西望向 Brasenose College](images/brasenose.jpg)

## 从哪里开始

- **只下源码也能看图。** 解压后打开根目录的 [Oxford-Atlas.html](../Oxford-Atlas.html)。图册按 12 个地点组织 40 张模型渲染图。点击地图选机位，点击图版放大，用左右键翻页。右侧显示每幅图的模型坐标、镜头朝向、俯仰角、焦距和来源。浏览仓库时，可直接看 [Magdalen Bridge](images/bridge.jpg)、[Covered Market 的拱廊](images/arcade.jpg)或[石雕图录](carving.md)。
- **看完整影片。** 在完整包中打开 `index.html`。章节按钮可跳到沿途建筑，箭头显示相机在平面图上的位置和朝向。支持 0.5、0.75、1 和 1.25 倍速。按“−1 帧”或“+1 帧”暂停并逐帧查看。放大图版后，点击“机位”进入图册中的对应位置。
- **环顾街区。** `Oxford-360.html` 包含 12 处固定机位的球形全景。拖动转向，滚轮缩放，按 [ 或 ] 换地点，按 0 复位。手动开启雨声和环境声。浏览器需要 WebGL 才能环视。缺少 WebGL 时会显示展开图。
- **自由行走。** 用 Blender 5.3 打开完整包的 `Oxford-Open.blend`，选择顶部场景菜单，按空格播放。小键盘 0 用来切换相机视图，离开相机后可选择“视图 → 导航 → 行走导航”。工程已打包材质、风化图和声音。无需启用脚本自动执行。修改前请另存工作副本。

## 五段影片和一条慢行路线

| 场景 | 影片与时长 | 可以留意的细节 |
| --- | --- | --- |
| 主场景 Oxford High Open | 工程内 24 fps，约 10 分钟 | 前 336 帧有 28 个取景。第 337 帧开始慢速西行，直到第 14737 帧。 |
| 02 · High Street | `Oxford-Rain-32fps.mp4` · 约 2 分 13 秒 | 从 Magdalen Bridge 到 Carfax 的连续镜头。第 1600 帧前后接近 Examination Schools。 |
| 03 · Through the gates | `Through-the-Gates.mp4` · 28 秒 | 走进 The Queen’s College 的 Front Quad。第 449 帧切到 University College 的 Main Quad，从门洞回到 High Street。 |
| 04 · After Rain | `After-Rain.mp4` · 48 秒 | [六个八秒镜头](short.md)。从第 257 帧起，留意 The Queen’s College 门前经过的骑车人。 |
| 05 · The High | `School-to-Market.mp4` · 48 秒 | [十二组街景](west.md)。第 513 帧看 Oriel College，第 1153 帧沿 Avenue 3 进入 Covered Market。 |
| 06 · Stone carving | `Stone-Carving.mp4` · 32 秒 | [八组石雕](carving.md)。每四秒换一处，从 Danby Gate 到 Oriel College。 |

五段影片均为 1920 × 1080，每秒 32 帧，共 9,246 帧。每帧由 Cycles 独立渲染，片尾叠加来源说明。播放器的变速与地图箭头的连续移动不会改动文件中的原始帧。雨、风、脚步、轮胎和钟声来自程序合成，声音以 48 kHz 立体声封装。请将影片、页面和图版目录一起保留。

## 怎样继续修改

源码包和完整包都附构建脚本、输入和[地理数据](../data/README.md)。请先在干净的副本中执行 `python -B tools/release_audit.py`，核对通过后再开始改动。按照[构建说明](../README.md)依次合成声音、生成基础工程、加入第 04 场景并检查。图册、全景、雨后对比和影片的导出见[发行说明](release.md)。

[相机表](../data/plates.json)中的 `01` 和 `05` 分别对应主场景和第五场景，斜线后是帧号。`plates` 开头的近景由 [stone_views.py](../src/stone_views.py) 给出，取运镜中点。对齐模型时，X 向东、Y 向北、Z 向上，地图显示时将 Y 取反。桥面和东侧河岸沿用美术设定的高程，向西逐步过渡到环境署数据拟合的街道坡度，详见[高程说明](elevation.md)。

可以自由探索临街外景、部分学院庭院和市场通道。室内只做了局部，背街建筑较简略，大部分人物保持静止。Magdalen College 的 Bodley and Garner Gate 上有读书人、制盘师和花枝，St Mary’s 南门廊两侧有麦穗石瓶。这些雕饰和 Covered Market 里的商户与商品都是为这个模型设计的。请勿将画面用于实地测量、通行判断或证明建筑现状。

![Bodley and Garner Gate 右侧壁龛内的制盘师，牛津版原创雕像](carvings/dial.jpg)

## 从爱丁堡到牛津

本项目自立项起就受 [w1379 的《Edinburgh Through the Lens》](https://github.com/w1379/Edinburgh-Through-the-Lens) 启发。第一份指令改写自作者公开的[爱丁堡提示词](https://github.com/w1379/Edinburgh-Through-the-Lens/blob/main/docs/prompt.md)。感谢作者同意我们在注明出处后，将[牛津改写稿](prompt.md)按 CC BY 4.0 随项目开源。

项目使用 AI 模型 6.3 Astra 辅助编程和创作。影片由 Blender Cycles 逐帧渲染。

代码采用 GPL-3.0-or-later，可授权的原创美术、声音、文字和提示词改写稿采用 CC BY 4.0。地图、高程与外部材质保留原有许可。各项许可和素材来源见[分项署名](../NOTICE.md)和[来源记录](provenance.md)。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。© Environment Agency copyright and/or database right 2022. All rights reserved. [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)。
