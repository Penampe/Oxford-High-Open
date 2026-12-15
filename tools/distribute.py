# SPDX-License-Identifier: GPL-3.0-or-later
"""Copy only listed files into new source or complete trees and ZIP archives.

Use a fresh destination. This script neither publishes files nor changes Git.
"""
from pathlib import Path
import argparse,shutil,subprocess,sys,zipfile
from registry import VERSION,source,media
from inventory import write_manifest,fingerprint
from verify import require,verify
from guide_data import check as check_data
from release_audit import listed

ROOT=Path(__file__).resolve().parents[1]

def file_for(rel,existing):
    if not existing:
        if rel=='Oxford-Open.blend':return ROOT/'dist'/rel
        if rel.startswith('Prints/'):return ROOT/'proofs/prints'/Path(rel).name
        if rel.startswith('Plates/'):return ROOT/'proofs/landmarks'/Path(rel).name
        if rel.startswith('proofs/') and rel.endswith(('.json','.csv')):
            match=ROOT/'data'/Path(rel).name
            if (ROOT/rel).read_bytes().replace(b'\r\n',b'\n')!=match.read_bytes():
                raise ValueError('Review and refresh data for '+rel)
            return match
    return ROOT/rel

def build(destination,complete,copy_only):
    existing=(ROOT/'MEDIA-SHA256SUMS').exists()
    files=source()|{'SHA256SUMS'}
    require(listed('SHA256SUMS')==source(),'Regenerate the source manifest from the registry')
    check_data(existing)
    verify()
    if complete:files|=media()
    prefix='Oxford-High-Full' if complete else 'Oxford-High-Open'
    suffix='complete' if complete else 'source'
    tree=destination/prefix
    archive=destination/f'Oxford-High-Open-{VERSION}-{suffix}.zip'
    if tree.exists() or archive.exists():raise FileExistsError('Use a fresh destination')
    paths={}
    for name in sorted(files):
        p=file_for(name,existing)
        if p.is_symlink() or not p.resolve().is_relative_to(ROOT) or not p.is_file():
            raise ValueError(p)
        paths[name]=p
    tree.mkdir(parents=True,exist_ok=False)
    for name,p in paths.items():
        dest=tree/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        with p.open('rb') as src,dest.open('xb') as out:
            shutil.copyfileobj(src,out,1024*1024)
    if complete:
        write_manifest(tree,media(),'MEDIA-SHA256SUMS')
        files.add('MEDIA-SHA256SUMS')
    subprocess.run([sys.executable,'-B',str(tree/'tools/release_audit.py')]+
                   (['--complete'] if complete else []),check=True,cwd=tree)
    if copy_only:return
    # Stable member order and timestamps. Compressed bytes depend on zlib.
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,allowZip64=True) as z:
        for name in sorted(files):
            p=tree/name
            item=zipfile.ZipInfo(prefix+'/'+name,(2026,12,14,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            item.compress_type=zipfile.ZIP_STORED if p.suffix in {'.jpg','.npz','.mp4'} else zipfile.ZIP_DEFLATED
            item.file_size=p.stat().st_size
            with p.open('rb') as src,z.open(item,'w') as out:
                shutil.copyfileobj(src,out,1024*1024)
    with zipfile.ZipFile(archive) as z:
        require(z.namelist()==[prefix+'/'+n for n in sorted(files)],'ZIP contents')
        require(z.testzip() is None,'ZIP CRC')
    print(fingerprint(archive)+'  '+archive.name)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--complete',action='store_true')
    parser.add_argument('--copy-only',action='store_true')
    args=parser.parse_args()
    target=args.output.resolve()
    if target==ROOT or target.is_relative_to(ROOT/'.git'):raise ValueError(target)
    build(target,args.complete,args.copy_only)
