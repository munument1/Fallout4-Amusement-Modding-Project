import bpy,sys,os,math,time
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from clay import *
import head as H
bpy.ops.wm.read_factory_settings(use_empty=True);t=time.time()
v,f=H.head(2.0).skin();obj('skin',v,f,smooth=True);print('skin',len(f),round(time.time()-t,1))
for i,q in enumerate(H.teeth()):tooth('tooth%d'%i,*q)
for i,q in enumerate(H.leaves()):leaf('leaf%d'%i,*q[:5])
print('leaves',len(H.leaves()))
shot(sys.argv[-1]+'_side.png',(170,-900,-835),(170,0,-835),470,(900,1000),ortho=True)
shot(sys.argv[-1]+'_quarter.png',(-420,-560,-700),(175,0,-820),470,(900,1000),ortho=True)
shot(sys.argv[-1]+'_front.png',(-700,-60,-760),(175,0,-820),470,(900,1000),ortho=True)
