import numpy as np, pandas as pd
from judge2 import P, K, R, i0, SID
Z=np.load('third.npy'); n=np.load('third_n.npy'); s=pd.read_csv('suspects.csv'); ids={r:i for i,r in enumerate(zip(P.series,P.plate,P.exp))}; s['ix']=[ids[r] for r in zip(s.series,s.plate,s.exp)]; s['n3']=n[s.ix]; s['third']=[Z[i,np.where(K==k)[0][0]]-Z[i,i0] for i,k in zip(s.ix,s['shift'])]
d=s[(s.type=='one day')&(s.n3>=5)]; rng=np.random.default_rng(2026); bad=set(R.ix); ctl=[]
for _,q in d.iterrows():
    c=np.flatnonzero((P.series==q.series)&((P.t-q.t).abs()<730)&(n>=5)); c=np.array([x for x in c if x not in bad and x not in set(s.ix)]); c=rng.choice(c,min(3,len(c)),replace=False); j=np.where(K==q['shift'])[0][0]
    ctl+=[(P.series[x],P.plate[x],P.exp[x],P.t[x],q['shift'],n[x],Z[x,j]-Z[x,i0]) for x in c]
ctl=pd.DataFrame(ctl,columns='series plate exp t shift n3 third'.split())
if __name__=='__main__':
    print('one-day suspects with 5+ third-team clocks:',len(d),'of',(s.type=='one day').sum()); print('1 third team prefers new date: %d = %.1f%% | median score %.1f'%((d.third>0).sum(),100*(d.third>0).mean(),d.third.median())); print('2 controls preferring the shifted date: %d of %d = %.1f%% | median score %.1f'%((ctl.third>0).sum(),len(ctl),100*(ctl.third>0).mean(),ctl.third.median()))
    b=s[s.type!='one day']; print('3 1917 block: summed score for 1918 %.1f over %d plates, %d clock readings'%(b.third.sum(),(b.n3>0).sum(),b.n3.sum())); print(b[['series','plate','t','n3','third']].round(1).to_string())
    print(d.sort_values('t')[['series','plate','exp','t','shift','n3','third']].round(1).to_string()); s.to_csv('suspects_scored.csv',index=False); ctl.to_csv('controls.csv',index=False)
