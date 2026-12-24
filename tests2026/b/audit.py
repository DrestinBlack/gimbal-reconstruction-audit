"""Offline exploratory replay. Run from packaged directory against pinned west/ and ours/ inputs."""
from pathlib import Path
import numpy as np,json,os,hashlib
base=Path.cwd()
os.chdir('west/Claims')
# Use specific model routines from Mick West's pinned revision. Exclude media and optimization entrypoints.
for f in ['scripts/straight.py','scripts/jet.py']:
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest() in Path('../Files.sha256').read_text().split()
jet=Path('scripts/jet.py').read_text()
straight=Path('scripts/straight.py').read_text()
exec(jet[jet.index('NM, FT'):jet.index('def table')].replace('OUT.mkdir(exist_ok=True)','')+jet[jet.index('track = np.loadtxt'):jet.index('def az(i)')].replace('track','jet_track').replace('jet_tracks.csv','tracks.csv'))
center=np.array([317.5,241.5])
def poses(law):
 a=np.genfromtxt('data/orientation_paths.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
 b=a[a['method']==law]
 return np.column_stack([np.interp(np.arange(1031),b['frame'],b[c]) for c in ('x_px','y_px','rotation_deg')])
exec(straight[:straight.index('from redline')]+straight[straight.index('F=np.arange'):straight.index('names="range_nm')])
models=json.load(open('data/straight-fit.json'))['models']
obj=Links(group=False)
