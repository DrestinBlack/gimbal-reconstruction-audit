"""Explicit optional download of two public measurement tables. Never fetch footage."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

base = ('https://raw.githubusercontent.com/MickWest/Gimbal-Analysis/'
        'ed763c234c51dc748f75d0618f3646c1b5d9c87c/Claims/data/')
expected = {
    'gimbal_blob.csv': '3ace3d523c03c93c4f5c10b8ed492498d3990bd976543faa527a6cd851074cf6',
    'streaks.csv': 'c2ec16d601d4b4d7f807defd43f45b0a964a57396d1aed29939f20c12b27ff36',
}
for name, digest in expected.items():
    path = Path(__file__).with_name(name)
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(base + name, timeout=45) as response:
            data = response.read()
    lf = data.replace(b'\r\n', b'\n')
    if digest not in {sha256(x).hexdigest() for x in (lf, lf.replace(b'\n', b'\r\n'))}:
        raise ValueError('Unexpected data for ' + name)
    if not path.exists():
        path.write_bytes(data)
    print(name, 'verified')
