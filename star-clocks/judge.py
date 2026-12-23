import numpy as np, pandas as pd
P=pd.read_pickle('plates.pkl'); Z=np.load('score.npy'); K=np.load('shifts.npy'); SID=.99726957; i0=int(np.where(K==0)[0][0])
P['best']=K[Z.argmax(1)]; P['margin']=Z.max(1)-Z[:,i0]; P['newt']=P.t+P.best*SID
# numbering order, from recorded dates only (first exposure of each plate)
P['dv']=np.nan; P['med']=np.nan
for s,g in P[P.t.notna()].sort_values(['series','plate','exp']).groupby('series'):
    f=g.drop_duplicates('plate')
    if len(f)<300: continue
    med=f.t.rolling(21,center=True,min_periods=11).median(); wd=(f.t-med).abs().rolling(21,center=True,min_periods=11).median()
    P.loc[f.index,'med']=med; P.loc[f.index,'dv']=f.t-med; P.loc[f.index,'wd']=wd
J=P[(P.n>=8)&P.dv.notna()]; inn=J[J.dv.abs()<=20]; out=J[J.dv.abs()>20]
if __name__=='__main__':
    print('exposures',len(P),'with 8+ clocks',int((P.n>=8).sum()),'median clocks',P.n.median()); print('in order',len(inn),'out of order',len(out))
    print('1 written date wins outright: %.2f%%'%(100*(inn.best==0).mean())); print('2 rejected with margin>=12: %d = %.3f%%'%((inn.margin>=12).sum(),100*(inn.margin>=12).mean()))
    r=out.margin>=12; print('3 out of order rejected: %d of %d = %.1f%%'%(r.sum(),len(out),100*r.mean())); q=out[r]; ok=(q.newt-q.med).abs()<=10; print('4 repaired into order: %d of %d = %.1f%%'%(ok.sum(),len(q),100*ok.mean()))
    print('by clocks:'); b=pd.cut(P.n,[0,2,4,7,12,20,40,200]); print(P[P.dv.abs()<=20].groupby(b,observed=True).agg(plates=('n','size'),wins=('best',lambda x:round((x==0).mean()*100,1)),flagged=('margin',lambda x:int((x>=12).sum()))).to_string())
