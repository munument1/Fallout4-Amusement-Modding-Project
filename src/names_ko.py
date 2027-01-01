"""Every text of the plugin in Korean, gathered from the tables of the kit.   python -X utf8 src/names_ko.py   lists what is missing"""
import sys,struct
sys.dont_write_bytecode=True
import coaster_kit as B,switches
MORE={'Set the time':'시간 정하기','Use the panel':'패널 사용하기','Ticket Machine':'무인 매표기','Ride':'탑승하기','Coaster Cart':'코스터 카트','Board':'탑승하기','Monorail Car':'모노레일 객차',**{f'Support {n} m':f'지지대 {n}m' for n in(6,15,34)},'Cart':'카트'}
def table():
    ko={}
    def add(t):
        if isinstance(t,(list,tuple)):
            for a,b in zip(t,t[1:]):
                if isinstance(a,str) and isinstance(b,str) and any('가'<=c<='힣' for c in b) and not any('가'<=c<='힣' for c in a):ko[a]=b;return
    for D in(B.RIDES,B.STAND,B.MONOS,switches.KIND,B.K.P,B.F.B):
        for v in D.values():add(v)
    for g in B.GROUPS:add(g)
    for n,f,t,bt in B.SAYS:
        k=B.KO.get(n)
        if k is None:continue
        k=(None,k,[]) if isinstance(k,str) else k
        if f and k[0]:ko[f]=k[0]
        ko[t]=k[1];ko.update(zip(bt,k[2]))
    return {**ko,**MORE}
def texts(d):
    out={}
    def walk(p,e):
        while p<e:
            n=struct.unpack_from('<I',d,p+4)[0];t=d[p:p+4].decode()
            if t=='GRUP':walk(p+24,p+n);p+=n;continue
            q=p+24
            while q<p+24+n:
                k,l=d[q:q+4].decode(),struct.unpack_from('<H',d,q+4)[0];v=d[q+6:q+6+l]
                if k in('FULL','ATTX','ITXT') or k=='DESC' and t=='MESG':
                    if v.strip(b'\0'):
                        try:out.setdefault(v[:-1].decode(),(t,k))
                        except UnicodeDecodeError:print('not a text',t,k,v[:40])
                q+=6+l
            p+=24+n
    walk(0,len(d));return out
if __name__=='__main__':
    T=table()
    for s,w in texts((B.OUT/(B.NAME+'.esp')).read_bytes()).items():print('  ' if s in T else '!!',w,repr(s)[:150],'->',repr(T.get(s))[:80])
