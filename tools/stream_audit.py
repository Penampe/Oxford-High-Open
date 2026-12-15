# SPDX-License-Identifier: GPL-3.0-or-later
"""Check ISO BMFF timing and compressed video access units, no external decoder."""
import struct, hashlib,sys
from pathlib import Path
from fractions import Fraction

def u(d,k):
    return struct.unpack_from('>I',d,k)[0]
def boxes(d):
    pos=0
    while pos+8<=len(d):
        length,k=struct.unpack_from('>I4s',d,pos)
        head=8
        if length==1:
            length=struct.unpack_from('>Q',d,pos+8)[0]
            head=16
        if length==0:length=len(d)-pos
        assert head<=length and length+pos<=len(d),(k,pos,length)
        yield k,d[pos+head:pos+length]
        pos+=length
    assert pos==len(d)
def atom(d,k):
    return next(b for tag,b in boxes(d) if tag==k)
def tab(d,n,fmt='I'):
    fmt='>'+fmt*n
    rows=list(struct.iter_unpack(fmt,d[8:]))
    assert len(rows)==u(d,4)
    return rows
def check(file,count,size=(1920,1080)):
    d=memoryview(file.read_bytes())
    moov=atom(d,b'moov')
    tracks=set()
    for key,t in boxes(moov):
        if key!=b'trak':continue
        mdia=atom(t,b'mdia')
        typ=bytes(atom(mdia,b'hdlr')[8:12])
        tracks.add(typ)
        mdhd=atom(mdia,b'mdhd')
        clock=u(mdhd,20 if mdhd[0] else 12)
        data=dict(boxes(atom(atom(mdia,b'minf'),b'stbl')))
        codec=bytes(data[b'stsd'][12:16])
        durations=tab(data[b'stts'],2)
        if typ==b'soun':
            assert codec==b'mp4a' and clock==48000 and struct.unpack_from('>H',data[b'stsd'],32)[0]==2
            assert abs(sum(a*b for a,b in durations)/clock-count/32)<.08
            continue
        if typ!=b'vide':continue
        assert codec==b'avc1' and struct.unpack_from('>HH',data[b'stsd'],40)==size
        assert b'OpenStreetMap contributors' in moov.tobytes() and b'Environment Agency copyright' in moov.tobytes()
        assert sum(a for a,b in durations)==count
        assert all(b*32==clock for a,b in durations)
        step=clock//32
        ctts=data.get(b'ctts')
        pts=list(range(0,count*step,step))
        if ctts:
            offsets=[b for a,b in tab(ctts,2) for _ in range(a)]
            assert len(offsets)==count
            pts=sorted(x+y for x,y in zip(pts,offsets))
        assert all(y-x==step for x,y in zip(pts,pts[1:]))
        offsets=tab(data[b'stco'],1) if b'stco' in data else tab(data[b'co64'],1,'Q')
        runs=tab(data[b'stsc'],3)
        sz=data[b'stsz']
        assert u(sz,8)==count
        sizes=[u(sz,4)]*count if u(sz,4) else [x for x, in struct.iter_unpack('>I',sz[12:])]
        assert len(sizes)==count and min(sizes)>0
        n=0;unique=set()
        for (first,per,_),(end,_,_) in zip(runs,runs[1:]+[(1+len(offsets),0,0)]):
            for ci in range(first-1,end-1):
                p=offsets[ci][0]
                for _ in range(per):
                    k=sizes[n];n+=1
                    assert p+k<=len(d)
                    unique.add(hashlib.sha256(d[p:p+k]).digest())
                    p+=k
        assert n==len(unique)==count
        print(file.name, count,'distinct video samples, presentation delta',Fraction(step,clock),'s,',count/32,'seconds')
    assert {b'vide',b'soun'}<=tracks
if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    sys.path.insert(0,str(root/'src'))
    from editions import FILMS
    for _,file,_,n in FILMS.values():
        p=root/(file+'.mp4')
        if '--preview' not in sys.argv or p.is_file():
            check(p,n)
