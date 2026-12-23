"""Finds plates whose archive date is out of step with their plate number. No stars, no images.

Input: db.pkl from download_dates.py (python3 download_dates.py 8 5; about 35 minutes),
       plus, if present, plates.pkl from the star-clocks work, which adds plates the sky grid missed.
Output: wrong_dates.csv
"""
import bisect, os, pickle, sys
import numpy as np, pandas as pd
from math import radians, degrees, sin, cos, asin, atan2
db, extra = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
J0 = pd.Timestamp('2000-01-01 12:00')
day = lambda jd: J0 + pd.Timedelta(days=jd - 2451545)
jdn = lambda ts: (ts - J0) / pd.Timedelta(days=1) + 2451545

D, _ = pickle.load(open(db, 'rb'))
E = pd.DataFrame([(k[0], k[1], k[2], k[3], v[0], v[2], v[3]) for k, v in D.items()], columns=['series', 'plate', 'exp', 'date', 'scan', 'ra', 'dec'])
E['jd'] = jdn(pd.to_datetime(E.date.replace('', None), errors='coerce', utc=True, format='ISO8601').dt.tz_localize(None))
E = E[(E.scan.astype(float) >= 0) & E.jd.notna()]
E['x'] = pd.to_numeric(E.exp, errors='coerce').fillna(99)
Z = E.sort_values('x', kind='stable').drop_duplicates(['series', 'plate'])[['series', 'plate', 'jd', 'ra', 'dec']]   # first exposure on each plate
if extra:
    q = pd.read_pickle(extra); q = q[q.t.notna()].sort_values('exp').drop_duplicates(['series', 'plate']).rename(columns={'t': 'jd'})[['series', 'plate', 'jd']]
    q['plate'] = q.plate.astype(int); have = set(zip(Z.series, Z.plate)); Z = pd.concat([Z, q[[k not in have for k in zip(q.series, q.plate)]]])
Z = Z.sort_values(['series', 'plate']).reset_index(drop=True)
print('scanned plates with a date: %d (%.1f%% of 429274)' % (len(Z), 100 * len(Z) / 429274))

def in_order(t):                                        # longest run of plates whose dates never go backwards
    tails, idx, prev = [], [], np.full(len(t), -1)
    for i, x in enumerate(t):
        k = bisect.bisect_right(tails, x); prev[i] = idx[k - 1] if k else -1
        if k == len(tails): tails.append(x); idx.append(i)
        else: tails[k] = x; idx[k] = i
    keep = np.zeros(len(t), bool); i = idx[-1]
    while i >= 0: keep[i] = True; i = prev[i]
    return keep
R = []
for s, g in Z.groupby('series'):
    if len(g) < 60: continue
    t = g.jd.values; keep = in_order(t); kp = np.where(keep)[0]; pos = np.searchsorted(kp, np.arange(len(t)))
    lo, hi = t[kp[np.clip(pos - 1, 0, len(kp) - 1)]], t[kp[np.clip(pos, 0, len(kp) - 1)]]
    R.append(g.assign(lo=lo, hi=hi, off=np.where(keep, 0, np.where(t < lo, t - lo, np.where(t > hi, t - hi, 0.)))))
A = pd.concat(R); pct = A.groupby('series').off.apply(lambda x: 100 * (x.abs() > 25).mean())
C = A[A.series.isin(pct.index[pct < 3]) & (A.off.abs() > 25)].copy()
print('cameras kept: %d; left out as too disordered: %s; plates more than 25 days out of order: %d' % ((pct < 3).sum(), list(pct.index[pct >= 3]), len(C)))

def year_only(jd, lo, hi, shift=0):                     # does changing nothing but the year put it back between its neighbours?
    x = day(jd + shift)
    for y in {day(lo).year, day(hi).year}:
        try: z = jdn(x.replace(year=y))
        except ValueError: continue
        if y != x.year and lo - 2 <= z <= hi + 2: return z
    return np.nan
runs = {}; nrun = 0                                      # same day and month, year climbing by one per plate
for s, g in Z.groupby('series'):
    a = g[['plate', 'jd']].values; cur = [a[0]]
    def close(cur):
        global nrun
        if len(cur) >= 3:
            nrun += 1; runs.update({(s, int(p)): cur[0][1] + (j - cur[0][1]) - (jdn(day(j)) - jdn(day(j).replace(year=day(cur[0][1]).year, day=min(28, day(j).day))) - (day(j).day - min(28, day(j).day))) for p, j in cur[1:]})
    for x, y in zip(a, a[1:]):
        dn, dy = y[0] - x[0], (y[1] - x[1]) / 365.25
        if 1 <= dn <= 8 and round(dy) == dn and abs(dy - round(dy)) * 365.25 < 4: cur.append(y)
        else: close(cur); cur = [y]
    close(cur)
tight = C[C.hi - C.lo < 10]
fix = [year_only(r.jd, r.lo, r.hi) for r in tight.itertuples()]
chance = np.mean([sum(year_only(r.jd, r.lo, r.hi, k) == year_only(r.jd, r.lo, r.hi, k) for r in tight.itertuples()) for k in (40, 75, 110, 150, 190, 230, 270, 310)])
print('close neighbours: %d; put right by changing only the year: %d; expected by chance: %.1f' % (len(tight), np.sum(~np.isnan(fix)), chance))
yf = {(a, int(p)): f for a, p, f in zip(tight.series, tight.plate, fix) if f == f}

def alt(jd, ra, dec, lat, lon):
    lst = (280.46061837 + 360.98564736629 * (jd - 2451545) + lon) % 360; h, p, q = radians(lst - ra), radians(lat), radians(dec)
    return degrees(asin(sin(p) * sin(q) + cos(p) * cos(q) * cos(h)))
def sun(jd):
    n = jd - 2451545; g = radians(357.528 + .9856003 * n); l = radians(280.46 + .9856474 * n + 1.915 * sin(g) + .02 * sin(2 * g)); e = radians(23.439)
    return degrees(atan2(cos(e) * sin(l), cos(l))) % 360, degrees(asin(sin(e) * sin(l)))
def impossible(jd, ra, dec, mid):                       # target under 10 degrees, or sky not dark
    lat, lon = (-16.4, -71.5) if mid < 2425200 else (-29.1, 26.3)
    return alt(jd, float(ra), float(dec), lat, lon) < 10 or alt(jd, *sun(jd), lat, lon) > -10

rows = []
for r in Z.itertuples():
    if r.series == 'ac' and 19632 <= r.plate <= 19751 and day(r.jd).year == 1917: rows.append((r.series, r.plate, r.jd, jdn(day(r.jd).replace(year=1918)), '1917 block'))
done = {(x[0], x[1]) for x in rows}
for (s, p), f in runs.items():
    if (s, p) not in done: rows.append((s, p, Z[(Z.series == s) & (Z.plate == p)].jd.iloc[0], yf.get((s, p), f), 'year climbs by one per plate'))   # neighbours decide where a run is broken by a gap
done = {(x[0], x[1]) for x in rows}
for (s, p), f in yf.items():
    if (s, p) not in done: rows.append((s, p, tight[(tight.series == s) & (tight.plate == p)].jd.iloc[0], f, 'year out of step with neighbours'))
done = {(x[0], x[1]) for x in rows}; n = b0 = b1 = na = 0
for r in tight[tight.series == 'a'].itertuples():
    if ('a', r.plate) in done: continue
    na += 1; k = 100 * round(r.off / 100)
    if abs(r.off - k) >= 3: continue
    rows.append(('a', r.plate, r.jd, r.jd - k, 'Julian day off by a round number')); n += 1
    b0 += impossible(r.jd, r.ra, r.dec, r.lo); b1 += impossible(r.jd - k, r.ra, r.dec, r.lo)
print("camera 'a': %d of %d leftovers are off by a multiple of 100 days (chance about %.0f); impossible sky as archived %d, as corrected %d" % (n, na, .06 * na, b0, b1))
O = pd.DataFrame(rows, columns=['series', 'plate', 'a', 'b', 'pattern'])
O['archive_utc'] = [day(x).strftime('%Y-%m-%d %H:%M') for x in O.a]; O['proposed_utc'] = [day(x).strftime('%Y-%m-%d %H:%M') for x in O.b]
O = O.sort_values(['pattern', 'series', 'plate'])[['series', 'plate', 'archive_utc', 'proposed_utc', 'pattern']]
O.to_csv('wrong_dates.csv', index=False)
print('climbing runs: %d' % nrun); print(O.groupby('pattern').size().to_string()); print('total', len(O), 'on', O.series.nunique(), 'cameras')
rest = len(C) - len(set(zip(C.series, C.plate)) & set(zip(O.series, O.plate))); print('out of order but unexplained:', rest)
