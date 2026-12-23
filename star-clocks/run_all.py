import time, sys, numpy as np, pandas as pd, starclock as k
from multiprocessing import Pool
sh=np.arange(-200,201); yr=np.array([366*n+j for n in range(-15,16) if n for j in (-1,0,1)]); K=np.unique(np.r_[sh,yr]); DT=K*k.SID
def one(a):
    o,d=a; t=d.t.values; m=d.m.values; ser=d.series.values; night=np.floor(t-.2).astype(int); fold=(night*2654435761 % 2**32)//(2**32//k.NF+1); L=np.zeros((len(d),len(K)),np.float32); q=[]
    try:
        for f in range(k.NF):
            tr=fold!=f; te=~tr
            if te.sum()==0: continue
            M=k.learn(t[tr],m[tr],ser[tr],o['period'],o['type']); q.append((M['s'],M['amp']))
            L[te]=np.nan_to_num(k.loglik(M,t[te],m[te],ser[te],DT),nan=0.)
    except Exception as e: return o['name'],None,None,repr(e)
    i=int(np.where(K==0)[0][0]); z=L[:,i]-L[:,:].mean(1); return o['name'],d[['series','plate','exp','t']],L,(np.mean([x[0] for x in q]),np.mean([x[1] for x in q]),float(z.mean()))
if __name__=='__main__':
    t0=time.time(); S=k.load('clock_lc.jsonl.gz'); ids={}; meta=[]; info=[]
    for _,d in S:
        for r in zip(d.series,d.plate,d.exp):
            if r not in ids: ids[r]=len(ids)
    N=len(ids); Z=np.zeros((N,len(K)),np.float32); n=np.zeros(N,int); T=np.full(N,np.nan); print(N,'exposures',len(K),'date shifts',flush=True)
    with Pool(2) as p:
        for a,(nm,x,L,q) in enumerate(p.imap(one,S,chunksize=2)):
            if x is None: print('skip',nm,q); continue
            info.append((nm,)+q)
            if q[2]<.01: continue                       # star carries no usable date information
            ix=np.array([ids[r] for r in zip(x.series,x.plate,x.exp)]); np.add.at(Z,ix,L-L.mean(1,keepdims=True)); np.add.at(n,ix,1); T[ix]=x.t.values
            if a%100==0: print(a,round(time.time()-t0),'s',flush=True)
    P=pd.DataFrame(list(ids),columns=['series','plate','exp']); P['n']=n; P['t']=T; P.to_pickle('plates.pkl'); np.save('score.npy',Z); np.save('shifts.npy',K); pd.DataFrame(info,columns='name scatter amp gain'.split()).to_pickle('stars.pkl'); print('done',round(time.time()-t0),'s; stars used',sum(i[3]>=.01 for i in info),flush=True)
