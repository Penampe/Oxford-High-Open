# SPDX-License-Identifier: GPL-3.0-or-later
"""Bundle a fully offline panorama player. All binary inputs come from this build."""
import base64
import json
from pathlib import Path
import wave

root=Path(__file__).resolve().parents[1]
folder=root/'proofs/spheres'
def enc(data):return base64.b64encode(data).decode('ascii')

pics=[]
order=('bridge','schools','screen','quad','univ','main',
       'mary','brasenose','saints','market','arcade','carfax')
for name in order:
    data=(folder/(name+'.jpg')).read_bytes()
    if not data.startswith(b'\xff\xd8') or not data.endswith(b'\xff\xd9'):raise ValueError(name)
    pics.append(enc(data))
with wave.open(str(root/'Rain.wav')) as w:
    assert w.getframerate()==32000 and w.getnchannels()==2 and w.getnframes()==134*32000
template=Path(__file__).with_suffix('.html').read_text('utf8')
out=template.replace('__PANORAMAS__',json.dumps(pics)).replace('__SOUND__',enc((root/'Rain.wav').read_bytes()))
dest=root/'Oxford-360.html'
dest.write_text(out,encoding='utf-8')
print(dest.name,len(pics),'panoramas',dest.stat().st_size,'bytes')
