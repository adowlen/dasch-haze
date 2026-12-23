"""Starlight as a haze meter: Katmai 1912 test on DASCH DR7 patrol plates.
usage: python3 haze_test.py DATA_DIR
DATA_DIR holds fields.jsonl and lightcurves_1895_1925.jsonl.gz, made by dasch_download.py.
Needs numpy, pandas, scipy. The pass/fail rules are in locked_plan.txt."""
import sys, os, gzip, json
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.special import gammaln  # noqa: F401  (kept for the full t likelihood; constant terms are dropped)

rad = np.pi/180
SITE = {'ac': (42.38, -71.1292), 'ai': (42.38, -71.1292), 'am': (-16.375, -71.55)}   # Cambridge, Cambridge, Arequipa
COL = ('date_jd series plate_number mosaic_number solution_number exposure_number x_image y_image mag_iso mag_aper '
       'magcal_iso magcal_local magcor_local extinction limiting_mag_local plate_center_dist_deg spatial_bin fwhm_pix '
       'ellipticity time_accuracy_days aflags bflags').split()
NUM = [c for c in COL if c != 'series']
QUIET = [1905, 1906, 1907, 1908, 1909, 1910, 1911, 1915, 1916, 1917, 1918, 1919, 1920, 1921]

def load(folder, cams=('ac', 'ai')):
    st = {}
    for l in open(os.path.join(folder, 'fields.jsonl')):
        for s in json.loads(l)['stars']:
            st[s['ref_number']] = (float(s['ra_deg']), float(s['dec_deg']), float(s['stdmag']), float(s['color']))
    order, seen, parts = [], set(), {k: [] for k in cams}
    for l in gzip.open(os.path.join(folder, 'lightcurves_1895_1925.jsonl.gz'), 'rt'):
        j = json.loads(l)
        if j['ref'] in seen: continue                       # some stars were fetched twice
        seen.add(j['ref']); i = len(order); order.append(j['ref'])
        for k in cams:
            a = [[float(v) if v else np.nan for q, v in enumerate(x) if q != 1] for x in j['rows'] if x[1] == k]
            if a: parts[k].append(np.c_[np.array(a), np.full(len(a), i)])
    refs = pd.DataFrame([st[r] for r in order], columns=['ra', 'dec', 'B', 'color'])
    D = {}
    for k in cams:
        d = pd.DataFrame(np.concatenate(parts[k]), columns=NUM+['star'])
        for c in ('star', 'plate_number'): d[c] = d[c].astype('int64')
        D[k] = altitude(d.join(refs, on='star'), *SITE[k])
    return D, refs

def airmass(s):                                             # Kasten & Young 1989
    alt = np.arcsin(np.clip(s, 0, 1))/rad
    return 1/(np.sin(alt*rad)+0.50572*(alt+6.07995)**-1.6364)

def altitude(d, lat, lon):
    jd = d.date_jd.values; T = (jd-2451545)/36525; m, n = (4612.4*T)/3600*rad, (2004.3*T)/3600*rad   # precession
    r0, d0 = d.ra.values*rad, d.dec.values*rad
    A = np.cos(d0)*np.sin(r0+m/2); B = np.cos(n)*np.cos(d0)*np.cos(r0+m/2)-np.sin(n)*np.sin(d0)
    C = np.sin(n)*np.cos(d0)*np.cos(r0+m/2)+np.cos(n)*np.sin(d0)
    ra, de = np.arctan2(A, B)+m/2, np.arcsin(np.clip(C, -1, 1))
    lst = (280.46061837+360.98564736629*(jd-2451545)+lon)*rad
    sa = np.sin(lat*rad)*np.sin(de)+np.cos(lat*rad)*np.cos(de)*np.cos(lst-ra)
    d['alt'] = np.arcsin(sa)/rad; d['X'] = airmass(sa); d['yr'] = 2000+(jd-2451545)/365.25
    return d

def fitplates(d, offs, Bmax=9.9, minn=35, inject=None):
    """One fit per plate. Returns plate table, normal equations for [X,x,y,r2x,r2y] in magnitudes, and star residuals."""
    q = (d.B < Bmax)&(d.B > 7.3)&(d.alt > 12)&(d.mag_iso > -25)&(d.limiting_mag_local > 10.3)&(d.fwhm_pix < 60)&(d.ellipticity < .8)
    d = d[q].sort_values('plate_number', kind='stable'); pn = d.plate_number.values
    ed = np.r_[0, np.flatnonzero(np.diff(pn))+1, len(pn)]
    m, X, c = d.mag_iso.values, d.X.values, d.color.values-.5; star = d.star.values
    x, y = (d.x_image.values-8685)/10900, (d.y_image.values-11020)/10900; r2 = x*x+y*y
    b = d.B.values-9+np.nan_to_num(offs[star]); jd, yr = d.date_jd.values, d.yr.values
    P, res = [], np.full(len(m), np.nan)
    for i, j in zip(ed[:-1], ed[1:]):
        if j-i < minn: continue
        s = slice(i, j)
        N = np.c_[np.ones(j-i), b[s], b[s]**2, c[s], r2[s], r2[s]**2]
        T = np.c_[X[s], x[s], y[s], r2[s]*x[s], r2[s]*y[s]]; mm = m[s]; M = np.c_[N, T]; ok = np.ones(j-i, bool)
        if inject is not None:                              # add haze along the plate's own response curve
            g = np.linalg.lstsq(N, mm, rcond=None)[0]; mm = mm+(g[1]+2*g[2]*b[s])*inject(yr[s])*X[s]
        for _ in range(3):
            if ok.sum() < minn: break
            p = np.linalg.lstsq(M[ok], mm[ok], rcond=None)[0]; r = mm-M@p
            ok = abs(r) < 3.5*1.4826*np.median(abs(r[ok]-np.median(r[ok])))
        g, n = p[1], ok.sum()
        if n < minn or g < .5 or g > 4: continue
        res[i:j][ok] = (r/g)[ok]; Q, _ = np.linalg.qr(N[ok]); Tk = T[ok]; Tp = Tk-Q@(Q.T@Tk); mp = mm[ok]/g; mp = mp-Q@(Q.T@mp)
        P.append((pn[i], jd[i], yr[i], n, g, ((r[ok]/g)**2).sum()/(n-11), Tp.T@Tp, Tp.T@mp))
    o = pd.DataFrame([p[:6] for p in P], columns='plate jd yr n gamma s2'.split())
    return o, np.array([p[6] for p in P]), np.array([p[7] for p in P]), pd.Series(res).groupby(star).median()

def whiten(A, bv):
    w, V = np.linalg.eigh(A); w = np.maximum(w, 1e-9)
    H = np.einsum('nij,nj,nkj->nik', V, np.sqrt(w), V); Hi = np.einsum('nij,nj,nkj->nik', V, 1/np.sqrt(w), V)
    return H, np.einsum('nij,nj->ni', Hi, bv)

def robust(H, u, s2, idx, var, nu=3, iters=12):
    """Combine plates with Student-t weights so cloudy or damaged plates count less. Returns [k,...] and sandwich errors."""
    H, u, s2 = H[idx], u[idx], s2[idx]; S = H@(np.array(var)[None, :, None]*H)+s2[:, None, None]*np.eye(5)
    W = np.linalg.inv(S); w = np.ones(len(u)); HW = np.einsum('nji,njk->nik', H, W)
    M0 = np.einsum('nik,nkl->nil', HW, H); v0 = np.einsum('nik,nk->ni', HW, u)
    for _ in range(iters):
        M = np.einsum('n,nij->ij', w, M0); be = np.linalg.solve(M, np.einsum('n,ni->i', w, v0)); r = u-H@be
        w = (nu+5)/(nu+np.einsum('ni,nij,nj->n', r, W, r))
    g = w[:, None]*np.einsum('nik,nk->ni', HW, r); Mi = np.linalg.inv(M)
    return be, np.sqrt(np.diag(Mi@(g.T@g)@Mi)), S

def season(y): return np.floor(y-0.5).astype(int)           # July-June year, labelled by its July
def hidden(y): return ((y > 1902.3)&(y < 1905.0))|((y > 1912.4)&(y < 1914.6))

def scatter(H, u, s2, yr):
    """Plate-to-plate scatter, fitted on quiet years only."""
    sea, hid = season(yr), hidden(yr); gr = [np.flatnonzero((sea == s)&~hid) for s in range(1899, 1925)]; gr = [g for g in gr if len(g) >= 40]
    def f(lp):
        var = np.exp(2*lp[[0, 1, 1, 2, 2]]); t = 0
        for g in gr:
            be, _, S = robust(H, u, s2, g, var, 3, 6); r = u[g]-H[g]@be
            q = np.einsum('ni,ni->n', r, np.linalg.solve(S, r[:, :, None])[:, :, 0]); t += (.5*np.linalg.slogdet(S)[1]+4*np.log1p(q/3)).sum()
        return t
    s = np.exp(minimize(f, np.log([.1, .15, .1]), method='Nelder-Mead', options=dict(maxiter=70, xatol=.03, fatol=1)).x)
    return s[[0, 1, 1, 2, 2]]**2

def contrast(tab, s, val=None):
    if val is None:
        if tab[s] is None: return np.nan
        val = tab[s][0]
    pre = [q for q in QUIET if q < s and tab[q]][-3:]; post = [q for q in QUIET if q > s and tab[q]][:3]
    return val-.5*(np.mean([tab[q][0] for q in pre])+np.mean([tab[q][0] for q in post])) if pre and post else np.nan

def main(folder):
    D, refs = load(folder); cam = {}
    for k in D:
        off = np.zeros(len(refs))
        for it in range(3):
            o, A, bv, sr = fitplates(D[k], off)
            if it < 2: off[sr.index] = np.nan_to_num(off[sr.index]+sr.values)
        H, u = whiten(A, bv); y, s2 = o.yr.values, o.s2.values; cam[k] = (H, u, s2, y, scatter(H, u, s2, y))
    def value(k, sel, least):
        H, u, s2, y, var = cam[k]; idx = np.flatnonzero(sel(y))
        if len(idx) < least: return None
        be, se, _ = robust(H, u, s2, idx, var); return float(be[0]), float(se[0]), len(idx)
    full = lambda s: (lambda y: (season(y) == s)&((y < 1912.4) if s == 1911 else True))
    half = lambda s: (lambda y: (y >= s+.5)&(y < s+1.0))
    out = {}
    for name, win, least in (('Jul 1912-Jun 1913', full, 40), ('Jul-Dec 1912', half, 30)):
        tab = {k: {s: value(k, win(s), least) for s in QUIET+[1912]} for k in cam}
        plac = {k: pd.Series({s: contrast(tab[k], s) for s in QUIET if 1905 < s < 1921}) for k in cam}
        w = {k: 1/np.mean(plac[k]**2) for k in cam}; W = sum(w.values())
        comb = (sum(w[k]*plac[k] for k in cam)/W).dropna(); noise = float(np.sqrt((comb**2).mean()))
        c = {k: float(contrast(tab[k], 1912)) for k in cam}; C = sum(w[k]*c[k] for k in cam)/W
        out[name] = dict(tab=tab, quiet=comb, noise=noise, event=C, cams=c)
        print(name, '| cameras', {k: round(v, 3) for k, v in c.items()}, '| combined %.3f mag/airmass | noise %.3f | ratio %.2f | largest quiet year %.3f | optical depth %.3f +- %.3f'
              % (C, noise, C/noise, comb.max(), C/.8/1.086, noise/.8/1.086))
    return out

if __name__ == '__main__': main(sys.argv[1])
