"""Checks the January 1917 block without using any stars.

Downloads the archive's own dates and exposure lengths for ac18360-ac18519 (which holds the genuine
January 1917 plates) and ac19622-ac19761 (the block and its neighbours), then asks:
  1. Does this one camera ever make two exposures at once, taking the archive's dates as true?
  2. Do dates rise with plate number, before and after moving the block to 1918?
Exposure times are taken as mid-exposure: read that way, plates never overlap others of their own group.
Usage: python3 block_check.py      (needs curl; about 2 minutes)
"""
import datetime as dt, json, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
API = 'https://api.starglass.cfa.harvard.edu/public/plates/p/'

def get(n):
    p = 'ac%05d' % n
    for _ in range(3):
        r = subprocess.run(['curl', '-sS', '-m', '40', '-w', '\n%{http_code}', API + p], capture_output=True)
        body, _, code = r.stdout.rpartition(b'\n')
        if code == b'200': return n, json.loads(body).get('exposures', [])
        if code == b'404': return n, []
        time.sleep(8)
    raise SystemExit('download failed: ' + p)

if os.path.exists('block_plates.json'): R = json.load(open('block_plates.json'))
else:
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(get, [*range(18360, 18520), *range(19622, 19762)]))
    json.dump(R, open('block_plates.json', 'w'))

P = []                                                  # (plate number, mid-exposure time, minutes)
for n, exps in R:
    for t, m in sorted({(e['datetime'], e['exposure']) for e in exps if e.get('datetime')}):
        P.append((n, dt.datetime.fromisoformat(t.replace('Z', '').split('.')[0]), m))
jan = lambda p: (p[1].year, p[1].month) == (1917, 1)
real = [p for p in P if p[0] < 19000 and jan(p)]
block = [p for p in P if p[0] > 19000 and jan(p)]
near = [p for p in P if p[0] > 19000 and not jan(p)]
moved = [(n, t.replace(year=1918), m) for n, t, m in block]

def clashes(A, B):
    out = set()
    for a in A:
        for b in B:
            if a[0] == b[0]: continue
            lo = max(x[1] - dt.timedelta(minutes=x[2] / 2) for x in (a, b))
            hi = min(x[1] + dt.timedelta(minutes=x[2] / 2) for x in (a, b))
            if (hi - lo).total_seconds() >= 600: out.add(tuple(sorted((a[0], b[0]))))
    return out
def backwards(A):
    A = sorted(A); return sum(b[1] < a[1] for a, b in zip(A, A[1:]))

c = clashes(real, block)
print('genuine January 1917 plates: %d (ac%05d-ac%05d)' % (len({p[0] for p in real}), min(real)[0], max(real)[0]))
print('block plates: %d (ac%05d-ac%05d)' % (len({p[0] for p in block}), min(block)[0], max(block)[0]))
print('overlaps of 10 minutes or more, genuine with block: %d pairs, %d block plates' % (len(c), len({b for _, b in c})))
print('  leaving out ac18469, logged as a 302-minute exposure: %d pairs, %d block plates' % (len([x for x in c if x[0] != 18469]), len({b for a, b in c if a != 18469})))
print('  genuine with genuine: %d, block with block: %d' % (len(clashes(real, real)), len(clashes(block, block))))
print('  block moved to 1918, with its neighbours: %d' % len(clashes(moved, near)))
print('steps back in time along the plate numbers ac19622-ac19761: %d as archived, %d with the block in 1918' % (backwards(block + near), backwards(moved + near)))
