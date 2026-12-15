# SPDX-License-Identifier: GPL-3.0-or-later
"""Check a freshly extracted release offline. Test before generating output.
Checks integrity relative to the supplied manifests, not authorship or title.
"""
from pathlib import Path, PurePosixPath
import re, sys, base64, struct, wave, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import verify, require
from registry import source,media
from guide_data import check as check_data
from stream_audit import check as check_movie
from editions import FILMS
from sanitize import verify_paths,test_fields

root=Path(__file__).resolve().parents[1]
def listed(index):
    lines=(root/index).read_text('utf8').splitlines()
    result=set()
    for line in lines:
        entry=re.fullmatch(r'[0-9a-f]{64}  ([\w./-]+)',line)
        require(entry,line[:100])
        rel=entry[1]
        p=PurePosixPath(rel)
        require(p.as_posix()==rel and not p.is_absolute() and '..' not in p.parts,rel)
        require(rel.casefold() not in result,rel)
        result.add(rel.casefold())
    return {line[66:] for line in lines}

def dimensions(jpg):
    require(jpg[:2]==b'\xff\xd8' and jpg[-2:]==b'\xff\xd9','Invalid JPEG')
    pos=2
    while pos+8<len(jpg):
        require(jpg[pos]==255,'Invalid JPEG marker')
        marker=jpg[pos+1]
        if marker in {0xc0,0xc1,0xc2}:
            h,w=struct.unpack_from('>HH',jpg,pos+5)
            return w,h
        n=struct.unpack_from('>H',jpg,pos+2)[0]
        require(n>=2,'Unexpected segment length')
        pos+=2+n
    raise ValueError('JPEG dimensions missing')

def tour_check():
    text=(root/'Oxford-360.html').read_text('utf8')
    source_text=(root/'tools/tour.html').read_text('utf8')
    first,tail=source_text.split('__PANORAMAS__')
    between,last=tail.split('__SOUND__')
    require(text.startswith(first) and text.endswith(last),'Tour shell')
    images,audio=text[len(first):-len(last)].split(between,1)
    pictures=json.loads(images)
    require(len(set(pictures))==len(pictures)==12,'Panorama list')
    for encoded in pictures:
        jpg=base64.b64decode(encoded,validate=True)
        require(dimensions(jpg)==(4096,2048),'Panorama size')
    require(base64.b64decode(audio,validate=True)==(root/'Rain.wav').read_bytes(),'Panorama sound')
    print('Panorama bundle matches local template, 12 distinct images and sound')

def check():
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    full=(root/'MEDIA-SHA256SUMS').is_file()
    require(full or '--complete' not in sys.argv,'Missing media manifest')
    names=listed('SHA256SUMS')
    require(names==source(),'Source file list differs from registry: '+str(sorted(names^source())))
    expected=names|{'SHA256SUMS'}
    require({'LICENSE','NOTICE.md','docs/review-en.md','docs/review-zh.md','docs/carving.md','tools/release_audit.py',
             'ref/oxford.osm','ref/west.osm','ref/elevation.npz'}<=expected,'Source coverage')
    for folder,num in [('images',23),('carvings',17)]:
        require(sum(f.startswith('docs/'+folder+'/') and f.endswith('.jpg') for f in expected)==num,folder)
    if full:
        contents=listed('MEDIA-SHA256SUMS')
        require(contents==media(),str(contents^media()))
        expected|=contents|{'MEDIA-SHA256SUMS'}
    actual=set()
    for p in root.rglob('*'):
        relative=p.relative_to(root)
        if relative.parts[0]=='.git':continue
        require(not p.is_symlink() and not getattr(p,'is_junction',lambda:False)(),relative)
        if p.is_dir():continue
        if '__pycache__' in relative.parts and p.suffix=='.pyc':continue
        actual.add(relative.as_posix())
    require(actual==expected,'Unexpected or missing files '+str(sorted(actual^expected)))
    verify()
    test_fields()
    check_data(full)
    if full:
        tour_check()
        for _,stem,_,frames in FILMS.values():
            check_movie(root/(stem+'.mp4'),frames)
        for name,seconds in (('Rain.wav',134),('proofs/Market.wav',48),('proofs/Foley.wav',48)):
            with wave.open(str(root/name)) as wav:
                require(wav.getnchannels()==2 and wav.getsampwidth()==2 and
                        abs(wav.getnframes()/wav.getframerate()-seconds)<.001,name)
    origin='https://github.com/w1379/Edinburgh-Through-the-Lens'
    for rel in ['README.md','NOTICE.md','docs/zh.md','docs/provenance.md','docs/review-en.md','docs/review-zh.md','docs/prompt.md']:
        text=(root/rel).read_text('utf8')
        require('('+origin+')' in text and '('+origin+'/blob/main/docs/prompt.md)' in text,rel)
        if rel!='docs/prompt.md':require('prompt.md)' in text.replace(origin+'/blob/main/docs/prompt.md',''),rel+' needs Oxford credit')
    for rel in sorted(expected):
        p=root/rel
        if p.suffix in {'.md','.html','.json','.csv','.py','.cjs','.osm','.txt'}:
            raw=p.read_bytes()
            if p.suffix in {'.md','.html','.json','.csv'}:
                require(not re.search(rb'(?:[A-Za-z]:[\\/]|/(?:home|Users)/)[a-zA-Z0-9_ .-]+[\\/]',raw),'Review paths in '+rel)
                require(not any(tag in raw for tag in (b'codex-clipboard-',b'BEGIN PRIVATE KEY',b'ghp_',b'github_pat_')),rel)
        if p.suffix=='.md':
            for url in re.findall(r'\]\(([^)]+)\)',p.read_text('utf8')):
                if url.startswith(('https://','http://','#')):continue
                linked=(p.parent/url.split('#')[0]).resolve()
                require(linked.is_relative_to(root) and linked.relative_to(root).as_posix() in expected,(rel,url))
        if p.suffix=='.html':
            text=p.read_text('utf8')
            require('"'+origin+'"' in text and '"'+origin+'/blob/main/docs/prompt.md"' in text,rel)
            for credit in ('SPDX-License-Identifier: GPL-3.0-or-later','OpenStreetMap contributors',
                           'ODbL 1.0','Environment Agency copyright','CC BY 4.0','NOTICE.md'):
                require(credit in text,(rel,credit))
            require(not re.search(r'''(?:src\s*=\s*["'](?:https?:)?//|<script\b[^>]*\bsrc\s*=)''',text,re.I),rel)
            if p.parent==root:
                require(not any(x in text for x in ('__PANORAMAS__','__SOUND__','__ROUTE_DATA__','__ATLAS_DATA__')),rel)
                require('href="data/README.md"' in text and 'href="docs/prompt.md"' in text,rel)
                for target in re.findall(r'href="([^"]+)"',text):
                    if target.startswith(('https://','#')):continue
                    require(target.split('#')[0] in expected,(rel,target))
        if p.suffix=='.jpg':
            data=p.read_bytes()
            width,height=dimensions(data)
            if not rel.startswith('ref/'):
                size=(3840,2160) if rel.startswith('Prints/') else (2560,1440) if rel.startswith('docs/carvings/') else (1920,1080)
                require((width,height)==size,(rel,width,height))
                require(b'GPSLatitude' not in data and b'Exif\x00\x00' not in data,rel)
        if p.suffix=='.blend':
            verify_paths(p)
            with p.open('rb') as f:
                buf=b''
                while chunk:=f.read(1024**2):
                    buf=buf[-256:]+chunk
                    require(not re.search(rb'(?:[a-zA-Z]:[\\/][\w .-]{2,}[\\/]|/(?:Users|home)/)[\w .-]+',buf),'Local path in '+rel)
    print('Complete' if full else 'Source',len(expected),'listed files, local links and viewer credits OK')

if __name__=='__main__':check()
