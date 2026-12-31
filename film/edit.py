"""Lays the saved pictures out at real speed, adds the titles, the music and a wheel rumble that follows the cart's speed.
python film/edit.py [small]   -> film/WastelandCoasters-preview.mp4"""
import sys,json,subprocess,wave,math,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path[:0]=[str(H.parent/'src')]
import prefabs as F
from cuts import CUTS
OUT=H.parent/'build/film';FF=str(Path.home())+r"\Documents\Codex\2026-12-23\new-chat\work\deps\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe";FPS=30;X=10;WID,HEI=1920,1080;R=48000
font=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n,s)
def title(en,ko,big,up=0):
    a,b=(font('georgiab.ttf',112),font('malgunbd.ttf',46)) if big else (font('georgiab.ttf',58),font('malgunbd.ttf',36));i=Image.new('RGBA',(WID,HEI));s=Image.new('L',i.size);d,g=ImageDraw.Draw(i),ImageDraw.Draw(s)
    for t,f,y in((en,a,(780 if big else 890)-up),(ko,b,(930 if big else 972)-up)):
        w=d.textlength(t,font=f);x=(WID-w)/2 if big else 90;assert w<1760,t;g.text((x,y),t,font=f,fill=255,stroke_width=10);d.text((x,y),t,font=f,fill=(255,250,240,255))
    s=s.filter(ImageFilter.GaussianBlur(24)).point(lambda v:min(150,int(v*1.15)));o=Image.new('RGBA',i.size,(12,8,6,0));o.putalpha(s);return np.asarray(Image.alpha_composite(o,i)).astype(np.float32)
def main():
    plan=[];n=0
    for c in CUTS:
        d=OUT/c['cut'];j=json.loads((d/'times.json').read_text('utf8'));t=np.array(j['t'])-j['t'][0];a,b=c.get('from',0.),c.get('to',t[-1]);rate=c.get('rate',1.);m=int((b-a)/rate*FPS)
        plan.append(dict(c,dir=d,t=t,a=a,rate=rate,n=m,at=n,track=j.get('track')));n+=m-X
    total=n+X;print('length %.1f s'%(total/FPS))
    (H/'chapters.txt').write_text('\n'.join('%d:%02d %s'%(p['at']//FPS//60,p['at']//FPS%60,p['chapter']) for p in plan if p.get('chapter'))+'\n','utf8')
    small='small' in sys.argv;out=H/('WastelandCoasters-preview%s.mp4'%('-small' if small else ''));subprocess.run([sys.executable,'-X','utf8',str(H/'music.py'),str(total/FPS),str(OUT/'music.wav')],check=True)
    # rumble
    rng=np.random.default_rng(3);N=int(total/FPS*R);e=np.zeros(N);tt=np.arange(N)/R
    for p in plan:
        if not p['track']:continue
        q=np.array([[v[0],*v[1]] for v in p['track']]);q[:,0]-=json.loads((p['dir']/'times.json').read_text())['t'][0];v=np.linalg.norm(np.diff(q[:,1:],axis=0),axis=1)/np.maximum(np.diff(q[:,0]),1e-3)/1600.;s0=p['at']/FPS;w=(tt>=s0)&(tt<s0+p['n']/FPS);e[w]=np.interp((tt[w]-s0)*p['rate']+p['a'],(q[1:,0]+q[:-1,0])/2,np.convolve(np.pad(v,1,'edge'),np.ones(3)/3,'valid'))
    k=max(1,int(R*.08));e=np.convolve(e,np.ones(k)/k,'same');f=np.fft.rfftfreq(N,1/R);w=rng.normal(0,1,N);W=np.fft.rfft(w);low=np.fft.irfft(W/np.sqrt(1+(f/170)**4)*(f>35),N);air=np.fft.irfft(W/np.sqrt(1+(700/np.maximum(f,1))**4)/np.sqrt(1+(f/3200)**4),N)
    low/=low.std();air/=air.std();clack=np.maximum(0,np.sin(2*np.pi*np.cumsum(3+9*e)/R))**24;y=.10*low*np.clip(e,0,1)**.7*(1+1.3*clack)+.055*air*np.clip(e,0,1.3)**1.7
    with wave.open(str(OUT/'music.wav')) as g:mu=np.frombuffer(g.readframes(N),'<i2').reshape(-1,2)/32768.
    m=min(N,len(mu));mix=mu[:m]*.62+y[:m,None];mix=np.tanh(mix*1.1)*.85
    with wave.open(str(OUT/'mix.wav'),'wb') as g:g.setnchannels(2);g.setsampwidth(2);g.setframerate(R);g.writeframes((mix*32767).astype('<i2').tobytes())
    pipe=subprocess.Popen([FF,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WID}x{HEI}','-r',str(FPS),'-i','-','-i',str(OUT/'mix.wav'),'-vf','scale=1280:720' if small else 'null','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-threads','6','-preset','medium','-crf','25' if small else '18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    cache={}
    def pic(p,i):
        k=int(np.abs(p['t']-(p['a']+i/FPS*p['rate'])).argmin());f=p['dir']/f'{k:05d}.png'
        if f not in cache:
            if len(cache)>4:cache.pop(next(iter(cache)))
            v=Image.open(f).convert('RGB');cache[f]=np.asarray(v if v.size==(WID,HEI) else v.resize((WID,HEI)))
        return cache[f]
    caps=[title(p['en'],p['ko'],p.get('big'),p.get('up',0)) if p.get('en') else None for p in plan]
    def frame(z,i):
        p=plan[z];v=pic(p,i)
        if caps[z] is not None:
            hold=min(p['n'],int(p.get('hold',99)*FPS));o=max(0,min(1,(i-8)/12,(hold-14-i)/12))
            if o>0:q=caps[z];al=q[...,3:]/255*o;v=v*(1-al)+q[...,:3]*al
        return v
    for i in range(total):
        L=[z for z,p in enumerate(plan) if p['at']<=i<p['at']+p['n']];v=frame(L[0],i-plan[L[0]]['at'])
        if len(L)>1:u=(i-plan[L[1]]['at']+1)/(X+1);v=v*(1-u)+frame(L[1],i-plan[L[1]]['at'])*u
        g=min(1,(i+1)/14,(total-i)/34);pipe.stdin.write(np.clip(v*g if g<1 else v,0,255).astype(np.uint8).tobytes())
    pipe.stdin.close();assert pipe.wait()==0;print(out,round(out.stat().st_size/1e6,1),'MB')
if __name__=='__main__':main()
