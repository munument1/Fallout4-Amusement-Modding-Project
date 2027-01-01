"""Where a monorail car fits in the caves: the air above every walkable floor, less what a car would touch.  python film/vault_reach.py [picture]  -> build/vault_free.npz"""
import sys,struct,zlib,time
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src')]
HALF,DOWN,UP=(int(v) for v in __import__('os').environ.get('CAR','5,1,7').split(','))        # cells of 32 around the rail's top: 160 to each side, one below for the beam, 224 above for the car
def blocked(b,dn,up):
    """true where any solid lies within the box (-dn..+up) cells"""
    for ax,(d,u) in enumerate(zip(dn,up)):
        c=np.cumsum(b,ax,dtype='i4');c=np.concatenate([np.zeros_like(np.take(c,[0],ax)),c],ax);n=b.shape[ax];i=np.arange(n);b=(np.take(c,np.minimum(i+u+1,n),ax)-np.take(c,np.maximum(i-d,0),ax))>0
    return b
def navmesh():
    """-> walkable triangles of the workshop cell"""
    import coaster_kit as B
    d=open(str(B.V.DATA/'DLCworkshop03.esm'),'rb').read();T=[];cell=None
    def walk(p,end):
        while p<end:
            ty,s=struct.unpack_from('<4sI',d,p)
            if ty==b'GRUP':walk(p+24,p+s);p+=s;continue
            if ty==b'NAVM':
                fl=struct.unpack_from('<I',d,p+8)[0];x=d[p+24:p+24+s];x=zlib.decompress(x[4:]) if fl&0x40000 else x;q=0;big=None
                while q<len(x):
                    k=x[q:q+4];l=struct.unpack_from('<H',x,q+4)[0]
                    if k==b'XXXX':big=struct.unpack_from('<I',x,q+6)[0];q+=10;continue
                    l=big or l;big=None
                    if k==b'NVNM':
                        v,c,w,cl,n=struct.unpack_from('<5I',x,q+6);P=np.frombuffer(x,'<f4',n*3,q+26).reshape(-1,3);o=q+26+12*n;m=struct.unpack_from('<I',x,o)[0];t=np.frombuffer(x,'u1',m*21,o+4).reshape(m,21)[:,:6].copy().view('<u2').astype(int);T.append((cl,P[t]))
                    q+=6+l
            p+=24+s
    walk(struct.unpack_from('<I',d,4)[0]+24,len(d));import collections;k=collections.Counter(c&0xffffff for c,_ in T);print('navmesh',k.most_common(4));return np.concatenate([t for c,t in T if c&0xffffff==0xf31])
def main():
    t0=time.time();d=np.load(R/'build/vault_map.npz');s=d['solid'];lo=d['lo'];face=d['face'];T=navmesh();print(len(T),'triangles',T.reshape(-1,3).min(0),T.reshape(-1,3).max(0))
    u=np.array([(i/24,j/24) for i in range(25) for j in range(25-i)]);P=(T[:,None,0]+(T[:,1]-T[:,0])[:,None]*u[None,:,:1]+(T[:,2]-T[:,0])[:,None]*u[None,:,1:]).reshape(-1,3);g=np.unique(np.floor((P-lo)/32).astype(int),axis=0);g=g[((g>=0)&(g<np.array(s.shape)-1)).all(1)]
    air=np.zeros(s.shape,bool);roof=(face&2)>0;on=np.zeros(len(g),bool)|True;z=g[:,2]+2;zmax=s.shape[2]
    for k in range(80):
        ok=on&(z<zmax);i=np.nonzero(ok)[0];hit=roof[g[i,0],g[i,1],z[i]]&(k>1);on[i[hit]]=False;i=i[~hit];air[g[i,0],g[i,1],z[i]]=True;z=z+1
    air=~blocked(~blocked(air,(8,8,0),(8,8,0)),(8,8,0),(8,8,0))|air      # cliff edges have no walkable floor: close gaps up to 500 wide
    bad=on.sum();b=blocked(s==1,(HALF,HALF,DOWN),(HALF,HALF,UP));free=(air&~b)[::2,::2,::2]|(air&~b)[1::2,1::2,1::2]
    np.savez_compressed(R/f'build/vault_free{HALF}.npz',free=(air&~b),air=air,lo=lo);print('%.0f s'%(time.time()-t0),len(g),'floor cells,',bad,'without a roof;',free.sum(),'free cells')
    if len(sys.argv)<2:return
    from PIL import Image,ImageDraw
    f=free;any_=f.sum(2)>0;z=lo[2]+64*np.where(any_,f.argmax(2),0);top=lo[2]+64*(f.shape[2]-1-f[:,:,::-1].argmax(2));K=3;n=any_.shape;im=np.full(n+(3,),255,'u1');im[np.minimum(g[:,0]//2,n[0]-1),np.minimum(g[:,1]//2,n[1]-1)]=(205,205,205);v=np.clip((z+1700)/2600,0,1);h=np.stack([255*v,255*(1-abs(2*v-1)),255*(1-v)],2);im[any_]=h[any_];dirt=(s==3)[::2,::2].any(2);im[dirt]=im[dirt]//2+np.array([110,60,20],'u1')
    m=Image.fromarray(im.transpose(1,0,2)[::-1]).resize((n[0]*K,n[1]*K),0);q=ImageDraw.Draw(m);H=n[1]*K
    for x in range(-14000,8001,1000):q.line([((x-lo[0])/64*K,0),((x-lo[0])/64*K,H)],fill=(120,120,120) if x%2000==0 else (210,210,210));x%2000 or q.text(((x-lo[0])/64*K+2,H-12),str(x),fill=(0,0,0))
    for y in range(-8000,16001,1000):q.line([(0,H-(y-lo[1])/64*K),(2000,H-(y-lo[1])/64*K)],fill=(120,120,120) if y%2000==0 else (210,210,210));y%2000 or q.text((2,H-(y-lo[1])/64*K),str(y),fill=(0,0,0))
    for x in range(-14000,8000,750):
        for y in range(-8000,16000,750):
            a,c=int((x-lo[0])/64),int((y-lo[1])/64)
            if any_[a,c]:q.text(((x-lo[0])/64*K-8,H-(y-lo[1])/64*K-5),f'{z[a,c]/100:.0f}/{top[a,c]/100:.0f}',fill=(0,0,0))
    m.save(sys.argv[1])
if __name__=='__main__':main()
