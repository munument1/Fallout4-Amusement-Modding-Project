"""blender -b -P slab_out.py : keeps the concrete base as plain corners and faces for the exporter."""
import sys;from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import numpy as np,ship as S,ship_frame as F
v,f=F.concrete(24.).skin();f=np.array([(q[0],q[i],q[i+1]) for q in f for i in range(1,len(q)-1)]);np.savez(D/'bake/concrete.npz',v=np.asarray(v)*S.K,f=f);print('concrete triangles',len(f))
