"""Which of the cave's pieces stick into a box.  python film/vault_box.py <v88.pkl> <fo4n.pkl> x0 x1 y0 y1 z0 z1 [hide]   (hide: adds them to vault_hide.json)"""
import sys,pickle,json,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'film')];import vault_map as M
cells,names,refs=pickle.load(open(sys.argv[1],'rb'));base=pickle.load(open(sys.argv[2],'rb'));P=pickle.load(open(R/'build/vault_models.pkl','rb'));b=np.array([float(v) for v in sys.argv[3:9]]).reshape(3,2);H=json.loads((R/'film/vault_hide.json').read_text())
U={u[0]:u for u in json.loads((R/'build/vault_used.json').read_text())};c=next(c for c,n in cells.items() if n=='DLC06VaultWorkshop');L=[]
for f,o,p,s,fl in refs[c]:
    u=U.get(f)
    if not u or u[1] in(2,3) or any(u[3][k]>b[k,1] or u[4][k]<b[k,0] for k in range(3)):continue
    q=P[u[2] if False else (names.get(o) if o>>24 else base.get(o))[2].lower()][:,:3]@M.rot(p[3:]).T*s+np.array(p[:3]);n=int(((q>b[:,0])&(q<b[:,1])).all(1).sum())
    if n>3:L.append(f&0xffffff);print(hex(f),u[2],n,'of',len(q),u[3],u[4])
if sys.argv[-1]=='hide':(R/'film/vault_hide.json').write_text(json.dumps(sorted(set(H)|set(L))))
