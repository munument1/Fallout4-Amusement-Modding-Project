"""First look at the great cave of Vault 88.  python test/vault.py  -> build/vault_*.jpg"""
import sys,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
from PIL import Image,ImageDraw
def boot(s):
    """Into the vault instead of Spectacle Island; W.C is the middle of the cave floor there."""
    W.C[:]=[-950.,8000.,0.];s.c('tgm');s.c('tcai');s.c('coc DLC06VaultWorkshop');time.sleep(3);s.call('wait.state',state='ingame',timeoutMs=110000);s.wait(94)
    for c in('set timescale to 0','tdetect','player.additem 1eed7 1','player.equipitem 1eed7 1'):s.c(c)
    s.base=int(s.call('world.find',spec=L.MOD+'.esp|0x800')['formId'],16)-0x800;s.move('player',(0,-200,60));s.wait(92);s.c('kah')
def run(x):
    s=W.Shop(x,'vault');boot(s);s.call('hud.set',visible=False);print('player',s.pos('14')['position'],flush=True);out=[]
    import json;dlc=int(s.call('world.find',spec='DLCworkshop03.esm|0xf31')['formId'],16)>>24
    L_=json.loads((R/'film/vault_clear.json').read_text());[s.c(f'{dlc:02x}{f:06x}.disable') for f,_,_ in L_];s.wait(60);print('cleared',len(L_),hex(dlc),flush=True)
    def look(n,p,q,f=40):x.cam(p,q,f);x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    for h in(250,600):look(f'south {h}',[-950,6000,h],[-950,9000,h*.7]);look(f'north {h}',[-950,10800,h],[-950,8000,h*.7])
    for y in(6400,8000,9600,11000):look(f'top {y}',[-950,y-10,1300],[-950,y,0])
    look('west',[-2500,8000,500],[1500,8000,150]);look('east',[600,8000,500],[-3000,8000,150]);look('sw',[-2300,6000,700],[500,10000,100]);look('ne',[400,10800,700],[-2500,6000,100])
    o=Image.new('RGB',(1920,360*-(-len(out)//3)))
    for i,n in enumerate(out):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((640,360));ImageDraw.Draw(b).text((8,8),n,fill=(255,0,0));o.paste(b,(i%3*640,i//3*360))
    o.save(R/'build/vault_look.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
