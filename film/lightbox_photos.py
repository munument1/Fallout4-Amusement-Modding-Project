"""Single pictures of 1.1.0 for the Nexus page, taken in FO4 Lightbox on Spectacle Island; the game is not started.
python film/lightbox_photos.py <work folder> <out folder> [scene ...] [--small]
The parts come from the release ZIP and stand where the kit puts them.  The rides stand still and nobody sits in them."""
import sys
sys.dont_write_bytecode = True
import base64, json, math, os, time
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R/'film'), str(R/'src')]
import coaster_runs as G, vault_shots as V
C = G.C
LINE = ['mono_station', 'mono_straight', 'mono_up', 'mono_long', 'mono_right', 'mono_right', 'mono_straight', 'mono_station', 'mono_half', 'mono_left', 'mono_straight', 'mono_right', 'mono_down', 'mono_long', 'mono_station']

UPON = 70.      # the ground rises by about this much under a wide ride


def put(n, p, h=0.):
    c, s = math.cos(math.radians(h)), math.sin(math.radians(h)); return [n, [round(float(v), 3) for v in (c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0, *(np.array(p, float)+C), 1)]]


def line():
    """the monorail line of film/rides_film.py, and a car at its first station"""
    k = json.loads((R/'build/rides/mono_station.json').read_text())['kinds']; names = json.loads(os.environ['MONOS']); p, h, o, st = np.array([-900., -900., 560.]), 0., [], []
    for n in LINE:
        ln, b, rise = k[names.index(n)]; x, y = 0., ln
        if b: w = ln/math.radians(abs(b)); x, y = w*(1-math.cos(math.radians(b)))*(1 if b > 0 else -1), w*math.sin(math.radians(abs(b)))
        a = math.radians(h); q = p+[x*math.cos(a)+y*math.sin(a), -x*math.sin(a)+y*math.cos(a), rise]; u = (p+q)/2; o.append(put(n, p, h))
        if n == 'mono_station': st.append((p, h))
        if n in ('mono_station', 'mono_straight', 'mono_long'): o += [put('mono_post_512', u-[0, 0, 21], h), put('mono_shaft_512', u-[0, 0, 533], h)]
        p, h = q, h+b
    return o+[put('mono_car', st[0][0]+[0, 256, 0], st[0][1])], st


def scenes():
    o = lambda a, d, h, z, at=(0, 0): ([at[0]+d*math.cos(math.radians(a)), at[1]+d*math.sin(math.radians(a)), h], [*at, z])
    one = lambda k, z=UPON: [put(k, (0, 0, z))]; tea = one('ride_teacups'); car, st = line(); s = np.array(st[0][0])+[0, 256, 0]; co = [[n, w] for n, w in G.parts('wizard')]; z = G.UP+G.BASE
    P, A, *_ = G.course('wizard'); m = [*A[0][:, 0], 0, *A[0][:, 1], 0, *A[0][:, 2], 0, *P[0], 1]; i = int(np.argmin(np.linalg.norm(P-(C+[0, 250, z]), axis=1))); m = [*A[i][:, 0], 0, *A[i][:, 1], 0, *A[i][:, 2], 0, *P[i], 1]; c = P[i]-C
    return {'teacups-out': (tea, 19.1, *o(40, 2150, 640, 470), 56, .7), 'teacups-close': (tea, 19.1, *o(20, 1000, 420, 130), 62, .6), 'teacups-day': (tea, 15., *o(60, 1900, 760, 260), 52, 0),
            'carousel': (one('ride_carousel'), 19.1, *o(40, 1750, 420, 440), 54, .7), 'ferris': (one('ride_ferris'), 19.1, *o(-60, 1650, 480, 520), 54, .7), 'wheel': (one('ride_coaster_wheel'), 19.1, *o(-60, 3900, 1000, 1350), 50, .6), 'big': (one('ride_big_lights')+[['meshes\\dlc04\\setdressing\\rides\\ferriswheel\\dlc04rideferriswheel01anim.nif', put('', (0, 0, UPON))[1]]], 19.1, *o(-20, 5000, 1300, 1800), 50, .6), 'ship': (one('ride_ship'), 19.1, *o(-60, 1900, 620, 500), 50, .6),
            'mono-seat': (car, 15., s+[-25, -98, 124], s+[-25, 400, 124], 88, .3), 'mono-front': (car, 15., s+[0, 108, 130], s+[0, 600, 120], 88, .3),          # where the eyes are in P1NRCMono
            'mono-out': (car, 15., s+[-900, 620, 330], s+[0, 40, 70], 60, .3), 'mono-car': (car, 15., s+[-420, 330, 190], s+[0, 0, 90], 65, .3), 'mono-near': (car, 15., s+[640, -560, 330], s+[40, 0, 90], 62, .3),
            'mine-cart': (co+[['cart_mine', [round(float(v), 4) for v in m]]], 15., c+[-300, 260, 150], c+[0, 0, 45], 60, .3)}


# shrubs, grass and stumps that would grow through a ride
WILD = "if(%s&&!window.bare){window.bare=1;for(const t of lightbox.cellTemplates){const q=(t.items||[])[0]||{},n=(q.edid||'')+' '+(q.model||'');if(!t.lod&&/shrub|bush|grass|stump|tree|log|weed|plant|flora|marsh/i.test(n))for(const h of t.shapes)if(h._batch)h._batch.inst.length=0}if(lightbox.cellTouched)lightbox.cellTouched();lightbox.version++}"


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; home, out = Path(a[0]), Path(a[1]); size = (960, 540) if '--small' in sys.argv else (1920, 1080); out.mkdir(parents=True, exist_ok=True); G.setup(home); (home/'shots').mkdir(exist_ok=True); Z = scenes(); todo = a[2:] or list(Z)

    async def ride(js):
        await js(G.PREP % (15, "null", .3, *size)); on = None
        for k in todo:
            t = time.time(); L, hour, eye, to, fov, bright = Z[k]; await js("await lightboxDev.setLighting({weather:'clear',hour:%s});lightbox.settings.exposureBias=%s" % (hour, bright))
            if on is not L:
                n = await js("for(const m of coaster)lightbox.removeModel(m);coaster=[];for(const [n,w] of %s){const m=await lightboxDev.loadNif(n.includes('\\\\')?n:'meshes\\\\P1NCoaster\\\\'+n+'.nif','main');if(!m)return n;m.fixedWorld=new Float32Array(w);coaster.push(m)}return coaster.length" % json.dumps(L)); assert n == len(L), n; on = L; n = L[0][0].startswith('ride_')
                if not n: await js(G.PAINT % (json.dumps(G.ROW), G.GAIN))          # the rides take other rows of the same palette
                await js(WILD % json.dumps(n))
            cam = V.camera(np.array(eye)+C, np.array(to)+C, fov); b = await js("const c=%s;lightbox.settings.fovH=c.fov;Object.assign(lightbox.camera,c);lightbox.version++;for(let i=0;i<70;i++){lightbox.pollLum();lightbox.frame(1/30);if(i%%5==0)await new Promise(r=>setTimeout(r,40))}lightbox.frame(1/30);const b=await new Promise(r=>lightbox.canvas.toBlob(r,'image/png'));const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)" % json.dumps(cam))
            (out/f'{k}.png').write_bytes(base64.b64decode(b)); print(k, len(L), 'parts, %.0f s' % (time.time()-t), flush=True)
    os.environ['CELL'] = os.environ.get('CELL', 'SpectacleIslandExt10'); V.serve(home, [], size, ride)


if __name__ == '__main__':
    import coaster_kit as B; os.environ['MONOS'] = json.dumps(list(B.MONOS)); main()
