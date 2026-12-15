# SPDX-License-Identifier: GPL-3.0-or-later
"""One edit list for the Blender exporter and the offline movie checks."""
from pathlib import Path
import struct, zlib

ROOT=Path(__file__).resolve().parents[1]
# Blender scene, file stem, title, number of frames
FILMS={
    'high':('02 • High Street | 32 fps','Oxford-Rain-32fps','From Magdalen Bridge to Carfax',4254),
    'gates':('03 • Through the gates | 32 fps','Through-the-Gates','Through the Gates',896),
    'short':('04 • After Rain | 1080p','After-Rain','After Rain',1536),
    'west':('05 • The High | School to market','School-to-Market','From the Schools to the Market',1536),
    'stone':('06 • Stone carving | 32 fps','Stone-Carving','Carved in Stone',1024),
}
FPS=32
WIDTH,HEIGHT=1920,1080
SAMPLES=40
THRESHOLD=.025
CREDITS=(
    'Oxford High Open contributors   /   Oxford High Open   /   CC BY 4.0   /   creativecommons.org/licenses/by/4.0/',
    '© OpenStreetMap contributors   /   openstreetmap.org/copyright   /   ODbL 1.0   /   Data in the accompanying source archive',
    '© Environment Agency copyright and/or database right 2022. All rights reserved.   /   Open Government Licence v3.0',
)
def folder(key,sample=False):
    return ROOT/'proofs'/'frames'/(key+'-test' if sample else key)

def validate(path,size):
    """A killed render can leave a valid signature but a short IDAT or no IEND."""
    def check(condition):
        if not condition:
            raise ValueError(f'Incomplete or incompatible frame {path}. Move this file aside and resume.')
    data=memoryview(path.read_bytes())
    check(bytes(data[:8])==b'\x89PNG\r\n\x1a\n')
    pos=8
    seen=set()
    while pos<len(data):
        check(pos+12<=len(data))
        n,tag=struct.unpack_from('>I4s',data,pos)
        end=pos+8+n
        check(end+4<=len(data))
        check(zlib.crc32(data[pos+4:end])==struct.unpack_from('>I',data,end)[0])
        if pos==8:
            check(tag==b'IHDR' and n==13 and struct.unpack_from('>II',data,pos+8)==tuple(size))
            check(data[pos+16:pos+18]==b'\x08\x02')
        if tag==b'IEND':
            check(n==0 and end+4==len(data))
        seen.add(tag)
        pos=end+4
    check(b'IDAT' in seen and b'IEND' in seen)
