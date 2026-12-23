import sys,json,csv,subprocess,time,threading,gzip,os
from concurrent.futures import ThreadPoolExecutor
B='https://api.starglass.cfa.harvard.edu/public/dasch/dr7/'; lock=threading.Lock(); stop=threading.Event(); T0=time.time(); W,SEC=int(sys.argv[1]),float(sys.argv[2])
def call(ep,d):
    p=subprocess.run(['curl','-sS','-m','80','-w','\n%{http_code}','-H','accept: application/json','-H','content-type: application/json','-d',json.dumps(d),B+ep],capture_output=True); b,_,c=p.stdout.rpartition(b'\n'); c=int(c or 0)
    if c in(403,429): stop.set()
    return c,b
KEEP='date_jd series plate_number mosaic_number solution_number exposure_number magcal_magdep magcal_local magcal_magdep_rms magcal_local_rms limiting_mag_local ra_deg dec_deg time_accuracy_days aflags bflags spatial_bin plate_center_dist_deg'.split()
done={json.loads(l)['hip'] for l in gzip.open('clock3_lc.jsonl.gz','rt')} if os.path.exists('clock3_lc.jsonl.gz') else set()
def go(o):
    if stop.is_set() or time.time()-T0>SEC or o['hip'] in done: return
    c,b=call('querycat',dict(refcat='apass',ra_deg=o['ra'],dec_deg=o['dec'],radius_arcsec=75))
    if c!=200: return
    r=[x for x in csv.DictReader(json.loads(b)) if x['num_matches'] and x['stdmag']]
    # brightest-plausible entry close to the star
    r=[x for x in r if ((float(x['dra_asec'])**2+float(x['ddec_asec'])**2)**.5<65) and o['max']-1.2<float(x['stdmag'])<o['max']+o['amp']+1.5]; r.sort(key=lambda x:-int(x['num_matches'])); lc=[]; use=[]
    for x in r[:1]:
        if int(x['num_matches'])<100: continue
        c,b=call('lightcurve',dict(refcat='apass',ref_number=int(x['ref_number']),gsc_bin_index=int(x['gsc_bin_index'])))
        if c!=200: return
        lc+=[[z[k] for k in KEEP] for z in csv.DictReader(json.loads(b)) if z['magcal_magdep'] and float(z['magcal_magdep'])<50]; use.append((x['ref_number'],x['stdmag'],x['num_matches']))
    with lock:
        with gzip.open('clock3_lc.jsonl.gz','at') as h: h.write(json.dumps(dict(o,use=use,cols=KEEP,rows=lc))+'\n')
O=json.load(open('clocks3.json'))
with ThreadPoolExecutor(W) as ex: list(ex.map(go,O))
n=sum(1 for _ in gzip.open('clock3_lc.jsonl.gz','rt')); print('have',n,'of',len(O),'| %.0f s'%(time.time()-T0),'| asked to slow down' if stop.is_set() else '')
