"""ids of everything placed near the test ground (read once from the game's master file)"""
import json
from pathlib import Path
F=Path(__file__).resolve().parents[1]/'build/site_refs.json'
def refs(r):
    import site_scan,math
    if not F.exists():F.write_text(json.dumps([(i,p[0],p[1]) for i,b,p,fl in site_scan.run(3000)[1]]))
    C=site_scan.C;return ['%x'%i for i,x,y in json.loads(F.read_text()) if math.hypot(x-C[0],y-C[1])<r and i!=0x161f4b]
