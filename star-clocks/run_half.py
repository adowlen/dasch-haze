import time, numpy as np, pandas as pd, starclock as k
from multiprocessing import Pool
from run_all import K, DT
def one(a):
    o,d=a; t=d.t.values; m=d.m.values; ser=d.series.values; night=np.floor(t-.2).astype(int); fold=(night*2654435761 % 2**32)//(2**32//k.NF+1); L=np.zeros((len(d),len(K)),np.float32)
    for f in range(k.NF):
        te=fold==f
        if te.any(): M=k.learn(t[~te],m[~te],ser[~te],o['period'],o['type']); L[te]=np.nan_to_num(k.loglik(M,t[te],m[te],ser[te],DT),nan=0.)
    i=int(np.where(K==0)[0][0]); return int(o['hip'])%2,d[['series','plate','exp']],L,float((L[:,i]-L.mean(1)).mean()),float(np.median(L[:,i]))
if __name__=='__main__':
    t0=time.time(); S=k.load('clock_lc.jsonl.gz'); P=pd.read_pickle('plates.pkl'); ids={r:i for i,r in enumerate(zip(P.series,P.plate,P.exp))}; N=len(P)
    Z=np.zeros((2,N,len(K)),np.float32); n=np.zeros((2,N),int); typ=np.zeros((2,N)); ns=[0,0]
    with Pool(2) as p:
        for h,x,L,g,ty in p.imap(one,S,chunksize=2):
            if g<.01: continue
            ix=np.array([ids[r] for r in zip(x.series,x.plate,x.exp)]); np.add.at(Z[h],ix,L); np.add.at(n[h],ix,1); np.add.at(typ[h],ix,ty); ns[h]+=1
    np.save('half.npy',Z); np.save('half_n.npy',n); np.save('half_typ.npy',typ); print('teams',ns,round(time.time()-t0),'s')
