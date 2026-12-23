import csv, json
pos={}
for r in csv.DictReader(open('hyg.dat')):
    if r['hip']: pos[r['hip']]=(float(r['ra'])*15,float(r['dec']),float(r['ci'] or 0.4),float(r['pmra'] or 0),float(r['pmdec'] or 0))
out=[];ty={}
for l in open('gcvs_hip.dat',encoding='latin1'):
    f=l.rstrip('\n').split('\t')
    if len(f)<10 or f[0] not in pos: continue
    try: mx,P=float(f[3]),float(f[9])
    except ValueError: continue
    try: mn=float(f[5])
    except ValueError: continue
    amp=mn if f[4]=='1' else mn-mx
    base=f[2].split('/')[0].strip(':()')
    if not any(base.startswith(t) for t in('EA','EB','EW','E','RR','DCEP','CEP','CW','DSCT','SXPHE','BCEP')): continue
    p=pos[f[0]]
    if .15<P<60 and amp>=.4 and 5.8<mx<11.8 and p[1]>-30:
        out.append(dict(hip=f[0],name=f[1].strip(),type=f[2],max=mx,amp=round(amp,2),period=P,epoch=f[8],ra=p[0],dec=p[1],ci=p[2])); ty[base]=ty.get(base,0)+1
json.dump(out,open('clocks.json','w')); print(len(out),'clock stars',ty); print([ (o['name'],o['type'],o['period'],o['amp']) for o in out[:8]])
