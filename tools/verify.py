# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline integrity and input-policy checks. No network calls."""
import ast,sys,zipfile
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from registry import LICENCES
def require(ok,what):
    if not ok:raise ValueError(what)
def digest(path):
    with path.open('rb') as stream:
        h=sha256()
        for buf in iter(lambda:stream.read(1024*1024),b''):
            h.update(buf)
    return h.hexdigest()
def elevation():
    # A fresh checkout can be checked without importing any external modules.
    arrays={
       'dtm':((650,1300),'<f4','86c9785d30592ef252b8b576e431fc3066e1b7a3ab969eee8fa16ad441b90049'),
       'dsm':((650,1300),'<f4','4dcfdd1dc92a2235adc288f8dc99a7beaaedf4b0c86a48b6c6da10283b331a59'),
       'transform':((6,2),'<f8','496d06731bb5679249644bb7feed672a51a89491d43d7048a8972d15e0c82c40')}
    with zipfile.ZipFile(root/'ref/elevation.npz') as z:
        require(sorted(z.namelist())==sorted(k+'.npy' for k in arrays),'Terrain members')
        for k,(shape,kind,h) in arrays.items():
            member=z.getinfo(k+'.npy')
            require(member.file_size<4000000,k)
            data=z.read(member)
            require(data[:8]==b'\x93NUMPY\x01\x00',k)
            start=10+int.from_bytes(data[8:10],'little')
            require(10<start<4096,k)
            header=ast.literal_eval(data[10:start].decode('ascii').strip())
            require(header==dict(shape=shape,descr=kind,fortran_order=False),k)
            require(sha256(data[start:]).hexdigest()==h,k)
    try:
        import numpy
    except ModuleNotFoundError:
        print('Elevation arrays and transform verified. Install NumPy for additional point samples.')
    else:
        import runpy
        runpy.run_path(str(root/'tools/elevation_check.py'))['check']()

def verify():
    manifest=json.loads((root/'ref/poly-assets.json').read_text('utf-8'))
    files=set()
    for group in manifest['assets']:
        require(group['license']=='CC0-1.0',group['id'])
        for item in group['files']:
            path=root/item['path']
            require(path.resolve().parent==root/'ref' and not path.is_symlink(),str(path))
            require(path.stat().st_size==item['bytes'] and digest(path)==item['sha256'],path.name)
            require(item['source_url'].startswith('https://dl.polyhaven.org/'),path.name)
            files.add(path.name)
    require(len(files)==27 and len(manifest['assets'])==10,'Asset count')
    require(all(b'Adobe Systems Incorporated' not in (root/'ref'/name).read_bytes() for name in files),'Review embedded profiles')
    require({p.name for p in (root/'ref').iterdir()}==files|{'poly-assets.json','oxford.osm','west.osm','elevation.npz'},'Unexpected item in ref')
    elevation()
    n=0
    for name in ['oxford','west']:
        data=ET.parse(root/('ref/'+name+'.osm')).getroot()
        require('opendatacommons.org/licenses/odbl/1-0' in data.get('license',''),name)
        require('OpenStreetMap' in data.get('copyright',''),name)
        for obj in data:
            if obj.tag=='bounds':continue
            n+=1
            require(obj.tag in ('way','relation','node'),obj.tag)
            require(set(obj.attrib)<= {'id','lat','lon'},'Unexpected metadata')
            for child in obj:
                require(child.tag in ('tag','member','nd'),child.tag)
                if child.tag=='tag':
                    require(child.get('k') in {'building','building:levels','natural','waterway','bridge','highway','oxford:tower'},child.get('k'))
                    require(re.fullmatch(r'[0-9a-zA-Z_ .;-]+',child.get('v','')) is not None,'Check free text')
    scripts=sorted((root/'src').glob('*.py'))+sorted((root/'tools').glob('*.py'))
    for script in scripts:
        src=script.read_text('utf-8')
        require(src.startswith('# SPDX-License-Identifier: GPL-3.0-or-later'),script.name)
        ast.parse(src,filename=script.name)
    for viewer in ('tools/tour.html','tools/atlas.html','tools/walk.html','tools/test_walk.cjs','tools/test_browser.cjs'):
        require('SPDX-License-Identifier: GPL-3.0-or-later' in (root/viewer).read_text('utf8')[:100],viewer)
    for name,checksum in LICENCES.items():
        require(digest(root/name)==checksum,'Licence or notice changed: '+name)
    seen=set()
    for name in ('SHA256SUMS','MEDIA-SHA256SUMS'):
        checks=root/name
        if name=='MEDIA-SHA256SUMS' and not checks.exists():continue
        require(checks.is_file() and checks.stat().st_size>0,'Missing '+name)
        for entry in checks.read_text('utf8').splitlines():
            expected,rel=entry.split('  ',1)
            path=(root/rel).resolve()
            require(path not in seen and path.is_relative_to(root) and digest(path)==expected,rel)
            seen.add(path)
        print(name,'OK')
    print('Verified',len(files),'assets,',n,'OSM records,',len(scripts),'scripts and 7 licence and notice files')
if __name__=='__main__':
    verify()

