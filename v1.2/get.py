import json,subprocess,pathlib,concurrent.futures,urllib.parse
def get(f):
 p=f['path']
 dest=pathlib.Path("input")/p
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists() and dest.stat().st_size==f['size']:return
 subprocess.run(['curl','-fsSL','--retry','2','https://raw.githubusercontent.com/HeraldOTSS/UAP-Reconstructions/dc201fff270bd99ccb66d310d6105e42d2216fd8/'+urllib.parse.quote(p),'-o',str(dest)])
 if not dest.exists() or dest.stat().st_size!=f['size']:print(p)
with concurrent.futures.ThreadPoolExecutor(8) as pool:
 list(pool.map(get,[f for f in json.load(open('input/tree'))['tree'] if f['type']=='blob' and ('GoFast/' in f['path'] or '05-Apparent-Size/' in f['path'] or '04-Projected-Vertical/' in f['path'] or f['path'].endswith(('GoFast-Elevation-Results.zip','GoFast-Clean-Audit.zip','panorama/calculate.py','Gimbal-Ellipse-Review-Audit.zip')))]))
# Check the downloaded source at the pinned revision before running its checks.
import hashlib
for f in json.load(open('input/tree'))['tree']:
 p=f['path']
 if f['type']=='blob' and p.startswith(('GoFast/','Gimbal/04-Projected-Vertical/','Gimbal/05-Apparent-Size/')):
  data=(pathlib.Path('input')/p).read_bytes()
  if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=f['sha']:raise ValueError('unexpected upstream contents '+p)
