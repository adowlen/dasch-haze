"""Resumable DASCH DR7 download, using curl as in DASCH's own API guide.
usage: python3 dasch_download.py fields|stars  WORKERS  SECONDS"""
import sys,os,json,csv,time,subprocess,math,threading,gzip,io
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
B='https://api.starglass.cfa.harvard.edu/public/dasch/dr7/'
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
        try: return 7<float(x['stdmag'])<10.5 and int(x['num_matches'])>200 and abs(float(x['color']))<5
        except ValueError: return False      # some catalogue rows have blank values
    r=[x for x in csv.DictReader(json.loads(b)) if ok(x)]
    r.sort(key=lambda x:-int(x['num_matches']))
    append('fields.jsonl',dict(field=i,ra=ra,dec=dec,rad=rad,stars=[{k:x[k] for k in('ref_number','gsc_bin_index','ra_deg','dec_deg','stdmag','color','num_matches','v_flag','mag_flag')} for x in r[:5]]))
COL='date_jd series plate_number mosaic_number solution_number exposure_number x_image y_image mag_iso mag_aper magcal_iso magcal_local magcor_local extinction limiting_mag_local plate_center_dist_deg spatial_bin fwhm_pix ellipticity time_accuracy_days aflags bflags'.split()
def do_star(s):
    if stop.is_set() or time.time()-T0>SEC-20: return
    c,b=call('lightcurve',dict(refcat='apass',ref_number=int(s['ref_number']),gsc_bin_index=int(s['gsc_bin_index'])))
    if c!=200: return
    out=[]
    for x in csv.DictReader(json.loads(b)):
        try:
            if 2413500<float(x['date_jd'])<2424500 and x['mag_iso'] and float(x['mag_iso'])<90: out.append([x[k] for k in COL])   # 1895-1925 detections
        except ValueError: pass
    with lock:
        with gzip.open('lightcurves_1895_1925.jsonl.gz','at') as h: h.write(json.dumps(dict(ref=s['ref_number'],rows=out))+'\n')
        with open('stars_done.txt','a') as h: h.write(s['ref_number']+'\n')
if mode=='fields': d=done('fields.jsonl','field'); jobs=[f for f in fields() if f[0] not in d]; fn=do_field
else:
    d=set(open('stars_done.txt').read().split()) if os.path.exists('stars_done.txt') else set()
    jobs=[s for l in open('fields.jsonl') for s in json.loads(l)['stars'] if s['ref_number'] not in d]; fn=do_star
n0=len(jobs)
with ThreadPoolExecutor(W) as ex: list(ex.map(fn,jobs))
d2=len(done('fields.jsonl','field')) if mode=='fields' else len(open('stars_done.txt').read().split())
print(mode,'to do at start',n0,'| finished in all',d2,'| codes',stat,'| %.0f s'%(time.time()-T0),'| stopped early' if stop.is_set() else '')
