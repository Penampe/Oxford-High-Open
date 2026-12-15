# SPDX-License-Identifier: GPL-3.0-or-later
"""Recalculate the source manifest in a maintainer's working copy."""
from pathlib import Path
import hashlib,re
from registry import source

root=Path(__file__).resolve().parents[1]
def fingerprint(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def write_manifest(folder,names,index):
    lines=[]
    for rel in sorted(names):
        p=folder/rel
        if (p.is_symlink() or not p.resolve().is_relative_to(folder) or
            any(q.is_symlink() or getattr(q,'is_junction',lambda:False)()
                for q in p.parents if q.is_relative_to(folder))):raise ValueError(rel)
        if p.suffix.lower() in {'.md','.py','.txt','.json','.html','.cjs'}:
            data=p.read_bytes()
            data.decode('utf8')
            if re.search(rb'(?:[A-Za-z]:\\Users\\|/(?:Users|home)/)[a-zA-Z0-9_-]{2,}',data):
                raise ValueError('Personal path in '+rel)
        lines.append(f'{fingerprint(p)}  {rel}\n')
    manifest=folder/index
    if manifest.is_symlink():raise ValueError(manifest)
    manifest.write_bytes(''.join(lines).encode('utf8'))
    print(index,len(lines),'listed files')

if __name__=='__main__':
    write_manifest(root,source(),'SHA256SUMS')
