"""Phase 2 checks, quiet years only. El Chichon (1982.25-1986.5) is never fitted here.
usage: python3 phase2_checks.py DATA_DIR
DATA_DIR holds the files made by dasch_download.py: fields.jsonl, lightcurves_1895_1925.jsonl.gz, fields_faint.jsonl, faint_1962_1990.jsonl.gz.
1. Response-curve fit: haze, colour and lens terms act on star brightness inside the plate's curved response.
2. Does artificial haze come back, how steady are quiet years, and does the reading depend on compass direction?"""
import sys
import numpy as np, pandas as pd
import haze_test as h, chichon_test as c

def fit2(d, offs, meas='mag_iso', B=(10.9, 12.9), altmin=12, lim=13.3, minn=40, inject=None):
    q = d.B.between(*B)&(d.alt > altmin)&(d.mag_iso > -25)&(d.mag_aper < 50)&(d.limiting_mag_local > lim)&(d.fwhm_pix < 40)&(d.ellipticity < .7)
    e = d[q].sort_values('plate_number', kind='stable'); pn = e.plate_number.values; ed = np.r_[0, np.flatnonzero(np.diff(pn))+1, len(pn)]
    m, X, col, star = e[meas].values, e.X.values, e.color.values-.6, e.star.values
    x, y = (e.x_image.values-8685)/10900, (e.y_image.values-11020)/10900; r2 = x*x+y*y
    b = e.B.values-12+np.nan_to_num(offs[star]); yr = e.yr.values; P, res = [], np.full(len(m), np.nan)
    for i, j in zip(ed[:-1], ed[1:]):
        if j-i < minn: continue
        s = slice(i, j); mm, bb, ok = m[s], b[s], np.ones(j-i, bool)
        Z = np.c_[col[s], r2[s]-.5, (r2[s]-.5)**2, X[s]-1.3, x[s], y[s], r2[s]*x[s], r2[s]*y[s]]
        p = np.r_[np.polyfit(bb, mm, 2)[::-1], np.zeros(8)]
        def model(p): E = bb+Z@p[3:]; return p[0]+p[1]*E+p[2]*E*E, p[1]+2*p[2]*E, E
        def step(p, use): f, s1, E = model(p); return p+np.linalg.lstsq(np.c_[np.ones(j-i), E, E*E, s1[:, None]*Z][use], (mm-f)[use], rcond=None)[0]
        if inject is not None:
            for _ in range(6): p = step(p, ok)
            E = model(p)[2]; a = inject(yr[s])*X[s]; mm = mm+p[1]*a+p[2]*((E+a)**2-E**2)
        good = True
        for it in range(10):
            p = step(p, ok)
            if not np.isfinite(p).all() or abs(p[3:]).max() > 30: good = False; break
            r = mm-model(p)[0]
            if it >= 3: ok = abs(r) < 3.5*1.4826*np.median(abs(r[ok]-np.median(r[ok])))
            if ok.sum() < minn: good = False; break
        if not good: continue
        f, s1, E = model(p); sl = np.median(s1[ok]); w = s1[ok]; n = ok.sum()
        if sl < .3 or sl > 4 or (w < .15).mean() > .02: continue
        N = np.c_[np.ones(n), E[ok], E[ok]**2, w[:, None]*Z[ok][:, :3]]/sl; T = w[:, None]*Z[ok][:, 3:]/sl; r = (mm-f)[ok]/sl
        Q, _ = np.linalg.qr(N); Tp = T-Q@(Q.T@T); v = r+T@p[6:]; v = v-Q@(Q.T@v)
        res[i:j][ok] = ((mm-f)/s1)[ok]; P.append((pn[i], e.date_jd.values[i], yr[i], n, sl, (r**2).sum()/(n-11), Tp.T@Tp, Tp.T@v))
    o = pd.DataFrame([z[:6] for z in P], columns='plate jd yr n gamma s2'.split())
    return o, np.array([z[6] for z in P]), np.array([z[7] for z in P]), pd.Series(res).groupby(star).median()

def lowdir(e, lat, lon):
    """Compass direction of the lowest quarter of stars on each plate."""
    e = e[e.alt > 12]; jd = e.date_jd.values; T = (jd-2451545)/36525; R = np.pi/180; la = lat*R
    H_ = (280.46061837+360.98564736629*(jd-2451545)+lon)*R-(e.ra.values+T*4612.4/3600)*R; de = e.dec.values*R
    z = np.arctan2(-np.cos(de)*np.sin(H_), np.sin(de)*np.cos(la)-np.cos(de)*np.cos(H_)*np.sin(la))
    q = e.assign(s=np.sin(z), k=np.cos(z))[e.groupby('plate_number').alt.rank(pct=True) <= .25]; g = q.groupby('plate_number')[['s', 'k']].mean()
    return pd.Series(np.degrees(np.arctan2(g.s, g.k)) % 360, index=g.index)

def bydir(o, H, u, s2, var, az, keep, label):
    a = az.reindex(o.plate.values).values; out = []
    for i, nm in enumerate('NESW'):
        q = keep&((((a+45) % 360)//90) == i)
        if q.sum() >= 40: be, se, _ = h.robust(H, u, s2, np.flatnonzero(q), var); out.append('%s %.2f+-%.2f (%d plates)' % (nm, be[0], se[0], q.sum()))
    print(label, ' | '.join(out), flush=True)

if __name__ == '__main__':
    d, n = c.load(sys.argv[1]); d = d[~c.hidden(d.yr.values)]
    for meas in ('mag_iso', 'mag_aper'):
        off = np.zeros(n)
        for _ in range(2): sr = fit2(d, off, meas)[3]; off[sr.index] = np.nan_to_num(off[sr.index]+sr.values)
        def cam(inj=None): o, A, bv, _ = fit2(d, off, meas, inject=inj); H, u = h.whiten(A, bv); return o, H, u, o.s2.values
        cm = cam(); sc = c.scatter(cm); tab = {s: c.value(cm, sc, s) for s in c.QUIET}; pl, ns = c.quiet_noise(tab); add = .13*1.086
        ci = cam(lambda y: add*((h.season(y) == 1979)|(h.season(y) == 1987))); rec = [(c.value(ci, sc, s)[0]-tab[s][0])/add for s in (1979, 1987)]
        print('dnb', meas, '| reading by season', {s: round(v[0], 2) for s, v in tab.items()}, '| quiet-year noise %.3f' % ns, '| artificial haze recovered', np.round(rec, 2), flush=True)
        if meas == 'mag_iso':
            az = lowdir(d, 42.5033, -71.5583); y = cm[0].yr.values
            for lab, q in (('1976-82', y < 1982.25), ('1986-89', y > 1986.5)): bydir(*cm, sc[[0, 1, 1, 2, 2]]**2, az, q, 'Oak Ridge dnb '+lab)
    E, rf = h.load(sys.argv[1])
    for k in E:
        dq = E[k][~h.hidden(E[k].yr.values)]; of = np.zeros(len(rf))
        for _ in range(2): sr = h.fitplates(dq, of)[3]; of[sr.index] = np.nan_to_num(of[sr.index]+sr.values)
        o, A, bv, _ = h.fitplates(dq, of); H, u = h.whiten(A, bv); y = o.yr.values; var = h.scatter(H, u, o.s2.values, y); az = lowdir(dq, *h.SITE[k])
        for lab, q in (('1905-12', (y > 1905)&(y < 1912.4)), ('1915-22', (y > 1914.6)&(y < 1922.5))): bydir(o, H, u, o.s2.values, var, az, q, 'Cambridge '+k+' '+lab)
