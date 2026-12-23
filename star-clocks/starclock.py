"""Star clocks: use periodic variable stars to check the recorded date of each plate.
Each star's light curve shape and slow phase drift are learned from the archive itself (whole nights held out, five folds).
A plate is then scored at its recorded date and at dates shifted by whole sidereal days, which leave the star positions unchanged."""
import gzip, json, numpy as np, pandas as pd
SID = 0.99726957; NB = 50; NF = 5

def load(fn):
    S = []; col = None
    for l in gzip.open(fn, 'rt'):
        o = json.loads(l); col = o['cols']; r = o['rows']
        if len(r) < 150: continue
        ix = {c: i for i, c in enumerate(col)}; F = lambda c: np.array([float(x[ix[c]]) if x[ix[c]] else np.nan for x in r])
        d = pd.DataFrame(dict(t=F('date_jd'), m=F('magcal_magdep'), e=F('magcal_local_rms'), lim=F('limiting_mag_local'), ra=F('ra_deg'), dec=F('dec_deg'), plate=F('plate_number').astype(int), exp=np.nan_to_num(F('exposure_number')).astype(int), sb=np.nan_to_num(F('spatial_bin')), tacc=F('time_accuracy_days')))
        d['series'] = [x[ix['series']] for x in r]
        sep = np.hypot((d.ra-o['ra'])*np.cos(np.radians(o['dec'])), d.dec-o['dec'])*3600
        d = d[(sep < 60)&(d.m < d.lim-.2)&(d.sb < 9)&d.m.between(o['max']-2.5, o['max']+o['amp']+3.5)&((d.tacc < .1)|d.tacc.isna())].drop_duplicates(['series', 'plate', 'exp'])
        if len(d) >= 150: S.append((o, d.reset_index(drop=True)))
    return S

def smooth(ph, r, w):
    """Periodic template from phase bins, lightly smoothed; returns NB values."""
    b = (ph*NB).astype(int) % NB; n = np.bincount(b, w, NB); s = np.bincount(b, w*r, NB); k = np.array([.25, .5, .25])
    n2 = sum(np.roll(n, i-1)*k[i] for i in range(3)); s2 = sum(np.roll(s, i-1)*k[i] for i in range(3)); return s2/np.maximum(n2, 1e-9)
def look(T, ph):
    x = (ph % 1)*NB-.5; i = np.floor(x).astype(int); f = x-i; return T[i % NB]*(1-f)+T[(i+1) % NB]*f

def period(t, r, P0, span=7000):
    """Refine the catalogue period on the densest stretch of data."""
    c = np.median(t); q = np.argsort(abs(t-c))[:min(len(t), 900)]; tt, rr = t[q]-c, np.clip(r[q], *np.percentile(r[q], [2, 98])); L = np.ptp(tt)
    best = (1e9, P0)
    for f in np.arange(1/P0*(1-3e-4), 1/P0*(1+3e-4)+1e-12, max(.15/L, 6e-4/P0/4000)):
        b = ((tt*f % 1)*20).astype(int); n = np.bincount(b, minlength=20); s = np.bincount(b, rr, 20); v = -(s*s/np.maximum(n, 1)).sum()
        if v < best[0]: best = (v, 1/f)
    return best[1], c

SEG = 2200.                                                                      # about 6 years
def learn(t, m, ser, P0, kind):
    """Template, phase drift by segment and scatter."""
    off = pd.Series(m).groupby(ser).transform('median').values; r = m-off; P, c = period(t, r, P0)
    seg = np.floor((t-2411000)/SEG).astype(int); us = np.unique(seg); d = {s: 0. for s in us}; w = np.ones(len(t)); g = np.arange(100)/100-.5
    # start from the central stretch, then grow outwards
    near = abs(t-c) < 4500; T = smooth(((t[near]-c)/P) % 1, r[near], w[near])
    for it in range(5):
        A = np.zeros((len(us), 100))
        for a, s in enumerate(us):
            q = seg == s; ph = (t[q]-c)/P
            for j, x in enumerate(g): z = r[q]-look(T, ph+x); A[a, j] = np.minimum((z/.25)**2, 9).sum()/2
        # smooth path of phase drift between segments
        D = abs(g[:, None]-g[None]); D = np.minimum(D, 1-D); cost = A[0]+0; back = []
        for a in range(1, len(us)):
            M = cost[:, None]+(D/(.03*(us[a]-us[a-1])**.5+.01))**2/2; back.append(M.argmin(0)); cost = M.min(0)+A[a]
        j = int(cost.argmin()); path = [j]
        for bk in back[::-1]: j = int(bk[j]); path.append(j)
        path = path[::-1]; d = dict(zip(us, g[path])); dv = np.unwrap(np.array(path)/100*2*np.pi)/2/np.pi-.5
        mid = 2411000+(us+.5)*SEG; ph = (t-c)/P+np.interp(t, mid, dv); T = smooth(ph % 1, r, w); z = r-look(T, ph)
        so = pd.Series(z).groupby(ser).transform('median').values; r = r-so; z = z-so; s0 = 1.4826*np.median(abs(z)); w = (abs(z) < 3.5*s0)*1.+1e-6
    return dict(P=P, c=c, mid=mid, dv=dv, T=T, s=max(s0, .08), off=pd.Series(m-r).groupby(ser).median().to_dict(), amp=float(np.ptp(T)))

def loglik(M, t, m, ser, shifts):
    """Log-likelihood of each point at each shifted date (outlier-tolerant)."""
    of = np.array([M['off'].get(x, np.nan) for x in ser]); r = (m-of)[:, None]; tt = t[:, None]+shifts[None]
    z = (r-look(M['T'], (tt-M['c'])/M['P']+np.interp(tt, M['mid'], M['dv'])))/M['s']
    return np.log(.93*np.exp(-z*z/2)/M['s']/2.5066+.07/3.)
