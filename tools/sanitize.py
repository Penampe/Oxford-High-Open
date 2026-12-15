# SPDX-License-Identifier: GPL-3.0-or-later
"""Remove local path strings from a copy of this uncompressed Blender 5.3 build.
For the generated scene only, never for a user's edited file. Does not alter source.
Always verify the result by reopening it and running src/inspect_scene.py.
"""
import json, os, sys, re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def resources(film):
    manifest=json.loads((ROOT/'ref/poly-assets.json').read_text('utf8'))
    names={f['path'] for a in manifest['assets'] for f in a['files']}
    names.update(('Rain.wav','proofs/Market.wav'))
    if film:names.add('proofs/Foley.wav')
    return names

def expected_fields(film):
    files=resources(film)
    files.update('proofs/Rainfall-'+key+'.png' for key in ('Queens','Schools','Univ'))
    files.update('proofs/'+key for key in ('Oxford_','Film_','Threshold_','arches/Visit_####','cutstone/High_####'))
    if film:files.add('proofs/short/After_####')
    return {b'//'+item.encode('utf8') for item in files}

def resource_fields(data,film,clean=False):
    """Inspect the 1024-byte resource and render paths of this build only.

    Windows can rewrite //ref/item to //ref\\item on save. Blender can
    preserve bytes of the earlier absolute name after the first NUL.
    Never blank arbitrary neighbouring bytes. Check all padding and only
    overwrite known values in place, without changing field lengths.
    """
    required=expected_fields(film)
    seen=set()
    changed=0
    for hit in re.finditer(rb'//(?:ref[\\/]|proofs[\\/]|Rain\.wav\x00)',data):
        pos=hit.start()
        end=data.find(b'\x00',pos,pos+1024)
        if end<0:continue
        raw=data[pos:end]
        key=bytes(raw).replace(b'\\',b'/')
        if key not in required:continue
        if pos+1024>len(data):raise ValueError('Truncated resource field')
        if clean and raw!=key:
            data[pos:end]=key
            changed+=1
        # Film_ replaced the longer Oxford_ when the shot was created.
        if clean and key==b'//proofs/Film_' and data[end+1:end+3]==b'_\x00':
            data[end+1]=0
            changed+=1
        if data[pos:end]!=key or any(data[end:pos+1024]):
            raise ValueError('Unexpected separators or nonzero padding after '+key.decode())
        seen.add(key)
    if seen!=required:raise ValueError('Missing Blender paths: '+str(sorted(required-seen)))
    return changed

def verify_paths(path,film=True):
    """Read-only check without loading the full project into Python memory."""
    import mmap
    with path.open('rb') as stream,mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as data:
        if data[:17]!=b'BLENDER17-01v0503':raise ValueError('Unexpected Blender file format')
        resource_fields(data,film)

def replace_known(data,before,after):
    """Replace a complete name, or exactly the stale tail of that name."""
    original=before.encode('utf8')+b'\0'
    value=after.encode('utf8')+b'\0'
    if len(value)>len(original):raise ValueError('Use a longer source path')
    prefix=b'//'+value[2:].replace(b'/',b'\\')
    tail=original[len(value):]
    final=value.ljust(len(original),b'\0')
    count=0
    for old in dict.fromkeys((original,value+tail,prefix+tail)):
        if old==final:continue
        pos=data.find(old)
        while pos!=-1:
            data[pos:pos+len(old)]=final
            count+=1
            pos=data.find(old,pos+len(old))
    return count

def test_fields():
    """Regression test for mixed path separators, UTF-8 and stale bytes."""
    fields=sorted(expected_fields(True))
    current=b'//ref/sky.hdr'
    absolute='C:\\models\\牛津 High\\ref\\sky.hdr'
    previous=absolute.encode('utf8')+b'\0'
    def field(item):return item.ljust(1024,b'\0')
    others=b''.join(field(v) for v in fields if v!=current)
    canonical=field(current)+others
    for prefix in (b'//ref\\sky.hdr\0',current+b'\0',b''):
        raw=bytearray(field(prefix+previous[len(prefix):])+others)
        if replace_known(raw,absolute,current.decode())!=1 or raw!=canonical:
            raise ValueError('Resource path cleanup regression')
    resource_fields(canonical,True)
    for pos in (len(current)+1,1023):
        damaged=bytearray(canonical)
        damaged[pos]=65
        try:
            resource_fields(damaged,True)
        except ValueError:continue
        raise ValueError('Resource path check did not reject stale data')

def write_clean():
    source=ROOT/('After-Rain-work.blend' if '--film' in sys.argv else 'Oxford-Open.blend')
    out=ROOT/'dist'/'Oxford-Open.blend'
    out.parent.mkdir(exist_ok=True)
    if out.exists() or out.is_symlink():
        raise FileExistsError('Use a fresh dist directory')
    data=bytearray(source.read_bytes())
    if not data.startswith(b'BLENDER17-01v0503'):
        raise ValueError('Expected a new uncompressed Blender 5.3 file')
    film='--film' in sys.argv
    rels=resources(film)
    paths={str(ROOT)+os.sep:'//',str(Path.home()/'Documents'):'//',str(source):'//Oxford-Open.blend'}
    paths[str(ROOT/'Oxford-Open.blend')]='//Oxford-Open.blend'
    paths[str(ROOT/'proofs')+os.sep]='//proofs/'
    paths[str(ROOT/'proofs'/'short'/'After_####')]='//proofs/short/After_####'
    for r in rels:
        paths[str(ROOT/r)]='//'+r
    count=0
    for before,after in sorted(paths.items(),key=lambda item:-len(item[0])):
        count+=replace_known(data,before,after)
    count+=resource_fields(data,film,clean=True)
    if any(x in data for x in (str(ROOT).encode(),str(Path.home()).encode(),b':\\Users\\',b'/Users/',b'/home/')):
        raise ValueError('Unrecognized local paths. Review the build before release.')
    if re.search(rb'[A-Za-z]:\\[a-zA-Z0-9 _.-]{3,}\\',data):
        raise ValueError('Review unrecognized Windows path')
    if len(data)!=source.stat().st_size:
        raise ValueError('Size changed')
    with out.open('xb') as stream:
        stream.write(data)
    del data
    verify_paths(out,film)
    print('Checked resource paths and padding. Fields updated',count)
if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    group=cli.add_mutually_exclusive_group()
    group.add_argument('--film',action='store_true',help='Use the six-scene working file')
    group.add_argument('--self-test',action='store_true',help='Exercise in-memory filename checks only')
    if cli.parse_args().self_test:
        test_fields()
        print('Resource field tests passed')
    else:
        write_clean()
