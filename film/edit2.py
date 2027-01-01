"""python -B film/edit2.py [small] [--skip-missing] [--test]"""
import argparse
import bisect
import ctypes
import json

import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import wave
from functools import lru_cache

sys.dont_write_bytecode = True
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
if os.name == 'nt':
    if not ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000):
        raise ctypes.WinError()
else:
    os.nice(10)

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# COASTER_CUTS=cuts3 renders the ride showcase instead of the introduction
LIST = os.getenv('COASTER_CUTS') or 'cuts2'
CUTS = __import__(LIST).CUTS
NAME = {'cuts2':'WastelandCoasters','cuts3':'WastelandCoasters-Showcase','cuts4':'WastelandCoasters-AllRides'}[LIST]

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'build/film'
OUT = HERE.parent / 'build/film-out'
FPS, SR = 30, 48000
FLAGS = getattr(sp, 'BELOW_NORMAL_PRIORITY_CLASS', 0)
LEGACY = Path.home()/r'Documents/Codex/2026-12-23/new-chat/work/deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe'


def ffmpeg():
    exe = os.getenv('FFMPEG') or shutil.which('ffmpeg') or (OUT/'ffmpeg.exe')
    if not Path(exe).is_file():
        exe = LEGACY
    return [str(exe), '-hide_banner', '-nostats', '-y', '-filter_threads', '1', '-threads', '1']


# The music: "Main Theme" of OpenRCT2 by Allister Brimble, CC BY-SA 4.0, whole.  For a shorter film give JUMP two beats where the song sounds alike, such as (260, 368).
SONG, JUMP = HERE.parent/'build/music/title.wav', (200, 200)


def bars():
    """Where the bars of the shortened song begin, in seconds, and how long it is."""
    d = json.loads((HERE/'beats.json').read_text())
    b, (i, j) = d['beats'], JUMP
    t = b[:i] + [v-b[j]+b[i] for v in b[j:]]
    return [0.] + [v for v in t[d['first']::4] if v > .8], d['seconds']-b[j]+b[i]


def song(path):
    d = json.loads((HERE/'beats.json').read_text())
    with wave.open(str(SONG)) as g:
        x = np.frombuffer(g.readframes(g.getnframes()),'<i2').reshape(-1,2).astype('f')
    a, b = [round((d['beats'][k]-.012)*SR) for k in JUMP]
    n = round(.03*SR) if a != b else 1
    w = np.linspace(0,1,n)[:,None]
    y = np.concatenate([x[:a], x[a:a+n]*np.cos(w*np.pi/2)+x[b:b+n]*np.sin(w*np.pi/2), x[b+n:]])
    with wave.open(str(path),'wb') as g:
        g.setparams((2,2,SR,0,'NONE',''))
        g.writeframes(y.clip(-32768,32767).astype('<i2').tobytes())


def clip(name):
    """A shot filmed in Lightbox (film/coaster_runs.py) is a film of its own, 30 pictures a second -> its path and length"""
    p = OUT/'runs'/(name+'.mp4')
    if not p.is_file():
        return None, 0
    log = sp.run(ffmpeg()+['-i',str(p),'-map','0:v','-c','copy','-f','null','-'],stderr=sp.PIPE,check=True,creationflags=FLAGS).stderr.decode('utf8','replace')
    return p, int(log[log.rindex('frame='):].split('=')[1].split()[0])


def timeline(cuts, skip):
    plan, missing, grid = [], [], bars()
    k = 0
    for c in cuts:
        last = c is cuts[-1]
        start, k = grid[0][min(k,len(grid[0])-1)], k+c['bars']
        stop = grid[1] if last or k >= len(grid[0]) else grid[0][k]
        at, n = round(start*FPS), round(stop*FPS)-round(start*FPS)
        d = SRC/c['cut']
        mp4, many = clip(c['cut'])
        try:
            t = [i/FPS for i in range(many)] if mp4 else json.loads((d/'times.json').read_text('utf8'))['t']
            t = [x-t[0] for x in t]
            files = {p.name for p in d.glob('*.png')}
            if len(t)<2 or any(b<a for a,b in zip(t,t[1:])) or not mp4 and any(f'{i:05}.png' not in files for i in range(len(t))):
                raise ValueError('incomplete')
        except (OSError, ValueError, KeyError) as e:
            missing.append(c['cut'])
            continue
        a = max(0, t[-1]+c['start']) if c['start']<0 else c['start']
        short = a+(n-1)/FPS*c['rate']-t[-1]
        if short > .05:
            move = min(a, short)
            a -= move
            print(f"{c['cut']}: {short:.2f} s short, begins {move:.2f} s earlier", flush=True)
        plan.append(dict(c, mp4=mp4, d=d, t=t, a=a, at=at, n=n))
    print('bars wanted', k, 'of', len(grid[0]))
    if missing:
        print('Missing/incomplete:', ', '.join(dict.fromkeys(missing)), flush=True)
        if not skip:
            raise SystemExit('Use --skip-missing to render available footage.')
        for p, q in zip(plan, plan[1:]+[dict(at=round(grid[1]*FPS))]):
            p['n'] = q['at']-p['at']
    return plan, round(grid[1]*FPS)


def soundtrack(plan, total, dst):
    music = dst/'music.wav'
    song(music)
    mix = dst/'mix.wav'
    with wave.open(str(music)) as src, wave.open(str(mix), 'wb') as out:
        out.setparams((2, 2, SR, 0, 'NONE', ''))
        for p in plan:
            n = p['n']*(SR//FPS)
            x = np.frombuffer(src.readframes(n), '<i2').reshape(-1,2).astype('f')
            x = np.pad(x, ((0,n-len(x)), (0,0))) * .54
            sound = p['d']/'sound.wav'
            if sound.is_file() and p['rate'] >= 1:
                with wave.open(str(sound)) as g:
                    if (g.getframerate(),g.getnchannels(),g.getsampwidth()) != (SR,2,2):
                        raise ValueError(str(sound))
                    g.setpos(min(g.getnframes(), round(p['a']*SR)))
                    rate = p['rate']
                    raw = np.frombuffer(g.readframes(n*rate), '<i2').reshape(-1,2)
                # Box low-pass before integer speed-up.
                y = raw[:len(raw)//rate*rate].reshape(-1,rate,2).mean(axis=1)
                m = len(y)
                edge = np.minimum(np.arange(m), np.arange(m)[::-1])[:,None]
                x[:m] *= 1-.33*np.minimum(1,edge/(SR*.16))
                x[:m] += .36*y*np.minimum(1,edge/(SR*.035))
                print('Game audio:', p['cut'], round(m/SR,2))
            out.writeframes(x.clip(-32768,32767).astype('<i2').tobytes())
    norm = 'loudnorm=I=-16:TP=-1.5:LRA=11'
    log = sp.run(ffmpeg()+['-i',str(mix),'-af',norm+':print_format=json','-f','null','-'],
                 stderr=sp.PIPE, check=True, creationflags=FLAGS).stderr
    stats = json.loads(log[log.rindex(b'{'):log.rindex(b'}')+1])
    for key in ('I','TP','LRA','thresh'):
        norm += f':measured_{key}='+stats['input_'+key.lower()]
    return mix, norm+':offset='+stats['target_offset']+':linear=true'


def caption(p, size):
    if not p['en']:
        return None
    w,h = size
    scale = w/1920
    big = p['big']
    layer = Image.new('RGBA', size)
    draw = ImageDraw.Draw(layer)
    for text, face, pts, y in [
        (p['en'], 'georgiab.ttf', 116 if big else 62, 800 if big else 925),
    ]:
        font = ImageFont.truetype('C:/Windows/Fonts/'+face, round(pts*scale))
        x = w//2 if big else round(88*scale)
        draw.text((x,round((y-p['up'])*scale)),text,font=font,anchor='mt' if big else 'lt',
                  fill='#fffbef',stroke_width=max(1,round(scale*2)),stroke_fill='#271910')
    left,top,right,bottom = layer.getbbox()
    box = max(0,left-55), max(0,top-55), min(w,right+55), min(h,bottom+55)
    layer = layer.crop(box)
    shadow = Image.new('RGBA',layer.size,(11,7,4))
    shadow.putalpha(layer.getchannel('A').filter(ImageFilter.GaussianBlur(13*scale))
                    .point(lambda v:min(185,v*3)))
    return box[:2], Image.alpha_composite(shadow,layer)


@lru_cache(maxsize=3)
def picture(path, size):
    with Image.open(path) as src:
        return src.convert('RGB').resize(size,Image.Resampling.BILINEAR)


def frames(plan,total,size):
    black = Image.new('RGB',size)
    for p in plan:
        print(p['cut'], p['at'], p['n'], flush=True)
        cap = caption(p,size)
        film = p['mp4'] and sp.Popen(ffmpeg()+['-v','error','-ss','%.4f' % p['a'],'-i',str(p['mp4']),'-vf','scale=%d:%d' % size,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE,creationflags=FLAGS)
        for i in range(p['n']):
            t = p['a'] + i*p['rate']/FPS
            k = bisect.bisect_left(p['t'],t)
            if k and (k==len(p['t']) or t-p['t'][k-1] <= p['t'][k]-t):
                k -= 1
            if film:          # its last picture stays when it is a frame short
                raw = film.stdout.read(size[0]*size[1]*3)
                image = still = Image.frombytes('RGB',size,raw) if len(raw) == size[0]*size[1]*3 else still
            else:
                image = picture(p['d']/f'{k:05}.png',size)
            alpha = min(1,(i+1)/6,(min(p['n'],165)-i)/8)
            if cap and alpha>0:
                pos, layer = cap
                mask = layer.getchannel('A')
                if alpha<1:
                    mask = mask.point(lambda v:v*alpha)
                image = image.copy()
                image.paste(layer,pos,mask)
            j = p['at']+i
            fade = min(1,(j+1)/12,(total-1-j)/27)
            yield Image.blend(black,image,fade) if fade<1 else image
        if film:
            film.stdout.close(); film.wait()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('size',nargs='?',choices=['small'])
    parser.add_argument('--skip-missing',action='store_true')
    parser.add_argument('--test',action='store_true')
    args = parser.parse_args()
    cuts = CUTS
    if args.test:
        cuts = [dict(c,bars=2) for c in cuts if c['cut'] in
                ('set-dragon','high-build','set-wizard','chase-dragon','mono-call')]
    plan,total = timeline(cuts,args.skip_missing)
    dst = (OUT if LIST=='cuts2' else OUT/LIST)
    dst = dst/'small' if args.size else dst
    if args.test:
        dst = dst/'test'
    dst.mkdir(parents=True,exist_ok=True)
    print(f'{total/FPS:.2f} s', flush=True)
    chapters = []
    for p in plan:
        if p['chapter'] or not chapters:
            sec = p['at']//FPS
            chapters.append(f"{sec//60}:{sec%60:02} {p['chapter'] or p['en'] or p['cut']}")
    (dst/'chapters.txt').write_text('\n'.join(chapters)+'\n','utf8')
    mix,norm = soundtrack(plan,total,dst)
    size = (1280,720) if args.size else (1920,1080)
    output = dst/(NAME+'.mp4')
    tmp = dst/'rendering.mp4'
    cmd = ffmpeg()+['-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%size,
        '-r',str(FPS),'-i','-','-i',str(mix),'-af',norm,'-ar',str(SR),
        '-c:v','libx264','-threads:v','10','-preset','veryfast' if args.size or LIST=='cuts4' else 'fast',
        '-crf','23' if args.size else '20' if LIST=='cuts4' else '17','-pix_fmt','yuv420p','-c:a','aac','-threads:a','1',
        '-b:a','192k','-movflags','+faststart',str(tmp)]
    with sp.Popen(cmd,stdin=sp.PIPE,creationflags=FLAGS) as pipe:
        for frame in frames(plan,total,size):
            pipe.stdin.write(frame.tobytes())
    if pipe.returncode:
        raise SystemExit(pipe.returncode)
    tmp.replace(output)
    print(output)


if __name__ == '__main__':
    main()
