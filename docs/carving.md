# Looking up on the High · 石雕图录

**06 · Stone carving** runs for 32 seconds. Each shot lasts 128 frames. Click a title for the rendered plate. The extra views explore details hidden from the street. All seventeen images come from this model. Open the [map and 40-plate atlas](../Oxford-Atlas.html) to find each virtual camera. The documentary links are for comparison only.

| First frame | Place | What to look for |
| --- | --- | --- |
| 1 | [Danby Gateway](carvings/danby.jpg) | Raised ruff, curled hair, folds drawn across the waist. [The founder’s bust](carvings/founder.jpg) is higher up. |
| 129 | [Magdalen College](carvings/magdalen.jpg) | A reader holds an open codex. Compare the [dial maker](carvings/dial.jpg) opposite and the [oxlip panel](carvings/oxlip.jpg) above the arch. This is an invented group. |
| 257 | [Examination Schools](carvings/viva.jpg) | Seen from behind, the candidate stands between two desks. [Both panels](carvings/schools.jpg) show the change in scale and posture at the conferral of degrees. |
| 385 | [The Queen’s College](carvings/caroline.jpg) | [Caroline’s crown](carvings/crown.jpg) against the inner court. Look along the roof for [one of six allegorical figures](carvings/allegory.jpg). |
| 513 | [University College, Radcliffe Quad](carvings/mary.jpg) | Mary II holds the orb higher. The hem follows a sweeping diagonal. |
| 641 | [University College, Main Quad](carvings/anne.jpg) | Anne’s empty grip. Inside the gate, turn round to find [James II](carvings/james.jpg). |
| 769 | [University Church of St Mary the Virgin](carvings/madonna.jpg) | A small blessing hand and a shell hood. Wheat urns now flank the historic subject. [The entire porch](carvings/porch.jpg) places the group above the broken pediment. |
| 897 | [Oriel College](carvings/oriel.jpg) | A tailored coat with short lapels inside the shell canopy. Compare [the two kings](carvings/kings.jpg) either side of the bay. |

![The south porch of St Mary’s](carvings/porch.jpg)

## Sources and interpretation

- **Danby Gate**. The two kings are Charles I and Charles II. The bust represents Henry Danvers, Earl of Danby. See [the Metropolitan Museum bulletin, p. 25](https://resources.metmuseum.org/resources/metpublications/pdf/The_Metropolitan_Museum_of_Art_Bulletin_v_29_no_4_December_1970.pdf#page=25) and [Historic England](https://historicengland.org.uk/listing/the-list/list-entry/1320345).
- **Bodley and Garner Gate**. [Magdalen College](https://www.magd.ox.ac.uk/news/restoration-project-underway-for-historic-bodley-and-garner-gate/) and [a contemporary carver’s account](https://www.gabrielpalcic.co.uk/statuary) record recent restoration. The three real statues are omitted. The [new group](../src/niches.py) links learning, time and botany. The reader and dial maker have different head angles, gestures and props. Leaves grow through an oval frame in the central niche. The shields carry a flowering stem. These are original designs for the model.
- **Examination Schools**. The [historical account quoting an 1882 description](https://www.oxfordhistory.org.uk/high/tour/south/077_082.html) and [sculpture inventory](https://vanderkrogt.net/statues/object.php?record=gbse151&webpage=ST) identify an oral examination and the conferral of degrees. In [the relief model](../src/examination_relief.py) the number of figures, dais, furniture, costumes, order and gestures are artistic choices.
- **Queen’s**. [The college map](https://www.queens.ox.ac.uk/visiting-the-college/college-map/) identifies Caroline under the cupola. [The sculpture catalogue](https://statues.vanderkrogt.net/object.php?record=gbse148&webpage=ST) gives the subjects for the roof groups. The crowns, emblems and instruments are freely interpreted.
- **Univ**. The college’s [two queens](https://www.univ.ox.ac.uk/news/two-queens-univ/) distinguish Anne, installed in 1709, from Mary II, installed in 1719. The absent sceptre and [James II’s missing right hand](https://www.univ.ox.ac.uk/college_building/main-quad/) are deliberate.
- **St Mary’s**. [Robin Usher, note 21](https://www.oxoniensia.org/volumes/2015/Robin%20Usher.pdf#page=6) discusses replacements to the 1637 porch, including nineteenth-century work on the Madonna and twentieth-century angels. The [model of the Madonna and Child](../src/marystatue.py) uses independently drawn sections, poses and drapery. The actual pediment angels date to the 1970s. The model replaces both attendants with vases of wheat. The lower ornaments and column heads use plant motifs. These departures are deliberate.
- **Oriel**. The [college’s account](https://www.oriel.ox.ac.uk/about/the-rhodes-legacy/), [commission report](https://www.oriel.ox.ac.uk/wp-content/uploads/2023/06/oriel_rhodes_commission_full_report-CC.pdf#page=36) and [Henry Alfred Pegram biography](https://sculpture.gla.ac.uk/mapping/public/view/person.php?id=msib2_1203031770) inform the seven street figures. [The group](../src/orielcarving.py) distinguishes secular, royal and ecclesiastical dress. Likenesses, order and insignia are approximate. The rear figures are simpler.

## 改写的细节

门楼三龛的读书人、制盘师、花枝和植物盾饰均为本项目原创。教堂南门保留圣母子题材，山花上的两位天使换成麦穗石瓶，柱头和托座用卷叶花饰。请将这些图版作为模型的制作记录引用。历史建筑的实况与修复年代以文献和现场资料为准。

## Editing

[Shared figure construction](../src/sculpt.py) uses profiled sections, connected cloth surfaces, tube sweeps and smaller attached parts. [Camera positions](../src/stone_views.py) use local architectural coordinates. Heights are adjusted to the street grade. The meshes share the building collections and may intersect at the cuffs, plinths or fittings. They suit architectural rendering. For fabrication, isolate parts, resolve intersections and check the resulting solids separately.

[Scope of rights](../NOTICE.md) · [Back to the project](../README.md)
