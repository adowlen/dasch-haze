"""Phase 3: correct for plate background, then apply the four pass marks in phase3_gates.md. Quiet years only.
usage: python3 phase3_background.py DATA_DIR      (needs faint_background_dnb.jsonl.gz as well as the phase 2 files)"""
import sys, os, gzip, json
import numpy as np, pandas as pd
import haze_test as h, chichon_test as c, phase2_checks as p2

def load(folder):
    d, n = c.load(folder); st, rows = {}, []
    order, seen = {}, set()
    for l in gzip.open(os.path.join(folder, 'faint_1962_1990.jsonl.gz'), 'rt'):      # same star numbering as chichon_test.load
        r = json.loads(l)['ref']
        if r not in seen: seen.add(r); order[r] = len(order)
    done = set()
    for l in gzip.open(os.path.join(folder, 'faint_background_dnb.jsonl.gz'), 'rt'):
        j = json.loads(l)
        if j['ref'] in done or j['ref'] not in order: continue
        done.add(j['ref'])
        for x in j['rows']:
            if x[3]: rows.append((order[j['ref']], int(x[1]), int(x[2]), float(x[0]), float(x[3])))
    b = pd.DataFrame(rows, columns=['star', 'plate_number', 'mosaic_number', 'date_jd', 'bg']).drop_duplicates(['star', 'plate_number', 'mosaic_number', 'date_jd'])
    d = d.merge(b, on=['star', 'plate_number', 'mosaic_number', 'date_jd'], how='left'); got = d.bg.notna().mean()
    d = d[d.bg.notna()&~c.hidden(d.yr.values)]
    d['g'] = (d.bg-d.groupby('plate_number').bg.transform('median'))/500.
    return d, n, got

def fit3(d, offs, meas='mag_iso', mode='level', B=(10.9, 12.9), altmin=12, lim=13.3, minn=40, inject=None):
    """As phase2_checks.fit2, plus the background around each star (mode 'none', 'level' or 'level+brightness')."""
    q = d.B.between(*B)&(d.alt > altmin)&(d.mag_iso > -25)&(d.mag_aper < 50)&(d.limiting_mag_local > lim)&(d.fwhm_pix < 40)&(d.ellipticity < .7)
    e = d[q].sort_values('plate_number', kind='stable'); pn = e.plate_number.values; ed = np.r_[0, np.flatnonzero(np.diff(pn))+1, len(pn)]
    m, X, col, star, G = e[meas].values, e.X.values, e.color.values-.6, e.star.values, e.g.values
    x, y = (e.x_image.values-8685)/10900, (e.y_image.values-11020)/10900; r2 = x*x+y*y
    b = e.B.values-12+np.nan_to_num(offs[star]); yr = e.yr.values; P, res = [], np.full(len(m), np.nan)
    for i, j in zip(ed[:-1], ed[1:]):
        if j-i < minn: continue
        s = slice(i, j); mm, bb, ok = m[s], b[s], np.ones(j-i, bool)
        nz = [col[s], r2[s]-.5, (r2[s]-.5)**2]+([G[s]] if mode != 'none' else [])+([G[s]*bb] if mode == 'level+brightness' else []); K = len(nz)
        Z = np.c_[np.array(nz).T, X[s]-1.3, x[s], y[s], r2[s]*x[s], r2[s]*y[s]]; p = np.r_[np.polyfit(bb, mm, 2)[::-1], np.zeros(K+5)]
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
        N = np.c_[np.ones(n), E[ok], E[ok]**2, w[:, None]*Z[ok][:, :K]]/sl; T = w[:, None]*Z[ok][:, K:]/sl; r = (mm-f)[ok]/sl
        Q, _ = np.linalg.qr(N); Tp = T-Q@(Q.T@T); v = r+T@p[3+K:]; v = v-Q@(Q.T@v)
        res[i:j][ok] = ((mm-f)/s1)[ok]; P.append((pn[i], e.date_jd.values[i], yr[i], n, sl, (r**2).sum()/(n-8-K), Tp.T@Tp, Tp.T@v))
    o = pd.DataFrame([z[:6] for z in P], columns='plate jd yr n gamma s2'.split())
    return o, np.array([z[6] for z in P]), np.array([z[7] for z in P]), pd.Series(res).groupby(star).median()

def judge(d, n, az, meas, mode):
    off = np.zeros(n)
    for _ in range(2): sr = fit3(d, off, meas, mode)[3]; off[sr.index] = np.nan_to_num(off[sr.index]+sr.values)
    def cam(inj=None): o, A, bv, _ = fit3(d, off, meas, mode, inject=inj); H, u = h.whiten(A, bv); return o, H, u, o.s2.values
    cm = cam(); sc = c.scatter(cm); tab = {s: c.value(cm, sc, s) for s in c.QUIET}; pl, ns = c.quiet_noise(tab); add = .13*1.086
    ci = cam(lambda y: add*((h.season(y) == 1979)|(h.season(y) == 1987))); rec = [(c.value(ci, sc, s)[0]-tab[s][0])/add for s in (1979, 1987)]
    o, H, u, s2 = cm; y = o.yr.values; a = az.reindex(o.plate.values).values; spread = []; txt = []
    for lab, keep in (('1976-82', y < 1982.25), ('1986-89', y > 1986.5)):
        v = {}
        for i, nm in enumerate('NESW'):
            q = keep&((((a+45) % 360)//90) == i)
            if q.sum() >= 100: be, se, _ = h.robust(H, u, s2, np.flatnonzero(q), sc[[0, 1, 1, 2, 2]]**2); v[nm] = (round(float(be[0]), 2), round(float(se[0]), 2))
        spread.append(max(z[0] for z in v.values())-min(z[0] for z in v.values())); txt.append(lab+' '+str(v))
    k = [tab[s][0] for s in c.QUIET]; g = [all(.9 <= r <= 1.1 for r in rec), all(.2 <= z <= .7 for z in k), max(spread) <= .15, ns <= .07]
    print('\n%s, background %s, %d plates' % (meas, mode, len(o))); print('  1 artificial haze recovered', np.round(rec, 2), 'PASS' if g[0] else 'FAIL')
    print('  2 season readings', np.round(k, 2), 'PASS' if g[1] else 'FAIL'); print('  3 direction spread', np.round(spread, 2), 'PASS' if g[2] else 'FAIL', '|', '; '.join(txt))
    print('  4 quiet-year noise %.3f' % ns, 'PASS' if g[3] else 'FAIL', '| typical season error %.3f' % np.median([tab[s][1] for s in c.QUIET]), flush=True); return all(g)

if __name__ == '__main__':
    d, n, got = load(sys.argv[1]); az = p2.lowdir(d, 42.5033, -71.5583); print('background matched for %.1f%% of rows' % (100*got))
    z = d[d.alt > 12]; print('median background relative to plate, by altitude (units of 500 counts):', z.groupby(pd.cut(z.alt, [12, 20, 30, 40, 50, 60, 75, 90]), observed=True).g.median().round(2).to_dict())
    ok = [judge(d, n, az, a, b) for a, b in (('mag_iso', 'none'), ('mag_iso', 'level'), ('mag_iso', 'level+brightness'), ('mag_aper', 'level'), ('mag_aper', 'level+brightness'))]
    print('\nAny version with background correction passing all four:', any(ok[1:]))
