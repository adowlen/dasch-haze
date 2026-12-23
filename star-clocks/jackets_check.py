import json, numpy as np, pandas as pd
P=pd.read_pickle('plates.pkl'); K=json.load(open('reader_key.json')); s=pd.read_csv('suspects_scored.csv')
# what the blind reader wrote: Julian day if written, otherwise the night (evening date) and whether the plate was exposed after local midnight
jd={'ac33674':2428701.767,'ac19635':2421595.717,'ac19689':2421610.506,'fa07764':2430965.785,'ai41473':2432567,'ac36588':2430234.744,'ac29879':2426746.500,'ai40704':2432173,'rl00978':2428400.657,'ac29700':2426681,'bi01530':2431286,'ac24471':2423035.788,'ac29880':2426746.546,'dsb00601':2444022.524,'ac22183':2422326.599,'ac31823':2427476.668,'ac19642':2421598.462}
night={'fa12517':'1951-01-15','fa11300':'1949-08-21','dnb00237':'1969-01-12','fa12513':'1951-01-14','ai42512':'1950-01-22','dnb06291':'1988-08-06'}
import re
for grp,L in K.items():
    print(grp)
    for p in L:
        a,b=re.match(r'([a-z]+)(\d+)',p).groups(); r=P[(P.series==a)&(P.plate==int(b))&P.t.notna()].iloc[0]; q=s[(s.series==a)&(s.plate==int(b))]; new=r.t+(q['shift'].iloc[0]*.99726957 if len(q) else np.nan)
        if p in jd: j=jd[p]; whole=j==int(j); w=lambda t: (np.floor(t)==j) if whole else abs(t-j)<.1; txt='jacket JD %.3f'%j
        else: e=(pd.Timestamp(night[p])-pd.Timestamp('2000-01-01')).days+2451545; w=lambda t: e+.05<t<e+1.05; txt='jacket night of %s (JD %d-%d)'%(night[p],e,e+1)
        print('  %-9s written %.3f  clocks %s  %s  | jacket matches written date: %s, clock date: %s'%(p,r.t,'%.3f'%new if len(q) else '   -   ',txt,bool(w(r.t)),bool(w(new)) if len(q) else '-'))
