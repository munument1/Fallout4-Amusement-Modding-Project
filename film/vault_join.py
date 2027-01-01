"""Join the front of a new route to the rest of an earlier one: python film/vault_join.py <earlier line.json>   (build/vault_line.json holds the new front and gets the result)"""
import json,math,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];F=R/'build/vault_line.json';new=json.loads(F.read_text());old=json.loads(Path(sys.argv[1]).read_text());e,h=new['end']
k=min((i for i,q in enumerate(old['line']) if q['heading']==h),key=lambda i:math.dist(old['line'][i]['at'],e));d=[a-b for a,b in zip(old['line'][k]['at'],e)];assert math.hypot(*d)<80,d;print('front moved by',[round(v,1) for v in d],'joined at piece',k)
for q in new['line']:q['at']=[v+t for v,t in zip(q['at'],d)]
F.write_text(json.dumps(dict(line=new['line']+old['line'][k:],end=old['end'])))
