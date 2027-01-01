"""Does the line come too close to itself?  Two trains never meet, but the car must clear every other stretch of rail and its posts."""
import sys,numpy as np
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent)];import vault_near as N
def crossings(f,beside=170.,above=270.):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f[:,:3],axis=0),axis=1))];bad=[]
    for i in range(0,len(f),2):
        d=np.hypot(f[:,0]-f[i,0],f[:,1]-f[i,1]);z=abs(f[:,2]-f[i,2]);k=np.where((s-s[i]>700)&(d<beside)&(z<above))[0]
        if len(k):j=k[np.argmin(d[k])];bad.append((int(f[i,5]),int(f[j,5]),[round(v) for v in f[i,:3]],round(d[j]),round(z[j])))
    return bad
if __name__=='__main__':
    b=crossings(N.frames());print(len(b),'places too close');last=None
    for r in b:
        if r[:2]!=last:print('  piece %d over piece %d at %s: %d beside, %d above'%r);last=r[:2]
