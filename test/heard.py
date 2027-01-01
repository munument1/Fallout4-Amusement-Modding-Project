"""What was heard in the last run: python test/heard.py [from to]  (seconds after the recording began) -> level every second and build/heard.png"""
import sys,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];b=np.fromfile(R/'build/listen/last.wav','<f4',offset=44).reshape(-1,2).mean(1);a=[float(v) for v in sys.argv[1:3]] or [0,len(b)/48000];x=b[int(a[0]*48000):int(a[1]*48000)]
n=len(x)//48000;L=[20*np.log10(np.sqrt((x[i*48000:(i+1)*48000]**2).mean())+1e-9) for i in range(n)];print((R/'build/listen/last.txt').read_text().strip(),'length %.0f'%(len(b)/48000),*[('\n%5.0f '%(a[0]+i) if i%20==0 else '')+'%4.0f'%v for i,v in enumerate(L)])
from PIL import Image
W=1800;N=4096;h=max(1,(len(x)-N)//W);S=np.array([np.abs(np.fft.rfft(x[i*h:i*h+N]*np.hanning(N))) for i in range(W)]).T;f=np.fft.rfftfreq(N,1/48000);y=np.geomspace(40,14000,500);P=20*np.log10(S[np.searchsorted(f,y)]+1e-7);P=np.clip((P-np.percentile(P,40))/55,0,1)
Image.fromarray((P[::-1]*255).astype('u1')).save(R/'build/heard.png')
