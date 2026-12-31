"""Distance between cart and player, read in the same frame, against the speed of the cart."""
import json,sys,glob,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'));import track as T,rail_course as C
laid,_=T.lay(C.NAMES,(np.eye(3),C.ORIGIN));fine=np.array([T.mul(p,T.arc(*T.PIECES[n],n=k/60))[1] for n,p in laid for k in range(60)]);end=json.loads((R/'build/rail_course.json').read_text('utf8'))['legs'][-1]['pos']
for f in sys.argv[1:] or sorted(glob.glob(str(R/'qa/*-drift/trace.json')))[-1:]:
    for m,q in json.loads(Path(f).read_text('utf8'))['runs'].items():
        if len(q[0])!=5:continue
        t=np.array([r[0] for r in q]);d=np.array([r[1] for r in q]);k=[r for r in q if r[2] is not None];kt=np.array([r[0] for r in k]);X=np.array([r[2:] for r in k])
        v=np.linalg.norm(np.diff(X,axis=0),axis=1)/np.diff(kt);V=np.interp(t,(kt[1:]+kt[:-1])/2,v);w=V>150;fast=V>700
        g=lambda a:'median %5.1f p95 %5.1f max %5.1f'%(np.median(a),np.percentile(a,95),a.max()) if len(a) else 'none'
        print(f"{Path(f).parent.name[:11]} {m:9s} every {np.median(np.diff(t))*1000:.0f} ms | moving {g(d[w])} | over 36 km/h {g(d[fast])} | cart off the rails p95 {np.percentile(np.linalg.norm(X[:,None]-fine[None],axis=2).min(1),95):.0f} | end miss {np.linalg.norm(X[-1]-end):.0f}")
