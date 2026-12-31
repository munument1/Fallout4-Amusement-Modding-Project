"""One fixed test course: station, 30 degree lift, drop, banked 90 degree turn, brake.
Positions are game units from the course origin, angles are Fallout degrees (x pitch, y roll, z yaw)."""
import math, json
import numpy as np
from pathlib import Path
G=9.8*70                      # 70 game units are about one metre
LIFT,STATION,EXIT=220.,160.,120.
def ramp(length,a,b):         # smooth change, no angle jump at either end
    return length,lambda u:a+(b-a)*(u*u*(3-2*u))
def hold(length,a):return length,lambda u:a
R=360.
TURN=math.radians(90)*R
SLOPE=math.radians(30)
# length, climb angle, compass turn per unit, bank angle
PARTS=[('station',384,(0,0),0,(0,0)),('lift-in',320,(0,30),0,(0,0)),('lift',560,(30,30),0,(0,0)),
       ('crest',440,(30,-30),0,(0,0)),('drop',430,(-30,-30),0,(0,0)),('valley',360,(-30,0),0,(0,0)),
       ('bank-in',192,(0,0),0,(0,25)),('turn',TURN,(0,0),90/TURN,(25,25)),('bank-out',192,(0,0),0,(25,0)),
       ('brake',640,(0,0),0,(0,0))]
def path(ds=1.):
    p=np.array([0.,0.,0.]);yaw=0.;s=0.;rows=[]
    for name,length,climb,turn,bank in PARTS:
        n=round(length/ds);h=length/n
        for i in range(n):
            u=(i+.5)/n;e=u*u*(3-2*u)
            c=math.radians(climb[0]+(climb[1]-climb[0])*e)
            rows.append((s,*p,-math.degrees(c),bank[0]+(bank[1]-bank[0])*e,yaw,name))
            y=math.radians(yaw+turn*h/2)
            p=p+h*np.array([math.sin(y)*math.cos(c),math.cos(y)*math.cos(c),math.sin(c)])
            yaw+=turn*h;s+=h
    rows.append((s,*p,0.,0.,yaw,name))
    return rows
def speeds(rows):
    crest=next(i for i,r in enumerate(rows) if r[7]=='crest' and r[4]>=0)
    total=rows[-1][0];out=[]
    for i,r in enumerate(rows):
        if r[7]=='station':v=STATION+(LIFT-STATION)*r[0]/384
        elif i<=crest:v=LIFT
        else:v=math.sqrt(LIFT**2+2*G*(rows[crest][3]-r[3]))
        left=total-r[0]                       # the brake may use 0.45 g
        out.append(min(v,math.sqrt(EXIT**2+2*.45*G*left)))
    return out
def course():
    rows=path();v=speeds(rows);t=[0.]
    for a,b,x,y in zip(rows,rows[1:],v,v[1:]):t.append(t[-1]+(b[0]-a[0])*2/(x+y))
    return rows,v,t
def segments(hold=.25,least=96):
    """Cut the course so each scripted move lasts about `hold` seconds."""
    rows,v,t=course();cut=[0]
    while cut[-1]<len(rows)-1:
        i=cut[-1];j=i
        while j<len(rows)-1 and (t[j]-t[i]<hold or rows[j][0]-rows[i][0]<least):j+=1
        if rows[-1][0]-rows[j][0]<least/2:j=len(rows)-1
        cut.append(j)
    return [dict(pos=rows[b][1:4],ang=rows[b][4:7],length=rows[b][0]-rows[a][0],
                 speed=(rows[b][0]-rows[a][0])/(t[b]-t[a]),part=rows[b][7]) for a,b in zip(cut,cut[1:])]
if __name__=='__main__':
    rows,v,t=course();seg=segments()
    print('length',round(rows[-1][0]),'time',round(t[-1],2),'top',round(max(r[3] for r in rows)),'end',[round(x) for x in rows[-1][1:4]])
    print('speed',round(min(v)),round(max(v)),'km/h',round(max(v)/70*3.6,1))
    k=max(range(len(rows)),key=lambda i:v[i] if rows[i][7]=='turn' else 0)
    print('turn side force g',round(v[k]**2/R/G,2),'segments',len(seg),[round(s['length']/s['speed'],2) for s in seg])
