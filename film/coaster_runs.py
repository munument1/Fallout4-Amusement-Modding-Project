"""The ready-made coasters running, filmed in FO4 Lightbox on Spectacle Island; the game is not started.
python film/coaster_runs.py <work folder> <out folder> [key[:cut] ...] [--small] [--look]      FFMPEG = path of ffmpeg
The rails, posts, platform and stairs stand where P1NRCPrefab puts them; the cart moves over it with the station script's own speed rule (prefabs.drive).
cuts: wide (the camera follows the cart from a distance), ride (from the seat).  --look: a few single pictures instead of films."""
import sys
sys.dont_write_bytecode = True
import json, math, os, subprocess, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R/'film'), str(R/'src')]
import pieces as K, prefabs as F, vault_shots as V
C, UP, BASE, HEAD, FPS = np.array([75008., -62848., 964.]), 300., 240., 119., 30
KEYS = ['switchback', 'eight', 'wizard', 'mouse', 'rabbit', 'wolves', 'cyclone', 'pretzel']
ROW = [(102, 76, 63), (106, 79, 65), (116, 80, 66), (124, 81, 66), (111, 79, 60), (112, 79, 59), (113, 81, 61), (110, 83, 65), (99, 75, 57), (91, 66, 52)]; GAIN = os.environ.get('GAIN', '1.75')      # DLC04 PaintedMetal01_LGrad, last row
HOUR = float(os.environ.get('HOUR', '15'))

# clear the trees, put the sea back and the missing fifth ground texture; then the paint's own palette row, as bright as in the game's pictures
PREP = "const L=lightbox;await lightboxDev.setLighting({weather:'clear',hour:%s});window.cart=%s;window.coaster=[];let cut=0;for(const t of L.cellTemplates){const q=(t.items||[])[0]||{},n=(q.edid||'')+' '+(q.model||'');if(!t.lod&&/tree|sapling|branch/i.test(n)&&!/stump/i.test(n)){cut++;for(const h of t.shapes)if(h._batch)h._batch.inst.length=0}}if(L.cellTouched)L.cellTouched();for(const w of L.waters)w.visible=false;L.addWater(-180000,-320000,330000,190000,450);window.cut=cut;L.waters[L.waters.length-1].consts[4]=[5,.055,.13,.19,.93];{const G=L.gl;window.dark=0;for(const q of L.lands){G.bindBuffer(G.ARRAY_BUFFER,q._bufs[6]);const d=new Float32Array(G.getBufferParameter(G.ARRAY_BUFFER,G.BUFFER_SIZE)/4),n=q.layerTex.length;G.getBufferSubData(G.ARRAY_BUFFER,0,d);for(let i=0;i<d.length;i+=4){const v=d[i]+d[i+1]+d[i+2]+d[i+3];if(v<.98){dark++;d[i+(n>1?1:0)]+=1-v}}G.bufferSubData(G.ARRAY_BUFFER,0,d)}}L.needsFrame=()=>false;L.settings.exposureBias=%s;L.fixedSize=[%d,%d]"
PAINT = "const G=lightbox.gl;if(!window.paint){const row=%s,d=new Uint8Array(64*4);for(let u=0;u<64;u++){const x=u/7,i=Math.min(Math.floor(x),8),f=x-i;for(let c=0;c<3;c++)d[u*4+c]=Math.min(255,%s*(row[i][c]*(1-f)+row[i+1][c]*f));d[u*4+3]=255}window.paint=G.createTexture();G.bindTexture(G.TEXTURE_2D,paint);G.texImage2D(G.TEXTURE_2D,0,G.SRGB8_ALPHA8,64,1,0,G.RGBA,G.UNSIGNED_BYTE,d);for(const [k,v] of [[G.TEXTURE_MIN_FILTER,G.LINEAR],[G.TEXTURE_MAG_FILTER,G.LINEAR],[G.TEXTURE_WRAP_S,G.CLAMP_TO_EDGE],[G.TEXTURE_WRAP_T,G.CLAMP_TO_EDGE]])G.texParameteri(G.TEXTURE_2D,k,v)}await new Promise(r=>setTimeout(r,600));for(const m of coaster)for(const h of m.shapes)if(h.mat.greyscale){for(const o of [h.mat,h.live])if(o)o.env_mask_scale=.35;if(h.tex&&h.tex.palette)h.tex.palette={...h.tex.palette,tex:paint}}lightbox.version++"


def course(key):
    """-> places, axes (right, forward, up), time and speed every few units of the whole lap"""
    D = F.load()[key]; names = D['names']; P, A, T, S = [], [], [], []; v, t = 180., 0.
    for i, (n, (x, y, z, h)) in enumerate(D['rails']):
        p = F.P[n]; ln = p[2]; w = F.WAY.get(p[7], 0); m = max(2, round(ln/24)); a = math.radians(h*45); c, s = math.cos(a), math.sin(a); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); old = K.frame(n, 0)[0][2]
        for j in range(m):
            q, B = K.frame(n, j/m); P.append(M@q+[x, y, z]); A.append(M@B); T.append(t); S.append(v); d = ln/m; hh = K.frame(n, (j+1)/m)[0][2]; e = v*v-2*(686.7*(hh-old)+8.2*d+.000022*v*v*d); old = hh
            if w == 1: e = max(e, 90000.)
            elif w == 2: e = max(e-680*d, 67600.)
            elif w == 5: e = max(e, min(e+2200*d, 2250000.))
            elif w == 4: e = max(e-1100*d, 14400.)
            elif w == 3: e = 90000.
            u = math.sqrt(max(e, 14000.)); t += d/((u+v)/2)/F.PACE; v = u
        if w == 4: t += 3/F.PACE
    return np.array(P)+C+[0, 0, UP+BASE], np.array(A), np.array(T), np.array(S), t


def at(k, t):
    """-> place and axes of the cart at a time"""
    P, A, T, S, end = k; t = t % end; i = min(np.searchsorted(T, t, 'right')-1, len(T)-1); j = (i+1) % len(T); u = (t-T[i])/max((T[j] if j else end)-T[i], 1e-6); B = A[i]*(1-u)+A[j]*u
    f = B[:, 1]/np.linalg.norm(B[:, 1]); r = np.cross(f, B[:, 2]); r /= np.linalg.norm(r); return P[i]*(1-u)+P[j]*u, np.column_stack([r, f, np.cross(r, f)])


def thrill(k, sec=8.):
    """the stretch of the lap with the most height lost and the highest speed"""
    P, A, T, S, end = k; best = max(np.arange(1., max(end-sec, 1.5), .25), key=lambda a: (lambda q: S[q].mean()/300+np.maximum(-np.diff(P[q, 2]), 0).sum()/250)(np.where((T >= a) & (T < a+sec))[0])); return float(best)


def shot(key, k, cut, sun):
    """-> per picture: the cart's matrix and the camera"""
    P = k[0]; lo, hi = P.min(0), P.max(0); mid = (lo+hi)/2; size = max(np.ptp(P[:, 0]), np.ptp(P[:, 1])); a = thrill(k); out = []; look = None
    first, last = (a-1.2, a+4.3) if cut == 'wide' else (a+1.5, a+8.)
    ride = at(k, a+1.5)[0]-mid; side = math.atan2(sun[1], sun[0]); low = math.atan2(ride[1], ride[0]); most = {'mouse': 3.2, 'cyclone': 1.9, 'pretzel': 1.9}.get(key, .9); side += max(-most, min(most, (low-side+math.pi) % (2*math.pi)-math.pi))      # the sun behind the camera, and the drop on the near side as far as that allows
    for t in np.arange(first-1, last, 1/FPS):
        p, B = at(k, t); m = [*B[:, 0], 0, *B[:, 1], 0, *B[:, 2], 0, *p, 1]
        if cut == 'wide':
            look = p if look is None else look+(p-look)*.12; far = size*(.66 if most > 1 else .80); g = side+.35-.05*(t-first); eye = np.array([mid[0]+far*math.cos(g), mid[1]+far*math.sin(g), max(hi[2]+size*.10, lo[2]+size*.30)]); to = look*.72+np.array([*mid[:2], look[2]])*.28; cam = V.camera(eye, to, 62)
        else:
            f = at(k, t+.22)[1][:, 1]; look = f if look is None else look+(f-look)*.3; eye = p+B[:, 2]*HEAD; cam = V.camera(eye, eye+look*100, 88)
        if t >= first: out.append(([round(float(x), 4) for x in m], cam))
    return out


def parts(key):
    """-> [model, place, heading] of every part, as the plugin's own list has them (coaster_kit.extra)"""
    D = F.load()[key]; o = [(n, x, y, z, 45.*h) for n, (x, y, z, h) in D['rails']]+[('post%d' % n, x, y, z, 0.) for n, x, y, z in D['posts']]+[('stairs_u', 336., 256., -256., 90.)]+[('platform_post_256', x, y, -26., 0.) for x in (102., 314.) for y in (10., 502.)]; r = []
    for n, x, y, z, h in o:
        c, q = math.cos(math.radians(h)), math.sin(math.radians(h)); p = C+[x, y, z+BASE+UP]; r.append([n, [round(float(v), 3) for v in (c, -q, 0, 0, q, c, 0, 0, 0, 0, 1, 0, *p, 1)]])
    return r


def setup(home):
    import zipfile
    mo = home/'mo2'
    for q in ('mods/Coaster', 'profiles/Shot', 'overwrite'): (mo/q).mkdir(parents=True, exist_ok=True)
    z = R/'dist/WastelandCoasters-1.1.0.zip'; mark = mo/'mods/Coaster/from.txt'
    if not mark.exists() or mark.read_text() != str(z.stat().st_size): zipfile.ZipFile(z).extractall(mo/'mods/Coaster'); mark.write_text(str(z.stat().st_size))
    (mo/'ModOrganizer.ini').write_text(f"[General]\ngameName=Fallout 4\ngamePath=@ByteArray({V.GAME.as_posix()})\nselected_profile=@ByteArray(Shot)\n"); (mo/'portable.txt').write_text('')
    (mo/'profiles/Shot/modlist.txt').write_text('+Coaster\n'); (mo/'profiles/Shot/plugins.txt').write_text('*P1NCoaster.esp\n'); (mo/'profiles/Shot/settings.ini').write_text('[General]\nLocalSettings=false\n')


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; home, out = Path(a[0]), Path(a[1]); small, look = '--small' in sys.argv, '--look' in sys.argv; size = (960, 540) if small or look else (1920, 1080); out.mkdir(parents=True, exist_ok=True)
    jobs = [(q.split(':')[0], c) for q in a[2:] or KEYS for c in (q.split(':')[1:] or ['wide', 'ride'])]; setup(home); pipe = [None]

    class Take(BaseHTTPRequestHandler):
        def do_POST(self):
            b = self.rfile.read(int(self.headers['Content-Length'])); pipe[0](b); self.send_response(200); self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Content-Length', '0'); self.end_headers()
        def log_message(self, *a): pass
    srv = HTTPServer(('127.0.0.1', 0), Take); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/'; load = lambda n: "await lightboxDev.loadNif('meshes\\\\P1NCoaster\\\\%s.nif','main')" % n

    async def ride(js):
        t = time.time(); await js(PREP % (HOUR, load('cart'), os.environ.get('BRIGHT', '.3'), *size)); on = None; sun = await js('return lightbox.env.sunDir'); print('kinds of trees taken away', await js('return cut'), 'corners of the ground whose fifth texture is missing', await js('return dark'), 'sun', sun, flush=True)
        step = "for(const [m,c] of %s){cart.fixedWorld=new Float32Array(m);lightbox.settings.fovH=c.fov;Object.assign(lightbox.camera,c);lightbox.version++;%s}"
        grab = "lightbox.pollLum();lightbox.frame(1/30);open_++;const b=new Promise(r=>lightbox.canvas.toBlob(r,'image/jpeg',.95));sent=sent.then(()=>b).then(x=>fetch('%s',{method:'POST',mode:'no-cors',body:x})).then(()=>{open_--});await new Promise(r=>setTimeout(r,0));while(open_>3)await new Promise(r=>setTimeout(r,2));" % url
        for key, cut in jobs:
            if on != key:
                ok = await js("for(const m of coaster)lightbox.removeModel(m);coaster=[];for(const [n,w] of %s){const m=await lightboxDev.loadNif('meshes\\\\P1NCoaster\\\\'+n+'.nif','main');if(!m)return 0;m.fixedWorld=new Float32Array(w);coaster.push(m)}return coaster.length" % json.dumps(parts(key))); assert ok, key; on = key
                # the paint's own palette row, as bright as it is in the game's pictures of the same coasters
                await js(PAINT % (json.dumps(ROW), GAIN))
            Q = shot(key, course(key), cut, sun); name = out/f'{key}-{cut}'; await js("window.sent=Promise.resolve();window.open_=0;"+step % (json.dumps([Q[0]]*25), "lightbox.pollLum();lightbox.frame(1/30);await new Promise(r=>setTimeout(r,15));"))
            if look:
                Q = [Q[i] for i in (10, len(Q)//2, len(Q)-10)]; n = [0]
                def keep(b, name=name, n=n): (out/f'{name.name}-{n[0]}.jpg').write_bytes(b); n[0] += 1
                pipe[0] = keep; ff = None
            else:
                ff = subprocess.Popen([os.environ['FFMPEG'], '-nostdin', '-v', 'error', '-y', '-f', 'mjpeg', '-framerate', str(FPS), '-i', 'pipe:0', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', str(name)+'.mp4'], stdin=subprocess.PIPE); pipe[0] = ff.stdin.write
            try:
                for i in range(0, len(Q), 30): await js(step % (json.dumps(Q[i:i+30]), grab))
                await js("await sent")
            finally:
                if ff: ff.stdin.close(); ff.wait(60)
            print(name.name, len(Q), 'pictures, %.0f s' % (time.time()-t), flush=True)
    os.environ['CELL'] = os.environ.get('CELL', 'SpectacleIslandExt10')
    try: V.serve(home, [], size, ride)
    finally: srv.shutdown()


if __name__ == '__main__':
    main()
