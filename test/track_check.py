"""Offline checks of src/track.py. No game is started."""
import sys,random,time,json,math,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'));import track as T
def measured():
    import vanilla_rails as V
    b=V.BA2(V.DATA/'DLCNukaWorld - Main.ba2');S={k:V.shapes(b.get(V.P+'dlc04_rc_rail01_'+k+'.nif'))[1][1] for k in T.PIECES};a=S['straight'];worst=0
    for k,p in S.items():
        for u in np.unique(np.round(-a[:,0],0)):
            m=np.abs(-a[:,0]-u)<.6;q=a[m].copy();x=-q[:,0].mean();f,c=T.arc(*T.PIECES[k],n=x/T.LEN);q[:,0]+=x;worst=max(worst,np.abs(q@f.T+c-p[m]).max())
    return worst
print('largest distance between the formula and the game\'s rails',round(float(measured()),2),'GU')
rng=random.Random(5);I=(np.eye(3),np.zeros(3));t0=time.time()
# 1. joints: a closed course in shuffled order, then broken in four ways
def loop(names):
    base,end=T.lay(names);(add,miss),=T.close(end,I,old=T.line([n for n,_ in base],[p for _,p in base]),floor=-60)[0];P,gap,kink=T.bend(add,end,I);return base,add,P,gap,kink,miss
head=['straight','up02','straight','down02','turn02','turn02','down01','up01','turn01']
base,add,P,gap,kink,miss=loop(head);full=base+list(zip(add,P));ids=list(range(len(full)));rng.shuffle(ids);D={i:full[k] for k,i in enumerate(ids)};st=ids[0]
print('course',len(base),'player rails +',len(add),'added:',' '.join(add));print('before bending',round(miss),'GU off; after: gap',round(gap,3),'GU, largest joint angle',round(kink,2),'deg')
print('whole     ',{k:v for k,v in T.check(D,st).items() if k in('ok','why')})
E1=dict(D);gone=ids[6];E1.pop(gone);r=T.check(E1,st);print('one missing',r['ok'],r['why'],'after rail',ids.index(r['at'])+1,'nearest start',round(r['nearest'][0]))
E2=dict(D);n,(a,b)=E2[ids[5]];E2[ids[5]]=(n,(a,b+[0,30,0]));r=T.check(E2,st);print('one moved 30',r['ok'],r['why'],'after rail',ids.index(r['at'])+1,'nearest start',round(r['nearest'][0]))
E3=dict(D);E3['x']=('turn03',D[ids[4]][1]);r=T.check(E3,st);print('fork      ',r['ok'],r['why'],'after rail',ids.index(r['at'])+1)
E4=dict(D);E4['y']=('straight',(np.eye(3),np.array([9e3,9e3,0])));r=T.check(E4,st);print('stray     ',r['ok'],r['why'])
# 2. speed
names=[n for n,_ in full];pose=[p for _,p in full];lift=[0,1,2,3];brake=[len(names)-1]
q=T.run(names,pose,lift=lift,brake=brake)
print('ride %.0f GU, %.0f s, top %.0f km/h, %d legs, biggest speed step between legs %.0f GU/s, side load %.2f g, stall %s'%(q['length'],q['seconds'],q['top']/70*3.6,len(q['legs']),q['jump'],q['side_g'],q['stall']))
bad=T.run(['straight','up02','straight','down02'],[p for _,p in T.lay(['straight','up02','straight','down02'])[0]],v0=200);print('no chain on the hill: stall at',bad['stall'])
# 3. auto connection on random unfinished courses
ok=[];N=60;own=0
for _ in range(N):
    names=['straight'];h=0
    for _ in range(rng.randint(3,9)):
        k=rng.choice(['straight','turn01','turn02','turn03','turn04','up','down'])
        if k=='up' or(k=='down'and h>0):
            z=rng.choice(['01','02']);h+=1 if k=='up'else-1;names+=['up'+z,'down'+z]if k=='up'else['down'+z,'up'+z]
        elif k!='down':names.append(k)
    base,end=T.lay(names);old=T.line(names,[p for _,p in base])
    if T.crash(old[1:],old[:1]):own+=1;continue             # the random course already runs through itself
    t=time.time();got,tried=T.close(end,I,old=old,floor=-60);dt=time.time()-t
    if not got:ok.append((False,len(names),0,0,0,dt,tried));continue
    P,gap,kink=T.bend(got[0][0],end,I);ok.append((gap<.5 and kink<=2,len(names),len(got[0][0]),gap,kink,dt,tried))
g=[o for o in ok if o[0]];print('auto connection',len(g),'of',len(ok),'(%d random courses crossed themselves and were skipped)'%own,'| added rails median',np.median([o[2] for o in g]),'max',max(o[2] for o in g),'| joint angle median %.2f max %.2f'%(np.median([o[4] for o in g]),max(o[4] for o in g)),'| tried',max(o[6] for o in ok),'| %.2f s each'%np.mean([o[5] for o in ok]))
print('failed',[(o[1],o[2],round(o[3],1),round(o[4],1)) for o in ok if not o[0]][:12]);print('total %.0f s'%(time.time()-t0))
