# Rights review for the open release

**Oxford High Open 0.5.0-rc.1 · Reviewed 14 December 2026**

[中文审查记录](review-zh.md) · [Credits and licences](../NOTICE.md)

This review covers the source code, models, synthesised sound, stills, films and offline pages in this edition. Our findings are limited to the files distributed, the way we made them and the records available to us. We used 6.3 Astra for AI assistance with programming and creative work. Contributors can license only the rights they hold. Third-party works remain subject to their own terms.

## Where the prompt came from

[w1379’s Edinburgh Through the Lens](https://github.com/w1379/Edinburgh-Through-the-Lens) inspired this project from the outset. We adapted the first Oxford brief from the author’s [published Edinburgh prompt](https://github.com/w1379/Edinburgh-Through-the-Lens/blob/main/docs/prompt.md). See also the [original post on Bilibili](https://www.bilibili.com/opus/1280909438421565478).

The author gave us permission to use, modify and publish the prompt, including the full adapted text with the Oxford project under a licence of our choice, with attribution. We chose CC BY 4.0. The [Oxford brief](prompt.md) credits the author, links to the original and describes the changes. It reproduces the creative instructions and omits account and scheduling details. We keep the correspondence and screenshots private as evidence of permission. That permission covers the prompt alone.

The [upstream licensing notes](https://github.com/w1379/Edinburgh-Through-the-Lens/blob/main/THIRD_PARTY.md) place the original code and accompanying documentation under MIT and the original scene, artwork and films under CC BY 4.0. We include the [upstream MIT notice](../LICENSES/Edinburgh-MIT.txt). Our file review found no imported Edinburgh code, scenes, survey data, music or film frames. The early development history is incomplete, so we cannot document the independent creation of every detail.

## Buildings and sculpture in the UK

[Section 4](https://www.legislation.gov.uk/ukpga/1988/48/section/4) of the Copyright, Designs and Patents Act 1988 includes works of architecture and sculpture among artistic works. Under [section 16(3)](https://www.legislation.gov.uk/ukpga/1988/48/section/16), a restricted act can concern the whole work or a substantial part of it, directly or indirectly. [Section 17(2)](https://www.legislation.gov.uk/ukpga/1988/48/section/17) covers reproduction in any material form, including electronic storage. Subsection (3) expressly includes copying an artistic work from two dimensions into three and vice versa. For a digital model of a physical three-dimensional object, the assessment also turns on the general copying rules, the expression reproduced and the term of protection.

[Section 62(1)](https://www.legislation.gov.uk/ukpga/1988/48/section/62) covers buildings. It also covers sculptures, models for buildings and works of artistic craftsmanship permanently situated in a public place or on premises open to the public. Here, a “model for a building” is one of the subjects that may be depicted. Subsection (2) lists making a graphic work, photograph or film and broadcasting a visual image. Under subsection (3), material lawfully made under this provision may be issued in copies or communicated to the public. We do not rely on section 62 to make or distribute editable 3D replicas or to publish scripts that generate them. We also do not rely on the fair dealing provisions for non-commercial research or private study in [section 29](https://www.legislation.gov.uk/ukpga/1988/48/section/29) to justify public distribution.

The general term under [section 12](https://www.legislation.gov.uk/ukpga/1988/48/section/12) runs for 70 years from the end of the calendar year in which the author dies. Authorship, special categories of work and [transitional rules](https://www.legislation.gov.uk/ukpga/1988/48/schedule/1) can affect the calculation. A building’s completion date alone cannot establish the status of later carvings, original contributions made during restoration or photographs of the building. Whether a restoration adds protectable expression requires an individual assessment.

| Feature | Evidence and design decision |
| --- | --- |
| Bodley and Garner Gate, Magdalen College | The [college’s announcement](https://www.magd.ox.ac.uk/news/restoration-project-underway-for-historic-bodley-and-garner-gate/) and [a carver’s account](https://www.gabrielpalcic.co.uk/statuary) document recent repairs and replacement stonework. We omitted the three figures on the actual gate and designed a reader, a dial maker and a flowering stem for the niches. The shields carry original botanical motifs. |
| South porch, University Church of St Mary the Virgin | [Robin Usher, p. 12, near note 21](https://www.oxoniensia.org/volumes/2015/Robin%20Usher.pdf#page=6) distinguishes the Madonna and Child replaced in 1895 from the pediment angels of the 1970s. We modelled our own interpretation of the Madonna and Child, replaced the angels with urns of wheat and designed floral ornaments and foliate capitals. |
| Other college statues and the Examination Schools reliefs | Historical subjects and period dress guided the designs. We developed the poses, drapery, expressions, groupings and furnishings independently. The [carving catalogue](carving.md) records the evidence for each group. The historical sources cannot establish a complete chain of rights for every surviving repair. |
| Covered Market and shopfronts | The shelves, goods, clock face and bracket are generated from geometry. Signs describe generic trades. We use institutional and place names to identify locations. The project grants no rights in third-party trade marks, college arms or personal likenesses and implies no endorsement. |

We replaced both the generation code and the corresponding models in the distributed project. Close-ups, street views, films and panoramas all come from the revised scene. Before adding a detailed replica, check the permission, copyright term or evidence of independent design for that particular feature.

## Maps, imagery and inputs

Early private research included maps, street-level views, globe imagery and photographs. The archives exclude reference images, map tiles, camera exports and 3D meshes from those services. The [bridge and road control points](../data/anchors.json), riverbanks, gates and market entrances can be checked against the supplied OpenStreetMap inputs using the [source records](provenance.md).

Camera positions, road widths, tree lines and unmeasured architectural details include artistic estimates. We lack a complete log of earlier manual adjustments. The absence of reference images from the archives cannot establish that every past use complied with the relevant platform terms. Avoid extracting or tracing data from restricted imagery. See [Google’s geographical product guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/).

| Component | Terms and distribution |
| --- | --- |
| Scripts and offline players | [GPL-3.0-or-later](../LICENSE). Source code is included. Users install Blender, drivers, FFmpeg, a browser and other runtime dependencies separately as needed. |
| Original models, artwork, text, sound and the contributors’ rights in renders | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the author, project, source and licence credits and identify changes. Retain w1379’s credit for the original prompt. |
| Maps and recoverable derivative geographic databases | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Both downloads include the edited XML, guide data, camera tables, terrain profiles and generation method. |
| Environment Agency elevation data | © Environment Agency copyright and/or database right 2022. All rights reserved. [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The original grid crop is supplied separately. Keep the [coordinate transformation grid notice](../LICENSES/OSTN15-BSD-2-Clause.txt). |
| Materials and sky | We checked the digests of 27 files from ten [Poly Haven](https://polyhaven.com/license) CC0 assets against the [asset register](../ref/poly-assets.json). We excluded a soil roughness map that contained an additional copyrighted colour profile. The model generates three rain-streak masks for the masonry. |

The soundtracks are synthesised. The release uses native Cycles renders. We excluded the proprietary enhancement software tested locally, its dynamic libraries and its output. Executable scripts are in the source tree. Embedded text in the Blender project does not run automatically.

## When publishing

Provide the [matching source and machine-readable data](../data/README.md) free of charge alongside the complete edition. For films, images or pages shared separately, link to the same version in the description and test the download while signed out. The data offer required by [section 4.6 of the ODbL](https://opendatacommons.org/licenses/odbl/1-0/) is separate from map attribution. See the [OpenStreetMap Foundation attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines) for placement.

On Chinese online content services to which the rules apply, declare AI-generated or synthetic content and use the platform’s labelling feature under [Article 10 of the measures on labelling AI-generated and synthetic content](https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm). Retain applicable existing labels. Disclosures in the project, page footers and film credits do not replace the platform declaration.

This record describes our decisions and the remaining uncertainties. It cannot guarantee clearance for every use in every jurisdiction. See [NOTICE](../NOTICE.md) for component terms and suggested credits.
