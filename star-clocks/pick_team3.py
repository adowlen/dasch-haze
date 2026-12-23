"""Third team: periodic variables in Stellarium's copy of the GCVS that have a Gaia number but no Hipparcos number. Needs astropy-healpix."""
import json, gzip, numpy as np
from astropy_healpix import HEALPix
from astropy import units as u
t = gzip.decompress(open('gcvs_new.cat', 'rb').read()).decode('latin1').splitlines(); used = {o['name'] for o in json.load(open('clocks.json'))}; hp = HEALPix(nside=4096, order='nested'); out = []
for l in t:
    f = l.split('\t')
    if l[:1] == '#' or len(f) < 10 or f[1].strip() in used: continue
    try: mx, P, mn = float(f[3]), float(f[9]), float(f[5])
    except ValueError: continue
    amp = mn if f[4] == '1' else mn-mx; b = f[2].split('/')[0].strip(':()')
    if not b.startswith(('EA', 'EB', 'RR', 'DCEP', 'CEP', 'CW')) or b.startswith('RRC'): continue
    if .2 < P < 40 and amp >= .7 and mx < 12.6 and len(f[0]) > 9: out.append((f[0], f[1].strip(), f[2], mx, amp, P))
lon, lat = hp.healpix_to_lonlat(np.array([int(o[0]) for o in out])//34359738368)      # a Gaia number encodes the sky position
json.dump([dict(hip=o[0], name=o[1], type=o[2], max=o[3], amp=round(o[4], 2), period=o[5], epoch='', ra=float(a), dec=float(b)) for o, a, b in zip(out, lon.to_value(u.deg), lat.to_value(u.deg)) if b > -30], open('clocks3.json', 'w'))
