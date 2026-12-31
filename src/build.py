"""Build the private ride-test plugin. Nothing here is a release file."""
import sys,json,struct,zipfile
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;WORK=ROOT.parent;OUT=ROOT/'build'
sys.path[:0]=[str(WORK/'p1n-workshop/src'),str(WORK/'american-roads/src/tools')]
import compiler as c
from pex import Pex
from course import segments,course
import rail_course
import numpy as np
NAME='P1NCoasterTrial';RAILS='P1NCoasterRails'
ORIGIN=(75008.,-62848.,2166.)          # clear air above the Spectacle Island test spot
S=struct.pack
z=lambda s:s.encode()+b'\0'
fld=lambda k,b:k.encode()+S('<H',len(b))+b
def rec(tag,fid,body,flags=0):return tag.encode()+S('<IIIIHH',len(body),flags,fid,0,131,0)+body
def text(s):return S('<H',len(s))+s.encode()
def script():
    seg=segments();lines=[]
    get=dict(px=lambda s:s['pos'][0]+ORIGIN[0],py=lambda s:s['pos'][1]+ORIGIN[1],pz=lambda s:s['pos'][2]+ORIGIN[2],
             ax=lambda s:s['ang'][0],ay=lambda s:s['ang'][1],az=lambda s:s['ang'][2],
             run=lambda s:s['length'],speed=lambda s:s['speed'])
    for k,f in get.items():
        lines.append(f'    {k} = new float[{len(seg)}]')
        lines+=[f'    {k}[{i}] = {f(s):.3f}' for i,s in enumerate(seg)]
    return (HERE/(NAME+'.psc.in')).read_text('utf8').replace('@LOAD@','\n'.join(lines))
def rails_script(legs):
    assert len(legs)<=128
    get=dict(px=('pos',0),py=('pos',1),pz=('pos',2),ax=('ang',0),ay=('ang',1),az=('ang',2),rx=('rpos',0),ry=('rpos',1),rz=('rpos',2),bx=('rang',0),by=('rang',1),bz=('rang',2),run=('run',None),speed=('speed',None));lines=[]
    for k,(a,i) in get.items():lines+=[f'    {k} = new float[{len(legs)}]']+[f'    {k}[{n}] = {(l[a] if i is None else l[a][i]):.3f}' for n,l in enumerate(legs)]
    return (HERE/(RAILS+'.psc.in')).read_text('utf8').replace('@DECL@','\n'.join('float[] '+k for k in get)).replace('@LOAD@','\n'.join(lines))
def cart():
    """Test-only copy of the game's cart without collision, so that its picture follows the reference. Built from the user's own files; never published."""
    import nif,vanilla_rails as V
    n=nif.Nif(V.BA2(V.DATA/'DLCNukaWorld - Main.ba2').get(V.P+'dlc04_rc_cart01.nif'))
    r=n.b[0];at=8+4*struct.unpack_from('<I',r,4)[0]+8+12+36+4+4;kids=struct.unpack_from(f'<{struct.unpack_from("<I",r,at)[0]}i',r,at+4);print('cart parts',kids)
    for i,(t,b) in enumerate(zip(n.types,n.b)):
        if t in('NiNode','BSFadeNode','BSTriShape','BSMeshLODTriShape'):
            q=8+4*struct.unpack_from('<I',b,4)[0]+8+12+36+4;b=b[:q]+S('<i',-1)+b[q+4:]
            if i in kids:                                          # the front is -X in the game's file; the engine drives along +Y
                p=np.frombuffer(b,'<f4',12,q-52);M=np.array([[0,1,0],[-1,0,0],[0,0,1.]]);assert np.allclose(p[3:],np.eye(3).ravel(),atol=1e-4),p
                b=b[:q-52]+S('<12f',*(M@p[:3]),*M.ravel())+b[q-4:]
            n.b[i]=b
        if t=='BSXFlags':n.b[i]=b[:4]+S('<I',struct.unpack_from('<I',b,4)[0]&~2)
    f=OUT/'Meshes/P1NCoasterTrial/cart.nif';f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(n.write());return f
def pex():
    c.WORK=OUT/'papyrus';c.WORK.mkdir(parents=True,exist_ok=True)
    c.API.update({'ObjectReference':'TranslateTo SplineTranslateTo SetAngle StopTranslation OnTranslationComplete OnTranslationAlmostComplete OnTranslationFailed'})
    def header(blob,name):
        p=Pex(blob);off=16+sum(2+len(s.encode()) for s in p.header)
        return blob[:8]+S('<Q',1798588800)+b''.join(text(s) for s in (name+'.psc','Party1Noodle',NAME))+blob[off:]
    c.replace_header=header
    c.compile_sources({NAME:script(),RAILS:rails_script(rail_course.build()['legs'])},OUT/'Scripts')
    p=Pex((OUT/'Scripts'/(NAME+'.pex')).read_bytes())
    assert p.parent=='ObjectReference' and {'Begin','Cease','Step','Load'}<=set(p.functions)
    return OUT/'Scripts'/(NAME+'.pex')
def esp():
    def acti(fid,edid,model,script=None):
        vm=[('VMAD',S('<hhh',6,2,1)+text(script)+S('<BH',0,0))] if script else []
        return rec('ACTI',fid,b''.join(fld(k,b) for k,b in [('EDID',z(edid)),*vm,('OBND',S('<6h',-8,-8,-8,8,8,8)),('FULL',z('Coaster Trial')),('MODL',z(model)),('PNAM',bytes(4)),('FNAM',bytes(2))]))
    vm=S('<hhh',6,2,1)+text(NAME)+S('<BH',0,0)
    body=b''.join(fld(k,b) for k,b in [('EDID',z(NAME)),('VMAD',vm),('OBND',S('<6h',-8,-8,-8,8,8,8)),('FULL',z('Coaster Trial')),
        ('MODL',z('Markers\\InvisibleGeneric01.nif')),('PNAM',bytes(4)),('FNAM',bytes(2))])
    row=rec('ACTI',0x01000800,body)+acti(0x01000801,RAILS,'Markers\\InvisibleGeneric01.nif',RAILS)+acti(0x01000802,'P1NCoasterCart','P1NCoasterTrial\\cart.nif')
    head=b''.join(fld(k,b) for k,b in [('HEDR',S('<fII',1.,4,0xfff)),('CNAM',z('Party1Noodle')),('MAST',z('Fallout4.esm')),('DATA',bytes(8))])
    raw=rec('TES4',0,head,0x200)+b'GRUP'+S('<I4sIII',24+len(row),b'ACTI',0,0,0)+row
    f=OUT/(NAME+'.esp');f.write_bytes(raw);return f
if __name__=='__main__':
    OUT.mkdir(exist_ok=True);p=pex();e=esp()
    k=cart();rows,v,t=course();(OUT/'rail_course.json').write_text(json.dumps(rail_course.build()),'utf8')
    (OUT/'course.json').write_text(json.dumps(dict(origin=ORIGIN,rows=[(round(T,4),*[round(x,3) for x in r[:7]],round(V,2)) for r,V,T in zip(rows[::4],v[::4],t[::4])])),'utf8')
    with zipfile.ZipFile(OUT/(NAME+'.zip'),'w') as q:
        q.write(e,e.name);q.write(p,'Scripts/'+p.name);q.write(OUT/'Scripts'/(RAILS+'.pex'),'Scripts/'+RAILS+'.pex');q.write(k,'Meshes/P1NCoasterTrial/cart.nif')
    print(e.stat().st_size,p.stat().st_size,'built')
