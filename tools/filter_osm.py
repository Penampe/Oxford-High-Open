# SPDX-License-Identifier: GPL-3.0-or-later
"""Project an OSM XML export to the minimal fields used by this scene.
Map data © OpenStreetMap contributors, ODbL 1.0.
https://www.openstreetmap.org/copyright
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FIELDS = {'node': ('id', 'lon', 'lat'), 'way': ('id',), 'relation': ('id',)}
TAGS = {'building', 'building:levels', 'highway', 'bridge', 'natural', 'waterway'}
def project(source, dest):
    source, dest = Path(source), Path(dest)
    if source.resolve() == dest.resolve():
        raise ValueError("Use a separate output file")
    original = ET.parse(source).getroot()
    assert original.tag == 'osm' and original.get('copyright') and original.get('license')
    clean = ET.Element('osm', {k: original.attrib[k] for k in ('version','copyright','attribution','license')})
    clean.set('generator','Oxford High Open / edited OSM extract')
    for ob in original:
        if ob.tag == 'bounds':
            clean.append(ob)
            continue
        if ob.tag not in FIELDS:
            continue
        row=ET.SubElement(clean,ob.tag,{k:ob.attrib[k] for k in FIELDS[ob.tag]})
        tags={t.get('k'):t.get('v') for t in ob.findall('tag')}
        for child in ob:
            if child.tag == 'tag' and child.get('k') in TAGS:
                ET.SubElement(row,'tag',k=child.get('k'),v=child.get('v'))
            elif child.tag == 'nd':
                ET.SubElement(row,'nd',ref=child.get('ref'))
            elif child.tag == 'member':
                role=child.get('role','')
                ET.SubElement(row,'member',type=child.get('type'),ref=child.get('ref'),role=role if role in ('outer','inner') else '')
        if 'building' in tags:
            label=tags.get('name',tags.get('addr:housename',tags['building']))
            if 'tower' in label.lower() or tags.get('oxford:tower')=='yes':
                ET.SubElement(row,'tag',k='oxford:tower',v='yes')
    ET.indent(clean,space=' ')
    ET.ElementTree(clean).write(dest,encoding='utf-8',xml_declaration=True)
if __name__=='__main__':
    project(*sys.argv[1:])
