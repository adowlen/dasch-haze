"""Checks made after the locked test: camera weights as written versus recomputed, and the years 1913 and 1914.
usage: python3 after_katmai.py DATA_DIR"""
import sys
import numpy as np, pandas as pd
import haze_test as h

D, refs = h.load(sys.argv[1]); cam = {}
for k in D:
    off = np.zeros(len(refs))
    for it in range(3):
        o, A, bv, sr = h.fitplates(D[k], off)
        if it < 2: off[sr.index] = np.nan_to_num(off[sr.index]+sr.values)
    H, u = h.whiten(A, bv); y, s2 = o.yr.values, o.s2.values
    cam[k] = (H, u, s2, y, h.scatter(H, u, s2, y))

def value(k, sel, least):
    H, u, s2, y, var = cam[k]; i = np.flatnonzero(sel(y))
    if len(i) < least: return None
    be, se, _ = h.robust(H, u, s2, i, var); return float(be[0]), float(se[0]), len(i)

full = lambda s: (lambda y: (h.season(y) == s)&((y < 1912.4) if s == 1911 else True))
half = lambda s: (lambda y: (y >= s+.5)&(y < s+1.0))
for name, win, least in (('Jul-Jun', full, 40), ('Jul-Dec', half, 30)):
    tab = {k: {s: value(k, win(s), least) for s in h.QUIET} for k in cam}
    quiet = {k: pd.Series({s: h.contrast(tab[k], s) for s in h.QUIET if 1905 < s < 1921}) for k in cam}
    own = {k: 1/np.mean(quiet[k]**2) for k in cam}; t = sum(own.values()); own = {k: v/t for k, v in own.items()}
    for label, w in (('as written in the plan', {'ac': .329, 'ai': .671}), ('recomputed by the code', own)):
        noise = np.sqrt((sum(w[k]*quiet[k] for k in cam).dropna()**2).mean())
        # contrast(tab, 1912, value) subtracts the quiet years around 1912-14 from the value given
        ev = {s: sum(w[k]*h.contrast(tab[k], 1912, value(k, win(s), 1)[0]) for k in cam) for s in (1912, 1913, 1914)}
        print(name, '| weights', label, '|', {s: round(float(v), 3) for s, v in ev.items()}, '| noise %.3f | 1912 ratio %.2f' % (noise, ev[1912]/noise))
