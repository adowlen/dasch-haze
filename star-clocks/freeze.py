from judge2 import *
q=R[(R['shift'].abs()==1)&(R.other>0)].copy(); T=P.loc[q.ix].reset_index(drop=True); d=pd.concat([q.reset_index(drop=True),T[['series','plate','exp','t']]],axis=1).sort_values('margin',ascending=False).drop_duplicates('ix'); d['type']='one day'
y=R[(R['shift']==366)&(R.other>0)]; T2=P.loc[y.ix].reset_index(drop=True); e=pd.concat([y.reset_index(drop=True),T2[['series','plate','exp','t']]],axis=1).sort_values('margin',ascending=False).drop_duplicates('ix'); e=e[(e.t>2421229)&(e.t<2421265)]; e['type']='new year 1917'
f=pd.concat([d,e])[['type','series','plate','exp','t','shift']].sort_values(['type','t']); f.to_csv('suspects.csv',index=False); print(f.type.value_counts().to_dict(),'nights',f.t.sub(.2).astype(int).nunique())
