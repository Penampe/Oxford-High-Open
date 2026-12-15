# The High, from Examination Schools to the Covered Market · 沿街十二景

In Blender, choose **05 • The High | School to market**. The [twelve camera studies](../src/west.py) start at the Examination Schools, east of Queen’s College. West of Queen’s, look across the street between St Mary’s and Oriel, then follow the north side past Brasenose and Turl Street. Enter the Covered Market through Avenue 3 and look up at the clock.

在 Blender 中选择第 05 场景，按下方帧号跳转到各组镜头。路线从 The Queen’s College 以东的 Examination Schools 开始。往西，St Mary’s 和 Oriel College 隔街相望。沿北侧走过 Brasenose College 和 Turl Street，再从 Avenue 3 拐进 Covered Market。

## Buildings and sightlines · 建筑与视线

**1 · Examination Schools** — [schools.py](../src/schools.py)

The projecting wings frame a five-bay elevation. The model gives the tall mullioned windows and Venetian arch deep reveals. The three-gabled corner is a separate building. The next shot looks through the [Merton Street entrance screen](https://historicengland.org.uk/listing/the-list/list-entry/1047291) into the court.

临街两翼向前突出，中央拱门与成组石窗形成五开间。转角的三山墙建筑单独建模。第二镜从 Merton Street 一侧的石柱和铁栏之间望进内院。参见 [Oxford History 街景与旧照](https://www.oxfordhistory.org.uk/high/tour/south/077_082.html)。

**257 · University Church of St Mary the Virgin** — [stmary.py](../src/stmary.py)

The [north tower and spire](https://www.oxfordhistory.org.uk/high/tour/north/stmarys_church.html) rise behind the lower aisle and clerestory. The south porch has helical shafts, a vaulted recess, a broken pediment and a sculptural niche.

从东侧接近时，北塔的八角尖顶从侧廊和高窗之后露出。第 385 帧转向南门，可近看扭柱、拱顶、断开的弧形山花与雕像龛。两侧麦穗石瓶为模型原创，详见[石雕记录](carving.md)。门廊参考 [Robin Usher 的研究，图 4](https://www.oxoniensia.org/volumes/2015/Robin%20Usher.pdf#page=5)。

**513 · Oriel College** — [oriel.py](../src/oriel.py)

Across the High, the [High Street Building](https://www.oxfordhistory.org.uk/high/tour/south/095_101.html) has recessed arches, shallow curved windows and scrolled gables. Paired Doric columns flank the closed passage. The figures are simplified stone silhouettes.

教堂对面的楼群以凹入的底层拱窗、浅弧凸窗和卷涡山墙分层。关闭的门道两侧各立一对多立克柱，上部保留贝壳形华盖和概括的石雕轮廓。参见 [Historic England 1046662](https://historicengland.org.uk/listing/the-list/list-entry/1046662)。

**641 · Brasenose and Lincoln** — [westcolleges.py](../src/westcolleges.py)

At [Brasenose](https://www.oxfordhistory.org.uk/high/tour/north/024_031.html), four eastern gables and three western ones mark two building campaigns. Look back along St Mary’s Passage at the corner turret. Five narrow shop houses lead towards [Lincoln College Library](https://historicengland.org.uk/listing/the-list/list-entry/1047271), the former All Saints’ Church.

门塔以东四开间建于 1887 年，以西三开间建于 1911 年。经过五间狭窄店屋，到第 897 帧，可以看到 Turl Street 街角的圆拱窗、柱廊式钟亭与尖塔。[All Saints’ Church](https://www.oxfordhistory.org.uk/high/tour/north/allsaints_church.html) 自 1976 年起用作 Lincoln College Library。模型聚焦 High Street 沿线，学院深处的院落只保留局部体量。

**1025 · Covered Market** — [covered.py](../src/covered.py)

Behind the [classical shop row](https://www.oxfordhistory.org.uk/high/tour/north/market.html), four low passages line up with mapped footways. The arcade has paired stalls, cross aisles and glazed roof lanterns. The [city’s heritage assessment](https://www.oxford.gov.uk/downloads/file/691/oxford-covered-market-heritage-statement) shows the elevation on p. 15, plan on p. 18 and ironwork and clock on pp. 19–20.

临街山花与上下推拉窗之下有四个入口。第 1153 帧从 Avenue 3 进入，沿背靠背的摊位走向横向通道和吊钟。屋架与高窗用来表现由暗到明的光线变化。摊位布置、商品、北侧外壳与钟的位置为艺术推定。

**South side towards Carfax　高街南侧店铺** — [district.py](../src/district.py)

Look south between Alfred Street and Carfax. Plot widths guide the placement of doors, projecting signs and displays. [No. 131](https://www.oxfordhistory.org.uk/high/tour/south/131.html) illustrates how shopfronts changed over time. Trades, lettering and paint colours are fictional.

从 Alfred Street 往 Carfax 走，南侧店面随地块宽窄变化，门位、挑牌和橱窗逐户布置。店铺业态、文字和配色均属创作。

The [market display generator](../src/wares.py) gives fourteen shop bays along Avenue 3 their own doors, book spines, pottery, jars, striped awnings, trays and hanging flowers. The merchandise is made from geometry. The shops and painted lettering are imaginary. The [atlas](../Oxford-Atlas.html#images/arcade) links three views inside the passage to the High Street entrance.

Avenue 3 两侧的十四间铺面分别布置门窗、书架、茶具、吊篮、面包和蔬果。招牌使用通用业态名称。钟面与悬挂支架由几何图形构成，商户与钟的位置不代表现实经营状况。参见[高街图册](../Oxford-Atlas.html#images/market)。

## Scope · 范围

The [map extracts and terrain data](provenance.md) guide placement and scale. Roofs, carving and unseen elevations are approximations. The model covers street exteriors, selected courtyards and the market aisles. It omits full interiors. Reference photographs and third-party street imagery are excluded from the distribution.

建筑位置和体量参考地图与高程数据，屋顶、雕饰与背立面经过简化。可探索范围包括临街外景、部分庭院和市场通道，未复原完整室内。发布包不含参考照片或第三方街景影像。
