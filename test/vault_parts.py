"""The vault's building pieces side by side, to learn which way each one faces.  python test/vault_parts.py  -> build/vault_parts.jpg"""
import sys,json,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W,vault as U
from PIL import Image,ImageDraw
P=dict(walls=0x1a67,tall=0x1a68,doors=0x1a66,windows=0x1a65,corin=0x1a69,corout=0x1a6a,column=0x1a72,endleft=0x1a75,endright=0x1a64,floor=0x3729,reactor=0x15e9,rail=0x3749,tree=0x49de,lampa=0x5351,lampb=0x5353,lampc=0x5355,lampd=0x5357,lampe=0x5358)
def run(x):
    s=W.Shop(x,'vault');U.boot(s);s.call('hud.set',visible=False);dlc=int(s.call('world.find',spec='DLCworkshop03.esm|0xf31')['formId'],16)>>24
    [s.c(f'{dlc:02x}{f:06x}.disable') for f,_,_ in json.loads((R/'film/vault_clear.json').read_text())];s.wait(60);out=[]
    lamp=s.call('world.place',form='0x18b9c5')['formId'][2:];put={}
    for k,f in P.items():
        r=s.call('world.place',form=f'0x{dlc:02x}{f:06x}')['formId'][2:];s.c(r+'.disable');s.move(r,[0,1000,40],0);put[k]=r
    for k,r in put.items():
        big=k in('endleft','endright','reactor');d=(1250 if big else 750) if k[:4] not in('lamp','rail','floo') else 420;s.c(r+'.enable');t=time.time()
        for n,(a,b) in dict(S=(0,-1),N=(0,1),E=(1,0)).items():
            x.cam([W.C[0]+a*d+120*(b!=0),W.C[1]+1000+b*d+120*(a!=0),W.C[2]+380+(300 if big else 0)],[W.C[0],W.C[1]+1000,W.C[2]+200],50 if n=='S' else 14);x.capture(path=str(s.root/f'{k}{n}.png'),timeoutMs=9000);out.append(f'{k}{n}')
        s.c(r+'.disable')
    o=Image.new('RGB',(1920,180*-(-len(out)//6)))
    for i,n in enumerate(out):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((320,180)).point(lambda v:min(255,int(v*2.2)));ImageDraw.Draw(b).text((8,8),n,fill=(255,0,0));o.paste(b,(i%6*320,i//6*180))
    o.save(R/'build/vault_parts.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
