"""Does a ready-made coaster leave rails that are not in its plan?  Lays one after the other and compares every rail in the world with the plan.
python test/extra.py [keys]"""
import sys,time,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'film'),str(R/'src')]
import lab as L,workshop as W,film as M,prefabs as F,coaster_kit as B
def rails(s,low):
    o={};names={v:k for k,v in B.PIECE.items()}
    for i in range(low,s.mark()+3):
        g=s.pos(i)
        if g:
            n=names.get(int(g['baseId'],16)-s.base)
            if n:o[i]=(n,g['position'])
    return o
def run(x):
    s=W.Shop(x,'extra');s.boot();FAST=__import__('os').environ.get('FAST');first=s.mark();M.clear(s);print('mark',hex(first),hex(s.mark()),flush=True)
    for key in sys.argv[1:] or list(F.B):
        low,up,cart,st=M.lay(s,key);FAST or time.sleep(3);plan=F.load()[key]['rails'];C=W.C;every=rails(s,first);new={};old=[]
        for i,(n,p) in every.items():
            q=[a-b for a,b in zip(p,C)];hit=[j for j,(m,v) in enumerate(plan) if m==n and math.dist(q,(v[0],v[1],v[2]+up+B.BASE))<3]
            if hit:new.setdefault(hit[0],[]).append(i)
            else:old.append((hex(i),n,[round(v) for v in q],'of this one' if i>=low else 'OLDER'))
        print(f'== {key}: planned {len(plan)} found {len(new)} missing {[j for j in range(len(plan)) if j not in new]} twice {[j for j,v in new.items() if len(v)>1]} extra {len(old)}',old[:14],flush=True)
        x.cam([C[0]-1500,C[1]-4200,C[2]+2600],[C[0]+300,C[1]+300,C[2]+300],0);s.wait(20);x.capture(path=str(s.root/f'{key}.png'),timeoutMs=9000)
        top=s.mark();none=0
        for i in range(low,top+1):
            if s.pos(i):s.c(f'{i:x}.disable');s.c(f'{i:x}.markfordelete')
            else:none+=1
        if FAST:continue
        s.wait(60);print('   not reachable while clearing',none,'left',[(hex(i),v[0]) for i,v in rails(s,first).items()][:12],flush=True)
if __name__=='__main__':L.run(run,size=(1280,720))
