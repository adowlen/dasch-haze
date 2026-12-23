"""Resumable DASCH DR7 download, using curl as in DASCH's own API guide.
usage: python3 dasch_download.py fields|stars|late|faintfields|faintstars|faintbg  WORKERS  SECONDS"""
import sys,os,json,csv,time,subprocess,math,threading,gzip,io
from concurrent.futures import ThreadPoolExecutor
os.chdir(sys.argv[4] if len(sys.argv)>4 else os.path.dirname(os.path.abspath(__file__)))   # optional 4th argument: data folder
B='https://api.starglass.cfa.harvard.edu/public/dasch/dr7/'
FAINT=sys.argv[1].startswith('faint'); FF='fields_faint.jsonl' if FAINT else 'fields.jsonl'
mode,W,SEC=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); T0=time.time(); lock=threading.Lock(); stop=threading.Event(); stat={}
def call(ep,d):
    p=subprocess.run(['curl','-sS','-m','60','-w','\n%{http_code}','-H','accept: application/json','-H','content-type: application/json','-d',json.dumps(d),B+ep],capture_output=True)
    body,_,code=p.stdout.rpartition(b'\n'); code=int(code or 0)
    with lock: stat[code]=stat.get(code,0)+1
    if code in(403,429): stop.set()          # back off instead of pushing on
    return code,body
def append(f,obj):
    with lock:
        with open(f,'a') as h: h.write(json.dumps(obj)+'\n')
def done(f,k): return {json.loads(l)[k] for l in open(f)} if os.path.exists(f) else set()
def fields(n=700,lo=-25):
    s0=math.sin(math.radians(lo)); g=math.pi*(3-5**.5)
    return [(i,math.degrees(i*g)%360,math.degrees(math.asin(s0+(1-s0)*(i+.5)/n))) for i in range(n)]
def do_field(f):
    if stop.is_set() or time.time()-T0>SEC-40: return
    i,ra,dec=f
    for rad in (1800,1000,500):
        c,b=call('querycat',dict(refcat='apass',ra_deg=ra,dec_deg=dec,radius_arcsec=rad))
        if c!=422: break
        if time.time()-T0>SEC-25: return
    if c!=200: return
    def ok(x):
        try: return (10.8<float(x['stdmag'])<13 if FAINT else 7<float(x['stdmag'])<10.5) and int(x['num_matches'])>200 and abs(float(x['color']))<5
        except ValueError: return False      # some catalogue rows have blank values
    r=[x for x in csv.DictReader(json.loads(b)) if ok(x)]
    if FAINT: r.sort(key=lambda x:(int(x['ref_number'])*2654435761)%2**32)   # arbitrary fixed order
    else: r.sort(key=lambda x:-int(x['num_matches']))
    append(FF,dict(field=i,ra=ra,dec=dec,rad=rad,stars=[{k:x[k] for k in('ref_number','gsc_bin_index','ra_deg','dec_deg','stdmag','color','num_matches','v_flag','mag_flag')} for x in r[:5]]))
COL='date_jd series plate_number mosaic_number solution_number exposure_number x_image y_image mag_iso mag_aper magcal_iso magcal_local magcor_local extinction limiting_mag_local plate_center_dist_deg spatial_bin fwhm_pix ellipticity time_accuracy_days aflags bflags'.split()
COLBG='date_jd plate_number mosaic_number background flux_iso flux_max_adu mag_auto kron_radius iso_area_sqdeg iso_area_0 iso_area_3 iso_area_5'.split()
def do_star(s):
    if stop.is_set() or time.time()-T0>SEC-20: return
    c,b=call('lightcurve',dict(refcat='apass',ref_number=int(s['ref_number']),gsc_bin_index=int(s['gsc_bin_index'])))
    if c!=200: return
    late=mode in('late','faintstars','faintbg'); out=[]; mid=[]
    for x in csv.DictReader(json.loads(b)):
        try:
            if not x['mag_iso'] or float(x['mag_iso'])>90: continue
            t=float(x['date_jd'])
            if mode=='faintbg':                                                  # plate background for the 1980s blue camera
                if x['series']=='dnb': out.append([x[k] for k in COLBG])
                continue
            if not late and 2413500<t<2424500: out.append([x[k] for k in COL])   # 1895-1925 detections
            if late and t>=2437600: out.append([x[k] for k in COL])              # 1962 onward
            if late and 2424500<=t<2437600: mid.append([x[k] for k in COL])      # 1925-1962
        except ValueError: pass
    with lock:
        for f,q in ((('faint_background_dnb.jsonl.gz' if mode=='faintbg' else 'faint_1962_1990.jsonl.gz',out),) if FAINT else (('lightcurves_1962_1990.jsonl.gz',out),('lightcurves_1925_1962.jsonl.gz',mid)) if late else (('lightcurves_1895_1925.jsonl.gz',out),)):
            with gzip.open(f,'at') as h: h.write(json.dumps(dict(ref=s['ref_number'],rows=q))+'\n')
        with open(DONE,'a') as h: h.write(s['ref_number']+'\n')
DONE='faintbg_done.txt' if mode=='faintbg' else 'faint_done.txt' if FAINT else 'late_done.txt' if mode=='late' else 'stars_done.txt'
if mode in('fields','faintfields'): d=done(FF,'field'); jobs=[f for f in fields() if f[0] not in d]; fn=do_field
else:
    d=set(open(DONE).read().split()) if os.path.exists(DONE) else set()
    jobs=list({s['ref_number']:s for l in open(FF) for s in json.loads(l)['stars'] if s['ref_number'] not in d}.values()); fn=do_star
n0=len(jobs)
with ThreadPoolExecutor(W) as ex: list(ex.map(fn,jobs))
d2=len(done(FF,'field')) if mode in('fields','faintfields') else len(set(open(DONE).read().split()))
print(mode,'to do at start',n0,'| finished in all',d2,'| codes',stat,'| %.0f s'%(time.time()-T0),'| stopped early' if stop.is_set() else '')
