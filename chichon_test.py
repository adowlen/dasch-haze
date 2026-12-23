"""Known-answer test: can the 1980s Oak Ridge blue camera (series dnb) see El Chichon's haze (April 1982)?
usage: python3 chichon_test.py DATA_DIR [--open]
Without --open it uses quiet years only. DATA_DIR holds fields_faint.jsonl and faint_1962_1990.jsonl.gz.
NOTE: this setup failed its quiet-year checks, so --open has never been run. See phase2.md; the corrected plate model is in phase2_checks.py."""
import sys, os, gzip, json
import numpy as np, pandas as pd
from scipy.optimize import minimize
import haze_test as h

QUIET = [1976, 1977, 1978, 1979, 1980, 1981, 1986, 1987, 1988]        # Jul-Jun seasons; 1981 stops before the eruption
EVENT = [1982, 1983, 1984, 1985]
def hidden(y): return ((y > 1974.75)&(y < 1976.5))|((y > 1982.25)&(y < 1986.5))|(y < 1973.5)   # Fuego 1974, El Chichon 1982

def load(folder, cam='dnb', site=(42.5033, -71.5583)):
    st = {}
    for l in open(os.path.join(folder, 'fields_faint.jsonl')):
        for s in json.loads(l)['stars']: st[s['ref_number']] = (float(s['ra_deg']), float(s['dec_deg']), float(s['stdmag']), float(s['color']))
    order, seen, parts = [], set(), []
    for l in gzip.open(os.path.join(folder, 'faint_1962_1990.jsonl.gz'), 'rt'):
        j = json.loads(l)
        if j['ref'] in seen: continue
        seen.add(j['ref']); i = len(order); order.append(j['ref'])
        a = [[float(v) if v else np.nan for q, v in enumerate(x) if q != 1] for x in j['rows'] if x[1] == cam]
        if a: parts.append(np.c_[np.array(a), np.full(len(a), i)])
    refs = pd.DataFrame([st[r] for r in order], columns=['ra', 'dec', 'B', 'color'])
    d = pd.DataFrame(np.concatenate(parts), columns=h.NUM+['star'])
    for c in ('star', 'plate_number'): d[c] = d[c].astype('int64')
    d = h.altitude(d.join(refs, on='star'), *site)
    d = d[d.mosaic_number == d.groupby('plate_number').mosaic_number.transform('min')]     # one scan per plate
    return d, len(refs)

def fit(d, offs, B=(10.9, 12.9), altmin=12, lim=13.3, minn=40, inject=None):
    q = d.B.between(*B)&(d.alt > altmin)&(d.mag_iso > -25)&(d.limiting_mag_local > lim)&(d.fwhm_pix < 40)&(d.ellipticity < .7)
    d = d[q].sort_values('plate_number', kind='stable'); pn = d.plate_number.values; ed = np.r_[0, np.flatnonzero(np.diff(pn))+1, len(pn)]
    m, X, c, star = d.mag_iso.values, d.X.values, d.color.values-.6, d.star.values
    x, y = (d.x_image.values-8685)/10900, (d.y_image.values-11020)/10900; r2 = x*x+y*y; b = d.B.values-12+np.nan_to_num(offs[star]); yr = d.yr.values
    P, res = [], np.full(len(m), np.nan)
    for i, j in zip(ed[:-1], ed[1:]):
        if j-i < minn: continue
        s = slice(i, j); N = np.c_[np.ones(j-i), b[s], b[s]**2, c[s], r2[s], r2[s]**2]; T = np.c_[X[s], x[s], y[s], r2[s]*x[s], r2[s]*y[s]]
        mm = m[s]; M = np.c_[N, T]; ok = np.ones(j-i, bool)
        if inject is not None:
            g = np.linalg.lstsq(N, mm, rcond=None)[0]; mm = mm+(g[1]+2*g[2]*b[s])*inject(yr[s])*X[s]
        for _ in range(4):
            if ok.sum() < minn: break
            p = np.linalg.lstsq(M[ok], mm[ok], rcond=None)[0]; r = mm-M@p; ok = abs(r) < 3.5*1.4826*np.median(abs(r[ok]-np.median(r[ok])))
        g, n = p[1], ok.sum()
        if n < minn or g < .4 or g > 4: continue
        res[i:j][ok] = (r/g)[ok]; Q, _ = np.linalg.qr(N[ok]); Tk = T[ok]; Tp = Tk-Q@(Q.T@Tk); mp = mm[ok]/g; mp = mp-Q@(Q.T@mp)
        P.append((pn[i], d.date_jd.values[i], yr[i], n, g, ((r[ok]/g)**2).sum()/(n-11), Tp.T@Tp, Tp.T@mp))
    o = pd.DataFrame([p[:6] for p in P], columns='plate jd yr n gamma s2'.split())
    return o, np.array([p[6] for p in P]), np.array([p[7] for p in P]), pd.Series(res).groupby(star).median()

def offsets(d, nstar, rounds=3, **kw):
    off = np.zeros(nstar); dq = d[~hidden(d.yr.values)]                # star corrections come from quiet plates only
    for _ in range(rounds):
        sr = fit(dq, off, **kw)[3]; off[sr.index] = np.nan_to_num(off[sr.index]+sr.values)
    return off

def camera(d, off, **kw):
    o, A, bv, _ = fit(d, off, **kw); H, u = h.whiten(A, bv); return o, H, u, o.s2.values

def scatter(cm):
    o, H, u, s2 = cm; y = o.yr.values; se = h.season(y); gr = [np.flatnonzero((se == s)&~hidden(y)) for s in QUIET]; gr = [g for g in gr if len(g) >= 40]
    def f(lp):
        var = np.exp(2*lp[[0, 1, 1, 2, 2]]); t = 0
        for g in gr:
            be, _, S = h.robust(H, u, s2, g, var, 3, 6); r = u[g]-H[g]@be; q = np.einsum('ni,ni->n', r, np.linalg.solve(S, r[:, :, None])[:, :, 0])
            t += (.5*np.linalg.slogdet(S)[1]+4*np.log1p(q/3)).sum()
        return t
    return np.exp(minimize(f, np.log([.1, .15, .1]), method='Nelder-Mead', options=dict(maxiter=90, xatol=.02, fatol=.5)).x)

def value(cm, sc, s):
    o, H, u, s2 = cm; y = o.yr.values; q = h.season(y) == s
    if s in QUIET: q &= ~hidden(y)
    be, se, _ = h.robust(H, u, s2, np.flatnonzero(q), sc[[0, 1, 1, 2, 2]]**2); return float(be[0]), float(se[0]), int(q.sum())

def contrast(tab, s, v=None):
    v = tab[s][0] if v is None else v; a = [q for q in QUIET if q < s][-3:]; b = [q for q in QUIET if q > s][:3]
    return v-.5*(np.mean([tab[q][0] for q in a])+np.mean([tab[q][0] for q in b]))

def quiet_noise(tab):
    pl = {s: contrast(tab, s) for s in QUIET[1:-1]}; return pl, float(np.sqrt(np.mean(np.square(list(pl.values())))))

if __name__ == '__main__':
    d, n = load(sys.argv[1]); off = offsets(d, n); cm = camera(d, off); sc = scatter(cm); tab = {s: value(cm, sc, s) for s in QUIET}; pl, ns = quiet_noise(tab)
    print('quiet seasons', {s: (round(v[0], 3), round(v[1], 3), v[2]) for s, v in tab.items()}); print('quiet contrasts', {s: round(v, 3) for s, v in pl.items()}, 'noise %.3f' % ns)
    if '--open' in sys.argv:
        for s in EVENT:
            v = value(cm, sc, s); c = contrast(tab, s, v[0]); print(s, 'k %.3f +- %.3f, %d plates | excess %.3f mag/airmass = %.1f noise units' % (*v, c, c/ns))
