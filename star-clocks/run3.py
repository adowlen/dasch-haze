import time, numpy as np, pandas as pd, starclock as k
from multiprocessing import Pool
from run_half import one, K
if __name__=='__main__':
    t0=time.time(); S=k.load('clock3_lc.jsonl.gz'); P=pd.read_pickle('plates.pkl'); ids={r:i for i,r in enumerate(zip(P.series,P.plate,P.exp))}; N=len(P); Z=np.zeros((N,len(K)),np.float32); n=np.zeros(N,int); used=0; print(len(S),'stars with data',flush=True)
    i0=int(np.where(K==0)[0][0])
    with Pool(2) as p:
        for h,x,L,g,ty in p.imap(one,S,chunksize=2):
            if g<.01: continue
            r=[ids.get(q,-1) for q in zip(x.series,x.plate,x.exp)]; r=np.array(r); ok=r>=0; np.add.at(Z,r[ok],L[ok]); np.add.at(n,r[ok],1); used+=1
    np.save('third.npy',Z); np.save('third_n.npy',n); print('third team stars used',used,round(time.time()-t0),'s')
