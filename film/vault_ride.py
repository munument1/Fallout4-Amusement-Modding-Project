"""Ride the whole Vault 88 line in FO4 Lightbox, without starting the game: the real car model is moved along the rails
frame by frame and the camera sits inside it.
python film/vault_ride.py <work folder> <out.mp4> [from second] [to second] [--small]      FFMPEG = path of ffmpeg
Lightbox runs no game scripts: no doors, sounds, companions or settlers; those need the game."""
import sys
sys.dont_write_bytecode = True
import json, math, os, subprocess, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import vault_near as N, vault_shots as V, vault_tour as T
SPEED, FPS = 260., 30            # the car's own speed
SEAT = np.array([float(v) for v in os.environ.get('SEAT', '0,100,126').split(',')])   # eye in the car: right, ahead, up


def path():
    """-> per frame: place, heading and slope, all smooth, starting and stopping gently"""
    f = N.frames(16); f[:, 2] += T.LIFT; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f[:, :3], axis=0), axis=1))]
    h = np.degrees(np.unwrap(np.radians(f[:, 3]))); g = np.arange(d[0], d[-1], 8.); cols = [np.interp(g, d, c) for c in (f[:, 0], f[:, 1], f[:, 2], h, f[:, 4])]
    def soft(c, w):
        k = np.exp(-.5*(np.arange(-3*w, 3*w+1)/w)**2); return np.convolve(np.pad(c, 3*w, mode='edge'), k/k.sum(), 'valid')
    cols[3] = soft(cols[3], 8); cols[4] = soft(cols[4], 8); cols[2] = soft(cols[2], 5); look = soft(cols[3], 22)
    a, b = 256., g[-1]-256.; t = np.arange(0, 1e4, 1/FPS); ramp = 4.; s = np.where(t < ramp, SPEED*t*t/(2*ramp), SPEED*(t-ramp/2)); end = (b-a)/SPEED+ramp/2
    T_ = end+ramp/2; k = t > T_-ramp; s[k] = (b-a)-SPEED*(T_-t[k])**2/(2*ramp); s = a+s[t <= T_]
    return np.array([np.interp(s, g, c) for c in (*cols, look)]).T


def axes(h, e):
    a = math.radians(h); r = np.array([math.cos(a), -math.sin(a), 0]); u = np.array([math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e)]); return r, u, np.cross(r, u)


def frame(q):
    """-> the car's matrix and the passenger's camera"""
    p = q[:3]; r, u, v = axes(q[3], q[4]); m = [*r, 0, *u, 0, *v, 0, *p, 1]; eye = p+r*SEAT[0]+u*SEAT[1]+v*SEAT[2]; f = axes(q[5], q[4]*.8)[1]; f = f-np.array([0, 0, .05])
    return [round(float(x), 4) for x in m], V.camera(eye, eye+f*100, 85)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; home, out = Path(a[0]), Path(a[1]); Q = path(); total = len(Q)/FPS
    lo, hi = float(a[2]) if len(a) > 2 else 0, float(a[3]) if len(a) > 3 else total; Q = Q[int(lo*FPS):int(hi*FPS)]; size = (960, 540) if '--small' in sys.argv else (1920, 1080)
    print('whole ride %.0f s, filming %.0f to %.0f s' % (total, lo, min(hi, total)), flush=True); V.setup(home)
    ff = subprocess.Popen([os.environ['FFMPEG'], '-nostdin', '-v', 'error', '-y', '-f', 'mjpeg', '-framerate', str(FPS), '-i', 'pipe:0', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)

    class Take(BaseHTTPRequestHandler):
        def do_POST(self):
            ff.stdin.write(self.rfile.read(int(self.headers['Content-Length']))); self.send_response(200); self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Content-Length', '0'); self.end_headers()
        def log_message(self, *a): pass
    srv = HTTPServer(('127.0.0.1', 0), Take); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/'

    async def ride(js):
        t = time.time(); seen = await js("const L=lightbox;window.car=await lightboxDev.loadNif('meshes\\\\P1NCoaster\\\\mono_car.nif','main');L.needsFrame=()=>false;L.settings.exposureBias=%s;L.fixedSize=[%d,%d];return car?L.models.length:0" % (os.environ.get('BRIGHT', '1.5'), *size)); assert seen, 'the car did not load'
        step = "for(const [m,c] of %s){car.fixedWorld=new Float32Array(m);lightbox.settings.fovH=c.fov;Object.assign(lightbox.camera,c);lightbox.version++;%s}"
        first = frame(Q[0]); await js(step % (json.dumps([first]*40), "lightbox.pollLum();lightbox.frame(1/30);await new Promise(r=>setTimeout(r,20));"))
        if '--bench' in sys.argv:           # where the time of a frame goes
            for name, change in (('as is', {}), ('msaa 2', dict(msaa=2)), ('no light shadows', dict(msaa=4, lightShadows=False)), ('no occlusion', dict(lightShadows=True, ao=False)), ('no sun shadows', dict(ao=True, shadows=False)), ('no particles', dict(shadows=True, particles=False))):
                ms = await js("Object.assign(lightbox.settings,%s);const px=new Uint8Array(4),G=lightbox.gl;let a=0,b=0,c=0;for(const [m,cam] of %s){car.fixedWorld=new Float32Array(m);Object.assign(lightbox.camera,cam);lightbox.version++;const t0=performance.now();lightbox.frame(1/30);const t1=performance.now();G.readPixels(0,0,1,1,G.RGBA,G.UNSIGNED_BYTE,px);const t2=performance.now();const q=await new Promise(r=>lightbox.canvas.toBlob(r,'image/jpeg',.95));const t3=performance.now();a+=t1-t0;b+=t2-t1;c+=t3-t2}return [a,b,c].map(v=>Math.round(v/10))" % (json.dumps(change), json.dumps([frame(q) for q in Q[:10]])))
                print(f'{name:18} script {ms[0]} ms, picture {ms[1]} ms, packing {ms[2]} ms', flush=True)
            return
        # a picture is packed while the next one is drawn, at most three at a time, and sent in order
        await js("window.sent=Promise.resolve();window.open_=0")
        for i in range(0, len(Q), 30):
            await js(step % (json.dumps([frame(q) for q in Q[i:i+30]]), "lightbox.pollLum();lightbox.frame(1/30);open_++;const b=new Promise(r=>lightbox.canvas.toBlob(r,'image/jpeg',.95));sent=sent.then(()=>b).then(x=>fetch('%s',{method:'POST',mode:'no-cors',body:x})).then(()=>{open_--});await new Promise(r=>setTimeout(r,0));while(open_>3)await new Promise(r=>setTimeout(r,2));" % url))
            if i % 150 == 0: print('%d of %d frames, %.0f s' % (min(i+30, len(Q)), len(Q), time.time()-t), flush=True)
        await js("await sent")
    try: V.serve(home, [], size, ride)
    finally: ff.stdin.close(); ff.wait(60); srv.shutdown()
    print(out, out.stat().st_size, flush=True)


if __name__ == '__main__':
    main()
