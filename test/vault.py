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
    def look(n,p,q):x.cam(p,q,40);x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    for h in(300,900,1700,2400):
        look(f'south {h}',[-950,4300,h],[-950,8500,h*.6]);look(f'north {h}',[-950,12300,h],[-950,7500,h*.6])
    look('west',[-2700,8000,900],[1500,8000,200]);look('east',[800,8000,900],[-3000,8000,200]);look('top',[-950,7990,2300],[-950,8000,0]);look('module',[-900,5900,500],[-500,7000,200]);look('sw',[-2700,4500,1100],[500,10000,100]);look('ne',[800,11800,1100],[-2500,6000,100])
    o=Image.new('RGB',(1920,360*-(-len(out)//3)))
    for i,n in enumerate(out):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((640,360));ImageDraw.Draw(b).text((8,8),n,fill=(255,0,0));o.paste(b,(i%3*640,i//3*360))
    o.save(R/'build/vault_look.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
