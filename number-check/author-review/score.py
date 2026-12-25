"""Scores the author's readings by the rule in plan.md: a jacket date matches a listed Universal Time date if it is that day or up to two days before."""
import pandas as pd
K=pd.read_csv('key.csv').merge(pd.read_csv('answers.csv'),on='code'); d=lambda s:pd.to_datetime(s.str[:10]) if s.notna().any() else s
e=pd.to_datetime(K.evening); a=(d(K.archive_utc)-e).dt.days; p=(pd.to_datetime(K.proposed_utc.str[:10],errors='coerce')-e).dt.days
K['matches_archive']=a.between(0,2); K['matches_proposed']=p.between(0,2)
K['result']=['archive date confirmed' if g=='check' and x else 'archive date not confirmed' if g=='check' else 'supports correction' if y and not x else 'against correction' if x and not y else 'cannot tell' for g,x,y in zip(K.group,K.matches_archive,K.matches_proposed)]
K.to_csv('scored.csv',index=False); print(K[['code','group','plate','archive_utc','proposed_utc','as_typed','result']].to_string(index=False)); print(K.groupby(['group','result']).size().to_string())
