"""How the ship swings: a driven pendulum worked out second by second, so that it gathers height, creeps over the top, goes round and is braked again.
angles() -> times, angles in radians (0 = hanging, 2*pi = once round)"""
import math,numpy as np
LEN=11.6;G=9.81;W2=G/LEN;TURNS=3      # metres from the axle to the middle of the load
def run(dt=1/240,record=1/15):
    a,w,t=0.,0.,0.;T=[0.];A=[0.];stage='up';end=0.;top=2*W2*2          # w*w needed at the bottom to stand on the top
    peaks=[];side=0;base=0.
    while t<140:
        E=w*w/2+W2*(1-math.cos(a));near=abs((a+math.pi)%(2*math.pi)-math.pi)<math.radians(42)
        push=0.
        if stage=='up':
            if near:push=.30*(1 if w>=0 and (a>0 or w>.01 or t<.5) else -1)        # the tyre under the keel pushes the way it already goes
            if E>2*W2*1.035 and w>0:stage='round';base=round(a/(2*math.pi))
        elif stage=='round':
            if near:push=max(-.8,min(.8,(2*W2*1.045-E)*1.2))*(1 if w>0 else -1)
            if a>2*math.pi*(base+TURNS)-.6:stage='down';end=2*math.pi*(base+TURNS)
        elif near:push=-(.42 if abs(w)>.35 else 1.6*abs(w))*(1 if w>0 else -1)
        w+=(-W2*math.sin(a)+push-.012*w)*dt;a+=w*dt;t+=dt
        if stage=='down' and abs(w)<.012 and abs(a-end)<.012:break
        if t-T[-1]>=record-1e-9:T.append(t);A.append(a)
    T,A=np.array(T),np.array(A);u=np.clip((T-(T[-1]-1.5))/1.5,0,1);A=A*(1-u)+end*u;return T,A
if __name__=='__main__':
    T,A=run();w=np.gradient(A,T);print('seconds',T[-1].round(1),'turns',(A[-1]/2/math.pi).round(3));s=np.sign(w);i=[k for k in range(1,len(w)) if s[k]!=s[k-1] and T[k]>.3]
    print('swings',[(round(float(T[k]),1),round(math.degrees(A[k]))) for k in i][:40]);print('top speed km/h',round(float(abs(w).max()*LEN*3.6)),'load at the bottom g',round(float((w.max()**2*LEN+G)/G),1))
