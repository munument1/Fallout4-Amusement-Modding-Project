"""The designed Vault 88 tour seen in FO4 Lightbox. No game is started.
python film/vault_shots.py <work folder> [ride|halls|names...] [--big]   pictures go to <work folder>/shots
The plugin from vault_plugin.py and the packed kit are read through a throw-away Mod Organizer folder; the user's own set-up is not opened."""
import sys
sys.dont_write_bytecode = True
import asyncio, base64, json, math, os, shutil, socket, subprocess, tempfile, time, urllib.request, zipfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'film')]
import vault_near as N, vault_tour as T
GAME = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Fallout 4')
APP = ROOT.parent/'dance-study/lightbox/FO4 Lightbox Recorder/fo4-lightbox/server/app.py'
EDGE = Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')


def views():
    """-> {name: (eye, target, field of view)}: the passenger's view before, in and after each hall, and the halls from outside"""
    d = json.loads((ROOT/'build/vault_tour.json').read_text())
    f = N.frames(); f[:, 2] += T.LIFT; out = {}
    for name, p, h, a, b, w, fl in d['halls']:
        k = name.replace(' ', '-')
        for tag, y in (('before', a-420), ('in', a+150), ('out', b-130)):
            i = int(np.argmin(np.linalg.norm(f[:, :3]-T.at(p, h, 0, y), axis=1))); g = f[min(i+14, len(f)-1)]
            out[f'{k}-{tag}'] = ([f[i, 0], f[i, 1], f[i, 2]+125], [g[0], g[1], g[2]+110], 85)
        out[f'{k}-outside'] = (T.at(p, h, -(w+330), a-620, 330), T.at(p, h, 0, a+100, 60), 80)
    for n, i in enumerate(np.linspace(20, len(f)-30, 24).astype(int)):
        g = f[i+12]; out[f'ride-{n:02d}'] = ([f[i, 0], f[i, 1], f[i, 2]+125], [g[0], g[1], g[2]+110], 85)
    return out


def setup(home):
    for q in ('mods/Scene', 'mods/Coaster', 'profiles/Shot', 'overwrite'): (home/'mo2'/q).mkdir(parents=True, exist_ok=True)
    mo = home/'mo2'
    subprocess.run([sys.executable, '-B', '-X', 'utf8', str(ROOT/'film/vault_plugin.py'), str(mo/'mods/Scene')], check=True)
    z = ROOT/'dist/WastelandCoasters-1.0.0.zip'; mark = mo/'mods/Coaster/from.txt'
    if not mark.exists() or mark.read_text() != str(z.stat().st_size): zipfile.ZipFile(z).extractall(mo/'mods/Coaster'); mark.write_text(str(z.stat().st_size))
    (mo/'ModOrganizer.ini').write_text(f"[General]\ngameName=Fallout 4\ngamePath=@ByteArray({GAME.as_posix()})\nselected_profile=@ByteArray(Shot)\n"); (mo/'portable.txt').write_text('')
    (mo/'profiles/Shot/modlist.txt').write_text('+Scene\n+Coaster\n'); (mo/'profiles/Shot/plugins.txt').write_text('*DLCworkshop03.esm\n*P1NCoaster.esp\n*P1NVaultTour.esp\n'); (mo/'profiles/Shot/settings.ini').write_text('[General]\nLocalSettings=false\n')


# ---------------------------------------------------------------- Lightbox and a private, hidden browser
def port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def camera(eye, to, fov):
    a, b = np.array(eye, float), np.array(to, float)
    d = (b-a)/np.linalg.norm(b-a)
    return dict(target=(a+10*d).tolist(), pan=[0, 0, 0], dist=10, pitch=-math.asin(d[2]), yaw=math.atan2(-d[1], -d[0]), fov=fov)


async def drive(url, cell, hour, jobs, size, log, ride=None):
    import websockets
    dbg, prof = port(), Path(tempfile.mkdtemp(prefix='crrail-edge-'))
    edge = subprocess.Popen([str(EDGE), '--headless=new', f'--remote-debugging-port={dbg}', f'--user-data-dir={prof}', '--no-first-run', '--use-angle=d3d11',
                             '--ignore-gpu-blocklist', '--window-size=1600,900', '--mute-audio', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json', timeout=2))
                page = next(t for t in tabs if t['type'] == 'page')
                break
            except (OSError, StopIteration):
                await asyncio.sleep(.25)
        async with websockets.connect(page['webSocketDebuggerUrl'], max_size=None) as ws:
            count = 0

            async def call(method, **params):
                nonlocal count
                count += 1
                me = count
                await ws.send(json.dumps(dict(id=me, method=method, params=params)))
                while True:
                    m = json.loads(await ws.recv())
                    if m.get('id') == me:
                        assert 'error' not in m, m
                        return m['result']

            async def js(code):
                r = await call('Runtime.evaluate', expression='(async()=>{'+code+'})()', awaitPromise=True, returnByValue=True)
                assert 'exceptionDetails' not in r, r['exceptionDetails'].get('exception', r)
                return r['result'].get('value')
            await call('Page.navigate', url=url)
            for _ in range(240):
                if await js('return !!(window.lightboxDev && lightboxDev.state.presets.length)'):
                    break
                await asyncio.sleep(.5)
            print('GPU', await js("const g=document.createElement('canvas').getContext('webgl2');const e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER)"), flush=True)
            t = time.time()
            await js("await lightboxDev.setRef('')")
            for _ in range(60):
                await js(f"await lightboxDev.openCell({{formid:'{cell}'}})")
                if await js('return !!lightboxDev.cells.info'):
                    break
                await asyncio.sleep(1)
            else:
                raise SystemExit('the cell did not open')
            print('cell loaded %.0f s' % (time.time()-t), flush=True)
            if ride:
                return await ride(js)
            for name, cam, h in jobs:
                t = time.time()
                await js(f"const c={json.dumps(cam)};lightbox.settings.fovH=c.fov;lightbox.settings.exposureBias={h or 0};document.getElementById('fov').value=c.fov;delete c.fov;"
                         "Object.assign(lightbox.camera,c);for(let i=0;i<60;i++){lightbox.pollLum();lightbox.frame(1/60);if(i%6==0)await new Promise(r=>setTimeout(r,60))}")
                r = await js(f"return await lightboxCapture('{name}.png',{size[0]},{size[1]})")
                assert r and 'saved' in r, r
                print(name, 'saved %.0f s' % (time.time()-t), flush=True)
    finally:
        subprocess.run(['taskkill', '/F', '/T', '/PID', str(edge.pid)], capture_output=True)
        time.sleep(.5)
        shutil.rmtree(prof, ignore_errors=True)


def serve(home, jobs, size, ride=None):
    out = home/'shots'; out.mkdir(exist_ok=True); p = port(); env = dict(os.environ, LOCALAPPDATA=str(home/'settings')); log = open(home/'server.log', 'w')
    srv = subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(APP), '--game', str(GAME), '--mo2', str(home/'mo2'), '--profile', 'Shot', '--port', str(p), '--no-browser', '--save-dir', str(out)], env=env, stdout=log, stderr=log)
    try:
        for _ in range(240):
            try: urllib.request.urlopen(f'http://127.0.0.1:{p}/api/status', timeout=5); break
            except OSError: assert srv.poll() is None, (home/'server.log').read_text()[-1500:]; time.sleep(.5)
        asyncio.run(drive(f'http://127.0.0.1:{p}/', os.environ.get('CELL', 'DLC06VaultWorkshop'), 12, jobs, size, log, ride))
    finally:
        srv.terminate(); srv.wait(10); log.close()


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; home = Path(a[0]); only = a[1:]; setup(home); V = views()
    pick = [k for k in V if not only or any(k == o or k.startswith(o) or o == 'halls' and not k.startswith('ride') for o in only)]
    serve(home, [(k, camera(*V[k]), float(os.environ.get('BRIGHT', '1.5'))) for k in pick], (1920, 1080) if '--big' in sys.argv else (960, 540))


if __name__ == '__main__':
    main()
