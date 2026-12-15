# 开源前的权利核查

**0.5.0-rc.1　2026 年 12 月 14 日**

[English version](review-en.md) · [分项署名与许可](../NOTICE.md)

本记录覆盖本版源码、模型、合成声音、图版、影片和离线网页。核查以发行包实际提供的内容、生成过程和可查资料为限。项目使用 AI 模型 6.3 Astra 辅助编程和创作。本项目的许可仅涵盖贡献者有权许可的内容。涉及第三方作品时，仍须遵守相应的授权条款。

## 提示词从哪里来

牛津项目自立项起就受 [w1379 的《Edinburgh Through the Lens》](https://github.com/w1379/Edinburgh-Through-the-Lens) 启发。首份创作指令改写自作者公开的[爱丁堡提示词](https://github.com/w1379/Edinburgh-Through-the-Lens/blob/main/docs/prompt.md)，另见 [B 站原帖](https://www.bilibili.com/opus/1280909438421565478)。

作者同意使用、修改和公开其分享的提示词，也同意把改写稿随牛津项目开源，许可可由本项目选择，条件是注明来源。我们选择 CC BY 4.0，在[牛津版创作提示词](prompt.md)标明作者、原文和改动，公开创作部分，略去运行安排。私信和截图留作非公开的授权凭据。作者对文字的同意以该提示词为限。

上游的[许可说明](https://github.com/w1379/Edinburgh-Through-the-Lens/blob/main/THIRD_PARTY.md)把原创代码和配套文档文字列为 MIT，把原创场景、美术和影片列为 CC BY 4.0。本包同时保留[上游 MIT 声明](../LICENSES/Edinburgh-MIT.txt)。本次文件核查未发现移植的上游程序、场景、测绘数据、音乐或影片帧。历史版本没有完整的提交记录，无法证明每个细节的独立创作过程。

## 英国建筑和雕塑

英国《1988 年版权、外观设计和专利法》[第 4 条](https://www.legislation.gov.uk/ukpga/1988/48/section/4)涵盖建筑作品、雕塑等艺术作品。[第 16 条第 3 款](https://www.legislation.gov.uk/ukpga/1988/48/section/16)涉及直接或间接使用作品的全部或实质性部分。[第 17 条第 2 款](https://www.legislation.gov.uk/ukpga/1988/48/section/17)涵盖以物质形式复制作品及电子存储，第 3 款还明确列举了艺术作品从二维到三维、从三维到二维的复制。三维实物到数字模型的判断需要结合一般复制规则、取用了什么表达以及保护期来分析。

[第 62 条](https://www.legislation.gov.uk/ukpga/1988/48/section/62)第 1 款分别规定建筑以及符合永久设置和场所条件的雕塑、建筑模型和艺术工艺品。这里的“建筑模型”属于可被表现的对象。第 2 款列举制作图形作品、照片、影片和广播其视觉图像，第 3 款允许向公众发行或传播据此合法制作的成果。本项目不以这条规定作为制作、提供可编辑三维复刻件或发布能够生成这些复刻件的脚本的依据，也不援引[第 29 条](https://www.legislation.gov.uk/ukpga/1988/48/section/29)的非商业研究或私人学习合理处理例外支持公开发行。

[第 12 条](https://www.legislation.gov.uk/ukpga/1988/48/section/12)的一般保护期以作者去世当年年底起算七十年，作者身份、特殊作品和[旧法衔接](https://www.legislation.gov.uk/ukpga/1988/48/schedule/1)会影响判断。建筑落成年份本身不能说明后加雕饰、修复中新形成的独创表达或相关摄影作品的权利状态。修复是否产生新的可保护表达也需要个案判断。因此采取了以下设计调整。

| 部位 | 资料与处理 |
| --- | --- |
| Magdalen College 的 Bodley and Garner Gate | [学院公告](https://www.magd.ox.ac.uk/news/restoration-project-underway-for-historic-bodley-and-garner-gate/)和[石雕师的工作记录](https://www.gabrielpalcic.co.uk/statuary)涉及近年的石件修补和更换。本版舍弃实景的三尊人物，改用读书人、制盘师和花枝。门楼上的盾饰采用原创植物纹。 |
| University Church of St Mary the Virgin 南门廊 | [Robin Usher，第 12 页注 21 附近](https://www.oxoniensia.org/volumes/2015/Robin%20Usher.pdf#page=6)区分了 1895 年更换的圣母子像与 1970 年代的山花天使。保留独立塑造的圣母子题材，用麦穗石瓶替代两侧天使，并使用原创花饰和叶形柱头。 |
| 其他学院雕像与 Examination Schools 浮雕 | 以历史题材和服饰类型为线索，独立构造人物姿态、衣褶、表情、群像与陈设。依据见[逐件记录](carving.md)。这些历史研究无法为每一处现存修补提供完整的权利链。 |
| Covered Market 及沿街店面 | 货架、商品、钟面和支架由几何图形生成，招牌采用通用业态名称。机构与地点名称用于说明地理位置。授权不包含第三方商标、校徽、背书或肖像权。 |

对上述替代件，源码中的旧生成路径及公开工程中的对应模型均已替换。近景、街景、影片、全景都从同一新版场景生成。后续如引入新的精细复刻，请按具体部件确认许可、保护期或独立设计依据。

## 地图、影像和模型输入

早期私人研究浏览过地图、街景、地球影像和摄影资料。参考影像、地图瓦片、相机导出和从这些服务取得的三维网格均排除在发布包之外。[桥梁与道路控制点](../data/anchors.json)、河岸、门楼和市场入口可按[地理来源记录](provenance.md)从本包的 OSM 输入核对。镜头、路幅、树列和未测得的建筑细节含创作估计。历史手工调整缺少逐项日志，不能仅凭包中没有参考图就断言过去使用资料的方式全部符合平台条款。后续避免从受限影像提取或描摹数据，参见 [Google 地理产品使用指南](https://about.google/brand-resource-center/products-and-services/geo-guidelines/)。

| 内容 | 发行安排 |
| --- | --- |
| 脚本与离线播放器 | [GPL-3.0-or-later](../LICENSE)。提供源代码。Blender、驱动、FFmpeg、浏览器及其他运行时由使用者另行安装。 |
| 原创模型、美术、文字、声音及对渲染结果享有的权利 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。保留作者、项目、来源和许可，说明修改。原提示词另保留 w1379 署名。 |
| 地图及可还原的派生地理数据库 | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。两种下载包都附编辑后的 XML、导览数据、相机表、地形剖面和生成方法。 |
| 英国环境署高程 | © Environment Agency copyright and/or database right 2022. All rights reserved. [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)。单独提供原始裁窗，保留[坐标转换网格声明](../LICENSES/OSTN15-BSD-2-Clause.txt)。 |
| 材质与天空 | [Poly Haven](https://polyhaven.com/license) 的十组 CC0 素材共 27 个文件，逐项比对摘要，见[登记表](../ref/poly-assets.json)。排除了带额外版权配置文件的土壤粗糙度图。三张建筑雨痕图由模型生成。 |

音轨为程序合成。公开渲染使用原生 Cycles，交付包不含本地试验用的专有增强程序、动态库或其输出。可执行脚本保存在源码中，工程内文本不自动执行。

## 发布时仍需完成的动作

将[同版源码与机器可读的地理数据](../data/README.md)随完整包免费提供。对单独上传的影片、图像或网页，在发布说明中提供相同版本的可访问下载链接，并在未登录状态验证。只写地图署名无法替代 [ODbL 第 4.6 条](https://opendatacommons.org/licenses/odbl/1-0/)的对应数据提供安排。署名版式另见 [OSMF 指南](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)。

在适用的中国网络信息传播服务发布生成合成内容时，按[《人工智能生成合成内容标识办法》第十条](https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm)主动声明并使用平台标识功能。保留适用的既有标识。工程、页脚和片尾中的说明不能替代平台操作。

本记录说明工程处理与尚存的不确定性。它不能保证全球所有用途均已获得法律许可。分项声明和引用格式见 [NOTICE](../NOTICE.md)。
