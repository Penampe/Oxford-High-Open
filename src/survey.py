# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
import xml.etree.ElementTree as et, math, json,os
from pathlib import Path
base=Path(__file__).resolve().parent.parent
root=et.parse(base/'ref/oxford.osm').getroot()
root.extend(et.parse(base/'ref/west.osm').getroot())
def tags(w):return {t.get('k'):t.get('v') for t in w.findall('tag')}
nodes={w.get('id'):((float(w.get('lon'))+1.246)*69060,(float(w.get('lat'))-51.752)*111260) for w in root.findall('node')}
ways={int(w.get('id')):([nodes[n.get('ref')] for n in w.findall('nd')],tags(w)) for w in root.findall('way')}
def desc(ps):return ' '.join('%d,%d'%tuple(p) for p in ps)
def bbox(ps):return tuple((min(a),max(a)) for a in zip(*ps))
