"""The ticket machine that stands by a ride: a steel case with a picture for its front, a small sign with bulbs on top.  Few triangles on
purpose: what is drawn on the front and on the sign needs no geometry.  Front towards -y."""
import math,numpy as np
from ship import Mesh,sweep,ring,bar,turned,slab
W,D,H=37.,20.,122.          # half width, half depth, height of the case
FRONT=(-33.,33.,13.,112.,-D-1.2)          # the picture on the front: x from, to, z from, to, y
SIGN=(-44.,44.,H+7,H+36.3,-9.)
def lamp(M,o,d):
    M.add(*turned([(3.1,0),(3.1,2.4)],o,d,6),'rust');M.add(*turned([(2.4,2.2),(3.4,4.6),(2.6,7),(.6,8.2)],o,d,6),'bulb')
def booth(M,hi=True):
    M.add(*slab(-W-9,W+9,-D-14,D+9,-22,4,1.5),'concrete')
    # case: upright sides, a rounded top from front to back
    c=[(-D,3),(D,3),(D,H-14)]+[(D-14+14*math.cos(a),H-14+14*math.sin(a)) for a in(.52,1.05,1.57)]+[(-D+10-10*math.sin(a),H-10+10*math.cos(a)) for a in(0,.52,1.05,1.57)]
    n=len(c);v=[(s*W,y,z) for s in(-1,1) for y,z in c];M.add(v,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'red')
    x0,x1,z0,z1,y=FRONT
    for p,q in(((x0-1,y,z0-3),(x0-1,y,z1+3)),((x1+1,y,z0-3),(x1+1,y,z1+3)),((x0-3,y,z0-1),(x1+3,y,z0-1)),((x0-3,y,z1+1),(x1+3,y,z1+1))):M.add(*sweep([p,q],ring(1.9,6),up=(0,1,0)),'gold')
    M.add(*slab(-W-2,W+2,-D-2,D+2,3,9,.8),'rust')
    # sign on two short legs
    x0,x1,z0,z1,y=SIGN;M.add(*slab(x0,x1,y+.6,y+6,z0,z1,.8),'red')
    for z in(z0,z1):M.add(*sweep([(x0-2,y+2.5,z),(x1+2,y+2.5,z)],bar(3.6,9,.7),up=(0,0,1)),'gold')
    for x in(x0,x1):M.add(*sweep([(x,y+2.5,z0-2),(x,y+2.5,z1+2)],bar(3.6,9,.7),up=(1,0,0)),'gold')
    for x in(-26,26):M.add(*sweep([(x,y+4,H-6),(x,y+4,z0+2)],bar(4.5,4.5,.7),up=(1,0,0)),'rust')
    for i in range(6):lamp(M,(x0+i*(x1-x0)/5,y+2.5,z1+1.5),(0,0,1))
def objects(sheet,hi=True):
    import bake as B
    M=Mesh();booth(M);return [B.objects(sheet+'m',M,(0,))]
