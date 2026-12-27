"""Offline review, Python 3.10+. No dependencies."""
import csv
from math import sin, cos, dist, hypot, sqrt
# Speed-window audit follows Mick West, https://github.com/ypeings/Gimbal-UAP/issues/1
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run without -O so numerical checks are enabled")

def read(name):
    with (ROOT/'data'/name).open() as fh:
        return [[float(x) for x in r] for r in list(csv.reader(fh))[1:]]

rows = read('geometry.csv')
assert len(rows)==104 and all(r[0]==1+10*i for i,r in enumerate(rows))
wind = [-120*g(-35*3.14159/180) for g in (sin,cos)] + [0.]
def path(col):
    return [[r[j]+r[col]*r[j+3] for j in (1,2,3)] for r in rows]
def speeds(P,air):
    return [hypot(*[(b[j]-a[j])*10800-air*wind[j] for j in range(2+air)])
            for a,b in zip(P,P[1:])]

def check_forward_limit(line, dx, dy, d):
    """A necessary cross-track displacement at one label, with fixed endpoints."""
    i = next(j for j, r in enumerate(rows) if r[0] == 771)
    ex, ey = dx/d, dy/d
    ux, uy = rows[i][4:6]
    px, py = (line[i][j] - line[-1][j] for j in (0, 1))
    beyond = px*ex + py*ey
    along = ux*ex + uy*ey
    assert beyond > 0 and along > 0
    limit = rows[i][7] - beyond/along
    lateral = beyond * abs(ex*uy - ey*ux) / along
    # Check the limiting point directly in ground coordinates.
    qx = rows[i][1] + limit*ux - line[-1][0]
    qy = rows[i][2] + limit*uy - line[-1][1]
    assert abs(qx*ex + qy*ey) < 1e-10
    assert abs(hypot(qx, qy) - lateral) < 1e-9
    assert abs(limit-7.449456) < 1e-6 and abs(lateral-0.162933) < 1e-6
    assert rows[i][8] < limit < rows[i][7]
    print('Label 771: overshoot %.6f NM, maximum advancing range %.6f NM, '
          'minimum lateral offset %.2f m' % (beyond, limit, 1852*lateral))


def verify():
    line,curve = path(7),path(8)
    for i in [0,-1]:
        assert dist(line[i],curve[i])*1852 < .001
    for i,r in enumerate(rows):
        assert abs(r[8]-(8+(rows[-1][7]-8)*i/103))<1e-10
        for X in (line[i],curve[i]):
            delta = [x-o for x,o in zip(X,r[1:4])]
            assert dist([v/hypot(*delta) for v in delta],r[4:7])<1e-10
    dx,dy = [a-b for a,b in zip(line[-1][:2],line[0][:2])]
    d = hypot(dx,dy)
    check_forward_limit(line, dx, dy, d)
    for P in (line,curve):
        forward = [((b[0]-a[0])*dx+(b[1]-a[1])*dy)*10800/d for a,b in zip(P,P[1:])]
        cross = [((x-line[0][0])*dy-(y-line[0][1])*dx)/d for x,y,z in P]
        if P is line:
            assert min(forward)<0<max(forward) and max(map(abs,cross))<1e-8
        else:
            assert min(forward)>53 and abs(max(map(abs,cross))-.39983)<.0001
        print('line' if P is line else 'curve','minimum 3D airspeed %.2f kt, minimum signed ground progress %.2f kt' %
              (min(speeds(P,1)),min(forward)))
    # Second differences in NM at 1/3 s spacing, expressed in standard gravity.
    peak = max(hypot(*(z-2*y+x for x,y,z in zip(a,b,c))) * 1852 * 9 / 9.80665
               for a,b,c in zip(curve,curve[1:],curve[2:]))
    assert 3.11 < peak < 3.12 and 226.17 < min(speeds(curve,1)) < 226.19
    print('Curve peak sampled net acceleration %.2f g' % peak)
    grid = path(9)
    for air,expected in [(0,751),(1,931)]:
        v = [hypot(*[(b[j]-a[j])*10800-air*wind[j] for j in (0,1)]) for a,b in zip(grid,grid[1:])]
        i = min(range(1,len(v)-9),key=lambda j:sum(v[j:j+10]))
        start = int(rows[i][0])
        assert start+50==expected
        print('air' if air else 'ground','label',start+10,'support',start,start+100,'center',start+50)
    print('Closure for 15%% growth, linear %.2f%%, area %.2f%%' %
          (100*(1-1/1.15),100*(1-1/sqrt(1.15))))
    counts = {int(i):v for i,x,y,v in read('counts.csv')}
    pairs=[]
    for k in range(31):
        def radius(i):
            j,u=divmod(i,10)
            return rows[j][7] if not u else (rows[j][7]*(10-u)+rows[j+1][7]*u)/10
        obs = 100*(counts[k+1000]/counts[k+400]-1)
        pred = 100*((radius(k+400)/radius(k+1000))**2-1)
        pairs.append((obs,pred))
    assert min(b-a for a,b in pairs)>22.47
    for col in zip(*pairs):
        print('Black-hot area change range %.2f to %.2f percent' % (min(col),max(col)))
    print('Passed all offline checks.')
if __name__=='__main__':
    verify()
