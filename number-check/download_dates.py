# every logged exposure covering each point of a sky grid; keeps one row per exposure
import json,csv,subprocess,time,sys,os,pickle,threading
import numpy as np
from concurrent.futures import ThreadPoolExecutor,as_completed
from astropy_healpix import HEALPix
nside=int(sys.argv[1]); W=int(sys.argv[2])
hp=HEALPix(nside=nside,order='nested'); lon,lat=hp.healpix_to_lonlat(np.arange(hp.npix)); pts=np.c_[lon.deg,lat.deg]
order=np.random.default_rng(1).permutation(len(pts))
DB='db.pkl'; D,done=(pickle.load(open(DB,'rb')) if os.path.exists(DB) else ({},set())); stop=threading.Event()
def q(i):
    if stop.is_set(): return i,None
    b=json.dumps({'ra_deg':round(pts[i,0],4),'dec_deg':round(pts[i,1],4)})
    for k in range(5):
        r=subprocess.run(['curl','-sS','-m','150','-w','\n%{http_code}','-H','content-type: application/json','-d',b,'https://api.starglass.cfa.harvard.edu/public/dasch/dr7/queryexps'],capture_output=True)
        body,_,c=r.stdout.rpartition(b'\n')
        if c==b'200':
            try: return i,list(csv.DictReader(json.loads(body)))
            except Exception: pass
        if c==b'429': time.sleep(60)
        else: time.sleep(10*(k+1))
    return i,None
t0=time.time(); todo=[i for i in order if (nside,i) not in done]; fail=0
with ThreadPoolExecutor(W) as ex:
    for m,f in enumerate(as_completed([ex.submit(q,i) for i in todo]),1):
        i,rows=f.result()
        if rows is None: fail+=1; continue
        new=0
        for r in rows:
            k=(r['series'],int(r['platenum']),r['expnum'],r['expdate'])
            if k not in D: D[k]=(r['scannum'],r['exptime'],r['ra'],r['dec'],r['wcssource']); new+=1
        done.add((nside,i))
        if m%20==0 or m==len(todo):
            pickle.dump((D,done),open('tmp.pkl','wb')); os.replace('tmp.pkl',DB)
            print(m,'of',len(todo),'new',new,'exposures',len(D),'plates',len({k[:2] for k in D}),'fail',fail,'min %.1f'%((time.time()-t0)/60),flush=True)
print('DONE',flush=True)
