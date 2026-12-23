import numpy as np, pandas as pd
from judge import P, K, SID, i0
Z=np.load('half.npy'); n=np.load('half_n.npy'); typ=np.load('half_typ.npy'); rows=[]
for a in (0,1):
    b=1-a; ba=Z[a].argmax(1); mg=Z[a].max(1)-Z[a][:,i0]; fit=(Z[a].max(1)-typ[a])/np.maximum(n[a],1); fb=(Z[b].max(1)-typ[b])/np.maximum(n[b],1)
    q=np.flatnonzero((mg>=10)&(fit>=-.5)&(n[b]>=5)); bb=Z[b][q].argmax(1)
    rows.append(pd.DataFrame(dict(ix=q,team=a,shift=K[ba[q]],margin=mg[q],nA=n[a][q],nB=n[b][q],other=Z[b][q,ba[q]]-Z[b][q,i0],otherbest=K[bb],otherfit=fb[q])))
R=pd.concat(rows,ignore_index=True)
if __name__=='__main__':
    print('team rejections judged',len(R),'on',R.ix.nunique(),'plates'); print('1 other team prefers new date: %.1f%%'%(100*(R.other>0).mean())); same=(R['shift']-R.otherbest).abs()<=1; print('2 other team names same date: %.1f%%'%(100*same.mean()))
    for lo,hi in ((5,10),(10,20),(20,99)): q=R[(R.nB>=lo)&(R.nB<hi)]; print('   other team has %d-%d clocks: %d cases, prefers %.0f%%, same date %.0f%%'%(lo,hi-1,len(q),100*(q.other>0).mean(),100*((q['shift']-q.otherbest).abs()<=1).mean()))
    full=np.load('score.npy',mmap_mode='r'); g=np.flatnonzero((P.n.values>=40)&(P.dv.abs().values<=20)); g=np.random.default_rng(7).choice(g,2000,replace=False); 
    # a plate given a wrong date by w days has its true date at shift -w; scoring is relative, so recovery means the true date wins among all tested dates
    print('3 true date recovered: %.1f%%'%(100*(full[g].argmax(1)==i0).mean())); print(R['shift'].value_counts().head(12).to_dict())
