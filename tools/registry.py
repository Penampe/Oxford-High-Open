# SPDX-License-Identifier: GPL-3.0-or-later
"""Positive file list. Update deliberately when adding inputs to a release."""
VERSION='0.5.0-rc.1'
JPG_KEYS='bridge court queens univ main kerb cloister screen entrance mary aerial carfax schools quad porch oriel brasenose gate lincoln market avenue arcade clock'.split()
CARVINGS='danby magdalen schools viva caroline crown mary anne james porch madonna oriel kings allegory founder dial oxlip'.split()
PRINTS='Examination-Schools St-Mary Brasenose All-Saints New-Parade Covered-Market The-High University-College Magdalen-Bridge Front-Quad Queens-College'.split()
DATA='carving.csv gates.csv grade.csv pace.csv short.csv west.csv plates.json audit.json'.split()
LICENCES={
    'LICENSE':'0b383d5a63da644f628d99c33976ea6487ed89aaa59f0b3257992deac1171e6b',
    'LICENSES/CC-BY-4.0.txt':'d557539df68e771cc1eedcc91d13f70fca930e508d11eedcafa4b15db49e3744',
    'LICENSES/CC0-1.0.txt':'a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499',
    'LICENSES/Edinburgh-MIT.txt':'5b8c4f2c8071024088f91c75d5684d886ac0d410b9994eb66a8a3437c4752ebf',
    'LICENSES/ODbL-1.0.txt':'77d2692c3d64efdd4db18dce2407699baf62930e2b50d6e5ed90b48acf16b7c1',
    'LICENSES/OGL-UK-3.0.txt':'eb22384c866b63b513254ae3baff6b3bc7d001f559d03e02b6b8b83333a04806',
    'LICENSES/OSTN15-BSD-2-Clause.txt':'7fec3c2c73e8ee9a96ad8b746094564d1d750313cb31f10fc010affe9b40bad9',
}

def source():
    files=set('.gitattributes .gitignore README.md NOTICE.md CHANGELOG.md CONTRIBUTING.md Oxford-Atlas.html'.split())
    files.update(LICENCES)
    files.update('src/'+key+'.py' for key in '''
        anchors arbor bank bicycle build city college collegework covered crossing cut detail district eastgate
        editions evergreen examination_relief extension garden grade gutter hall hawksmoor inputs inspect_scene
        kernel levels market_sound marystatue niches oriel orielcarving passers patina planting preview punting
        rain rose rushes schools sculpt sound stmary stone_views survey swithun thresholds tower track univ_finish
        wares west westcolleges'''.split())
    files.update('tools/'+key+'.py' for key in '''
        atlas avenues carvings clearance cyclist distribute elevation_check elevation encode film filter_osm foley
        gallery guide_data inventory movie_check panoramas register registry release_audit sanitize
        scene_signature stream_audit tour verify walk weather west_stills'''.split())
    files.update('tools/'+f for f in 'atlas.html test_browser.cjs test_walk.cjs tour.html walk.html'.split())
    files.update('docs/'+key+'.md' for key in '''
        carving elevation prompt provenance release review-en review-zh short validation west zh'''.split())
    files.update('docs/images/'+key+'.jpg' for key in JPG_KEYS)
    files.update('docs/carvings/'+key+'.jpg' for key in CARVINGS)
    files.update('data/'+f for f in DATA+['anchors.json','guide.json','README.md'])
    files.update('ref/'+f for f in 'oxford.osm west.osm elevation.npz poly-assets.json sky.hdr'.split())
    for surface in 'asphalt bark brick lightwall rock slate soil walk wall'.split():
        for part in ('diff','rough','nor_gl'):
            if (surface,part)!=('soil','rough'):
                files.add(f'ref/{surface}_{part}.jpg')
    return files

def media():
    files=set(('Oxford-Open.blend Oxford-360.html index.html Rain.wav '
               'School-to-Market.mp4 Oxford-Rain-32fps.mp4 Stone-Carving.mp4 '
               'Through-the-Gates.mp4 After-Rain.mp4 proofs/Market.wav proofs/Foley.wav').split())
    files.update('proofs/'+key for key in DATA)
    for directory,keys in [('Surfaces',['dry','clearing','fresh']),
                           ('Plates',['library','parade','schools-front']),('Prints',PRINTS)]:
        files.update(directory+'/'+key+'.jpg' for key in keys)
    return files
