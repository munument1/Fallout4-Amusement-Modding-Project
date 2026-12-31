"""Compare a recorded rails ride with the plan: place on the track, speed, rider spacing. Also lays out the shots."""
import json,sys,glob,math,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];D=Path(sys.argv[1]) if len(sys.argv)>1 else Path(sorted(glob.glob(str(R/'qa/*-rails-*/trace.json')))[-1]).parent
d=json.loads((D/'trace.json').read_text('utf8'));plan=json.loads((R/'build/rail_course.json').read_text('utf8'))
P=np.array([plan['rails'][0]['pos']]+[l['pos'] for l in plan['legs']]);S=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);W=np.concatenate([[0],np.cumsum([l['t'] for l in plan['legs']])])
fine=np.linspace(0,S[-1],6000);F=np.stack([np.interp(fine,S,P[:,k]) for k in range(3)],1)
for m,q in d['runs'].items():
    q=np.array(q,float);t=q[:,0];g=np.linalg.norm(q[:,None,1:4]-F[None],axis=2);s=fine[g.argmin(1)];off=g.min(1)
    print(m,'samples',len(q),'reached %.0f%%'%(100*s.max()/S[-1]),'| off the track p95 %.1f max %.1f'%(np.percentile(off,95),off.max()),'| rider spacing median %.1f p95 %.1f max %.1f'%tuple(np.percentile(np.linalg.norm(q[:,1:4]-q[:,8:11],axis=1),[50,95,100])),'| longest gap between samples %.2f s'%np.diff(t).max())
    print('   place on course -> planned speed / measured speed (km/h)')
    for a in np.arange(0,S[-1]-600,1024):
        w=(np.interp(a+1024,S,W)-np.interp(a,S,W));i=np.searchsorted(s,a);j=np.searchsorted(s,min(a+1024,S[-1]-5))
        if j<len(t) and j>i:print('   rail %2d height %5.0f | %5.1f / %5.1f'%(a//1024+1,np.interp(a,S,P[:,2])-P[0,2],1024/w/70*3.6,(s[j]-s[i])/(t[j]-t[i])/70*3.6))
    print('   time planned %.1f, taken to 99%% %.1f'%(W[-1],t[np.argmax(s>=.99*S[-1])] if s.max()>=.99*S[-1] else -1))
sh=d.get('shots',[]);k=max(1,len(sh)//16)
im=Image.new('RGB',(1920,1080))
for i,(t,n) in enumerate(sh[::k][:16]):
    a=Image.open(D/(n+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(a).text((8,8),'%.1f s'%t,fill=(255,0,0));im.paste(a,(i%4*480,i//4*270))
im.save(sys.argv[2] if len(sys.argv)>2 else D/'sheet.jpg')
