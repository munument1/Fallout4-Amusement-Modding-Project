"""Compare sampled rides with the planned course and with the car.
Rows: car time, position, angles, rider time, position, angles (angles in radians, as world.get gives them).
Sampling is about 20 Hz, so this proves tracking and pauses, not frame-level smoothness."""
import sys,json,math
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def axes(a):                       # x pitch, y roll, z yaw, all clockwise
    x,y,z=a;c,s=math.cos,math.sin
    f=np.array([s(z)*c(x),c(z)*c(x),-s(x)]);r=np.array([c(z),-s(z),0.]);u=np.cross(r,f)
    return np.array([r*c(y)-u*s(y),f,u*c(y)+r*s(y)])
def progress(pos,line,dist):
    """Nearest course distance and the error from the course line, searching forward only."""
    out=[];err=[];k=0
    for p in pos:
        w=slice(k,min(len(line),k+260));d=np.linalg.norm(line[w]-p,axis=1);k+=int(d.argmin());out.append(dist[k]);err.append(d.min())
    return np.array(out),np.array(err)
def report(rows,course,base):
    q=np.array(rows,float);tc,car,tp,pl=q[:,0],q[:,1:4],q[:,7],q[:,8:11];ang=np.unwrap(q[:,4:7],axis=0)
    line=np.array([r[2:5] for r in course['rows']])+course['origin'];dist=np.array([r[1] for r in course['rows']]);T=course['rows'][-1][0]
    out={}
    for who,t,p in (('car',tc,car),('rider',tp,pl)):
        s,e=progress(p,line,dist);end=np.flatnonzero(np.linalg.norm(p-line[-1],axis=1)<40)
        go=np.flatnonzero(s>8);i=go[0] if len(go) else 0;j=end[0] if len(end) else len(p)-1
        v=np.diff(s[i:j+1])/np.maximum(np.diff(t[i:j+1]),1e-3);still=0.;worst=0.
        for x,dt in zip(v,np.diff(t[i:j+1])):still=still+dt if x<30 else 0.;worst=max(worst,still)
        out[who]=dict(arrived=bool(len(end)),reached=round(float(s[:j+1].max()/dist[-1]*100)),seconds=round(float(t[j]-t[i]),2),planned=round(T,2),
            path_error_p95=round(float(np.percentile(e[i:j+1],95)),1),path_error_max=round(float(e[i:j+1].max()),1),longest_pause=round(worst,2))
        if who=='rider':a,b=i,j
    at=np.array([np.interp(tp,tc,car[:,k]) for k in range(3)]).T;an=np.array([np.interp(tp,tc,ang[:,k]) for k in range(3)]).T
    gap=np.array([axes(x)@d for x,d in zip(an,pl-at)])[a:b+1]-np.array(base);n=np.linalg.norm(gap,axis=1)
    out['gap_from_start']=dict(median=round(float(np.median(n)),1),p95=round(float(np.percentile(n,95)),1),max=round(float(n.max()),1),
        mean_right_forward_up=[round(float(x),1) for x in gap.mean(0)])
    d=lambda c:round(float(np.degrees(np.ptp(np.unwrap(q[:,c])))))
    out['turned_degrees']=dict(car=dict(pitch=d(4),roll=d(5),yaw=d(6)),rider=dict(pitch=d(11),roll=d(12),yaw=d(13)))
    return out
if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else sorted((ROOT/'qa').glob('*-full'))[-1]
    d=json.loads((root/'trace.json').read_text('utf8'));c=json.loads((ROOT/'build/course.json').read_text('utf8'))
    out={k:report(v,c,d['base'][k]) for k,v in d['runs'].items()}
    (root/'report.json').write_text(json.dumps(out,indent=1),'utf8')
    for k,v in out.items():
        print('##',k)
        for a,b in v.items():print('  ',a,b)
