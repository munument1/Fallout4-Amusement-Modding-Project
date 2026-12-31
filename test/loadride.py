"""Which ride models does the game load?  python test/loadride.py [k ...]   (order of RIDES by default, still pieces first)"""
import sys,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,coaster_kit as B,workshop as W
def run(x):
    s=W.Shop(x,'load');s.boot();K=list(B.RIDES)
    for k in sys.argv[1:] or ['ride_drop_mid','ride_drop_top','ride_drop_base','ride_ship']:
        print('try',k,flush=True);r=s.call('world.place',form=hex(s.base+B.RIDE+K.index(k)))['formId'][2:];s.wait(120);print('  loaded',k,s.pos(r) is not None,flush=True);s.c(r+'.disable');s.wait(30)
if __name__=='__main__':L.run(run,size=(1280,720))
