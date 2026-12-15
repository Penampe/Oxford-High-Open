# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the five-film guide, with the plan and camera paths embedded."""
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from guide_data import compose
data=compose(root/('data' if '--from-data' in sys.argv else 'proofs'))
page=Path(__file__).with_suffix('.html').read_text('utf8').replace('__ROUTE_DATA__',data)
(root/'index.html').write_bytes((page.rstrip()+'\n').encode('utf8'))
db=json.loads(data)
print(db['blocks'].count('M'),'building outlines',len(db['path']),'poses',db['path'][-1][3],'metres')
