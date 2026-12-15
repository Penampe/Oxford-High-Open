# SPDX-License-Identifier: GPL-3.0-or-later
"""Name the design inputs to detect mismatched source and packed scene."""
from pathlib import Path
import hashlib
BASE=Path(__file__).resolve().parents[1]

def design_digest():
    paths=[p for p in (BASE/'src').glob('*.py')
           if p.name not in {'inspect_scene.py','preview.py'}]
    paths.extend(BASE/'tools'/p for p in ('film.py','cyclist.py','foley.py'))
    paths.extend(p for p in (BASE/'ref').iterdir() if p.is_file())
    digest=hashlib.sha256()
    for rel in sorted(p.relative_to(BASE).as_posix() for p in paths):
        p=BASE/rel
        b=p.read_bytes()
        if p.suffix in {'.py','.json','.osm'}:b=b.replace(b'\r\n',b'\n')
        digest.update(rel.encode('utf8')+b'\0'+hashlib.sha256(b).digest())
    return digest.hexdigest()
