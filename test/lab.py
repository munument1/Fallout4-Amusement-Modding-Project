"""Opt-in, isolated local runtime QA. Requires a licensed installation and the user's existing test harness."""
import os, sys, json, shutil, pathlib, hashlib, re, time, math, datetime
P = pathlib.Path; HERE = P(__file__).resolve().parent; ROOT = HERE.parent
import tempfile,zipfile
MOD=os.environ.get("COASTER_MOD","P1NCoaster")      # P1NCoasterTrial is the older bare ride test
LAB=P(os.environ.get("P1NCoaster_LAB",P(tempfile.gettempdir())/"coaster-lab-1231-ride")).resolve()
assert LAB.parent==P(tempfile.gettempdir()).resolve() and LAB.name.startswith("coaster-lab-")
GAME=LAB/"game";SAFE=LAB/"backup";STEAM=P(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4")
W = (P.home()/"Documents/Codex/2026-12-23"); HH = W/"new-chat/work/benchkit/HeadlessHarness-0.3.0"; SE = W/"new-chat/work/benchkit/se/f4se_0_07_09"; ADDR = W/"gb03-2026-12-23-motel-draft/work/GB05R-HF1/shoot/game/Data/F4SE/Plugins/version-1-11-240-0.bin"
INI = P.home()/"OneDrive/Documents/My Games/Fallout4"; APP = P(os.environ["LOCALAPPDATA"])/"Fallout4"; SAVES = INI/"P1NCoasterLabSaves"
CUSTOM, PREFS, MAIN = INI/"Fallout4Custom.ini", INI/"Fallout4Prefs.ini", INI/"Fallout4.ini"; PLUG = next((f for f in APP.glob("*") if f.name.lower() == "plugins.txt"), APP/"Plugins.txt"); MARK = APP.parent/"HeadlessHarness/session.json"
os.environ.update(FO4_HARNESS_CONFIG=str(LAB/"harness.json"), FO4_GAME_DIR=str(GAME), FO4_HARNESS_RUNS=str(LAB/"runs")); os.environ.pop("FO4_MO2_DIR", None); sys.path.insert(0, str(HH/"runner"))
sha = lambda f: hashlib.file_digest(open(f, "rb"), "sha256").hexdigest()
def saves(): return sorted((f.name, f.stat().st_size, f.stat().st_mtime_ns) for f in (INI/"Saves").glob("*") if f.name != "steam_autocloud.vdf")     # 이 파일은 스팀이 켜질 때 시각만 바뀐다
def ft():
    import fo4test as F, psutil; assert F.GAME_DIR == GAME and F.MO2_DIR is None; L = lambda n: [p for p in psutil.process_iter(["name", "exe"]) if (p.info["name"] or "").lower() == n.lower()]
    F.process_running = lambda n: bool(L(n)); F.process_paths = lambda n: [P(p.info["exe"]) for p in L(n) if p.info["exe"]]
    def no(): raise RuntimeError("전체 강제 종료는 쓰지 않는다")
    F.kill_game = no; return F

def prep():
    for tool in (HH/"plugins/HeadlessHarness.dll",ADDR,SE/"f4se_loader.exe",SE/"f4se_1_11_240.dll",STEAM/"Fallout4.exe"):
        assert tool.is_file(),tool
    assert not LAB.exists()
    LAB.mkdir()
    for p in (LAB/"shots",LAB/"runs",GAME/"Data"/"F4SE"/"Plugins"):
        p.mkdir(parents=True,exist_ok=True)
    for f in STEAM.iterdir():
        if f.is_file() and f.suffix.lower() in (".exe",".dll",".ini",".ccc",".txt"):shutil.copy2(f,GAME/f.name)
    if (STEAM/"Fallout4").is_dir():shutil.copytree(STEAM/"Fallout4",GAME/"Fallout4")
    for f in (STEAM/"Data").rglob("*"):
        t=GAME/"Data"/f.relative_to(STEAM/"Data")
        if f.is_dir():t.mkdir(exist_ok=True)
        elif f.suffix.lower() in (".esm",".esl",".ba2",".bk2"):os.link(f,t)
        elif f.suffix.lower() not in (".esp",".dll"):shutil.copy2(f,t)
    for n in ("f4se_loader.exe", "f4se_1_11_240.dll"): shutil.copy2(SE/n, GAME/n)
    shutil.copytree(SE/"Data/Scripts", GAME/"Data/Scripts", dirs_exist_ok=True)
    for f in (HH/"plugins/HeadlessHarness.dll", ADDR): shutil.copy2(f, GAME/"Data/F4SE/Plugins"/f.name)
    (LAB/"harness.json").write_text(json.dumps(dict(gameDir=str(GAME), runtimes={"ae": {}}, runsLimitGB=0)), "utf8")

    (LAB/"project.txt").write_text(str(ROOT),"utf8")
    print("Isolated install",GAME)
    deploy()

def evidence_root():return ROOT
KIT=ROOT/"build/kit"/(MOD+".zip")
def staged_archive():
    w=LAB/"release.txt"                       # the players' archive instead of loose files: python test/lab.py deploy <zip>
    if w.is_file():return P(w.read_text("utf8"))
    return ROOT/"build"/(MOD+".zip") if MOD=="P1NCoasterTrial" else ROOT/"build/kit"/(MOD+".zip")
def names():
    with zipfile.ZipFile(staged_archive()) as q:return q.namelist()
FILES=names() if staged_archive().is_file() else []
def deploy(release=None):
    global FILES
    gone=set(FILES);w=LAB/"release.txt";w.write_text(str(P(release).resolve()),"utf8") if release else w.unlink(missing_ok=True);FILES=names()
    assert (LAB/"project.txt").read_text("utf8")==str(ROOT)
    assert (GAME/"Fallout4.exe").exists() and not ours() and not (LAB/"active").exists()
    for old in (GAME/"Data").glob("P1NCoaster*.esp"):
        if old.name!=MOD+".esp":old.rename(LAB/(old.name+".off"))      # only one of our test plugins at a time
    for n in gone-set(FILES):
        f=GAME/"Data"/n
        if f.is_file() and f.stat().st_nlink==1:f.unlink()
    z=staged_archive()
    with zipfile.ZipFile(z) as q:
        assert q.testzip() is None and set(q.namelist())==set(FILES)
        for n in FILES:
            f=GAME/"Data"/n;f.parent.mkdir(exist_ok=True,parents=True)
            assert (GAME/"Data").resolve() in f.resolve().parents and not f.is_symlink() and (not f.exists() or f.stat().st_nlink==1)
            f.write_bytes(q.read(n))
    (LAB/"build.sha256").write_text(sha(z),"ascii")
    print("Staged",sha(z),flush=True)

VIEW=P(os.environ.get("COASTER_VIEW_DLL",ROOT/"build/view/P1NCoasterView.dll"))      # our own optional plugin; COASTER_VIEW=1 puts it into the lab, otherwise it is taken out
def view_plugin():
    t=GAME/"Data/F4SE/Plugins"/VIEW.name
    if os.environ.get("COASTER_VIEW")=="1":
        if not t.is_file() or sha(t)!=sha(VIEW):shutil.copy2(VIEW,t)
        return True
    if t.exists():t.unlink()
    return False

CONFIGS=(CUSTOM,PREFS,MAIN,PLUG,MARK,APP/"UserDownloadedContent.txt",APP/"loadorder.txt",APP/"DLCList.txt")
def snapshot():
    return dict(configs={str(f):sha(f) if f.is_file() else None for f in CONFIGS},
                saves={f.name:sha(f) for f in (INI/"Saves").glob("*") if f.is_file() and f.name!="steam_autocloud.vdf"})
def idle():
    return (not ft().game_running() and not list(INI.glob("*LabSaves")) and
           (not CUSTOM.is_file() or b"labsaves" not in CUSTOM.read_bytes().lower()))
def prepare_settings(w,h,profile='solo'):
    assert idle() and ft().process_running("steam.exe")
    # Reserve the isolated save directory before archive I/O. If another lab won, abort before any profile write.
    SAVES.mkdir()
    try:
        def claimed():
            return not ft().game_running() and list(INI.glob("*LabSaves"))==[SAVES] and (not CUSTOM.is_file() or b"labsaves" not in CUSTOM.read_bytes().lower())
        time.sleep(1.6)
        assert claimed()
        assert {p.name for p in (GAME/'Data').glob('*.esp')}=={MOD+'.esp'}
        assert not list((GAME/'Data').rglob('*place*every*'))
        ours_too=[VIEW.name] if view_plugin() else []
        assert {p.name for p in (GAME/'Data/F4SE/Plugins').glob('*.dll')}=={'HeadlessHarness.dll',*ours_too}
        assert all(not f.is_symlink() and (not f.is_file() or f.stat().st_nlink==1) for f in CONFIGS)
        assert all(not (GAME/"Data"/n).is_symlink() and (GAME/"Data"/n).stat().st_nlink==1 for n in FILES)
        assert sha(staged_archive())==(LAB/"build.sha256").read_text("ascii")
        with zipfile.ZipFile(staged_archive())as pack:
            for n in FILES:
                assert sha(GAME/"Data"/n)==hashlib.sha256(pack.read(n)).hexdigest()
        assert not (LAB/"active").exists()
        if SAFE.exists():SAFE.rename(LAB/("backup-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")))
        SAFE.mkdir()
        assert claimed()
        state=snapshot()
        for f in CONFIGS:
            if f.is_file():
                shutil.copy2(f,SAFE/f.name)
                assert sha(SAFE/f.name)==state["configs"][str(f)]
        (SAFE/"before.json").write_text(json.dumps(state,indent=1),"utf8")
        assert claimed() and state==snapshot() and claimed()
        (LAB/"active").write_text("P1NCoaster","ascii")
    except BaseException:
        SAVES.rmdir()
        raise
    t=(SAFE/PREFS.name).read_bytes().decode("latin1")
    for k, v in {"iSize W": w, "iSize H": h, "bBorderless": 0, "bFull Screen": 0, "bSaveOnPause": 0, "bSaveOnTravel": 0, "bSaveOnWait": 0, "bSaveOnRest": 0, "bGamepadEnable": 0, "fShadowDistance": "9000.0000", "fDirShadowDistance": "9000.0000", "bDoDepthOfField": 0, "bMBEnable": 0}.items(): t, n = re.subn(rf"(?im)^{re.escape(k)}=[^\r\n]*", f"{k}={v}", t); assert n == 1, k
    t=re.sub(r"(?im)^fAudioMasterVolume=[^\r\n]*","fAudioMasterVolume="+(LOUD or "1.0000"),t);PREFS.write_bytes(t.encode("latin1")); esps = [MOD+".esp"]+extras(profile); APP.mkdir(exist_ok=True); PLUG.write_bytes(("".join("*"+n+"\r\n" for n in esps)).encode())
    CUSTOM.write_bytes(("[General]\r\nsLocalSavePath=P1NCoasterLabSaves\\\r\nbAlwaysActive=1\r\nsIntroSequence=\r\nbUseCombinedObjects=0\r\n[Archive]\r\nbInvalidateOlderFiles=1\r\nsResourceDataDirsFinal=\r\n[Interface]\r\nbShowTutorials=0\r\n[Audio]\r\nbEnableAudio="+("1" if LOUD else "0")+"\r\n[Display]\r\nbUsePreCulledObjects=0\r\n[Controls]\r\nbBackgroundMouse=1\r\n[Papyrus]\r\nbEnableLogging=1\r\nbEnableTrace=1\r\nbLoadDebugInformation=1\r\n[MAIN]\r\nbSaveOnPause=0\r\nbSaveOnTravel=0\r\nbSaveOnWait=0\r\nbSaveOnRest=0\r\n").encode()); print("프로필", esps)

def reset():
    assert (LAB/"active").exists() and not ft().game_running()
    assert not any(f!=SAVES for f in INI.glob("*LabSaves"))
    state=json.loads((SAFE/"before.json").read_text("utf8"))
    assert not CUSTOM.is_file() or b"P1NCoasterLabSaves" in CUSTOM.read_bytes() or sha(CUSTOM)==state["configs"][str(CUSTOM)]
    log=LAB/("after-"+datetime.datetime.now().strftime("%m%d-%H%M%S-%f"))
    log.mkdir()
    for f in CONFIGS:
        old=state["configs"][str(f)]
        if old is not None:
            assert sha(SAFE/f.name)==old
            if not f.exists() or sha(f)!=old:shutil.copy2(SAFE/f.name,f)
        elif f.exists():
            assert f.resolve().parent in (APP.resolve(),INI.resolve(),MARK.parent.resolve()) and not f.is_symlink()
            f.rename(log/f.name)
    if SAVES.exists():
        assert SAVES.resolve()==INI.resolve()/"P1NCoasterLabSaves" and not SAVES.is_symlink()
        SAVES.rename(log/SAVES.name)
    after=snapshot()
    assert state==after
    (LAB/"active").rename(log/"restored")
    report=evidence_root()/"qa"/"profile"
    report.mkdir(exist_ok=True,parents=True)
    (report/(log.name+".json")).write_text(json.dumps(dict(sha=(LAB/"build.sha256").read_text(),settings=len(state["configs"]),unchanged_files=len(state["saves"]),verified=state==after,quit=not ft().game_running(),lab_detached=not SAVES.exists()),indent=2))
    print("Verified profile hashes and",len(state["saves"]),"untouched user saves",flush=True)
def ours(): return [p.resolve() for p in ft().process_paths("Fallout4.exe")] == [(GAME/"Fallout4.exe").resolve()]
class Live:
    def __init__(s,conn=None):
        assert ours() and (LAB/"active").read_text()=="P1NCoaster" and b'P1NCoasterLabSaves' in CUSTOM.read_bytes(), "놀이기구 시험용 임시 게임만 허용"
        s.h = conn if conn is not None else ft().attach("coaster")
        s.call = s.h.call
    def c(s, cmd): return s.call("console.run", command=cmd).get("output", "").strip()
    def wait(s, n=30):
        """안내창이 뜨면 게임 시간이 서서 끝없이 기다리게 된다(2026-12-26). 짧게 기다리고, 창이 떠 있으면 닫는다."""
        bad = 0
        batch = 45
        while n > 0:
            take = min(batch, n)
            try: r = s.call("wait.frames", n=take, timeoutMs=6500)["reached"]
            except Exception: r = False
            if r:
                n -= take
                bad = 0
                continue
            # When another local renderer is active, shorter waits can still confirm
            # all required frames. An unconfirmed batch does not advance the count.
            batch = max(3,batch//3)
            m = s.call("input.state")["menus"]; bad += 1; assert bad < 12, m
            if "MessageBoxMenu" in m: s.call("input.button", key="Enter", holdMs=60); print("안내창 닫음", flush=True); time.sleep(1.2)
    def capture(s,**kwargs):
        assert ours() and not any("Workshop" in k for k in s.call("input.state")["menus"])
        return s.call("capture.shot",**kwargs)
    def shot(s, name): f = LAB/"shots"/f"{name}.png"; f.parent.mkdir(exist_ok=True); r = s.capture(path=str(f), timeoutMs=12000); assert r["saved"], r; return f
    def cam(s, p, q, wait=16): a, b, c = [j-i for i, j in zip(p, q)]; s.call("camera.set", mode="free", position=list(map(float, p)), rotation=[-math.atan2(c, math.hypot(a, b)), math.atan2(a, b)]); wait and s.wait(wait)
    def pos(s, ref): r = s.call("world.get", ref=ref); return r.get("ref", r)
    def place(s, base, x, y, z, yaw=0): r = s.c(f"player.placeatme {base:08x} 1"); m = re.search(r"([0-9A-Fa-f]{8})", r.split(">>")[-1] if ">>" in r else r); return r, m and m.group(1)

def extras(profile):
    extra={"solo":[],"hub":["P1NWorkshopMenu.esp"],"smm":["SettlementMenuManager.esp"],"both":["P1NWorkshopMenu.esp","SettlementMenuManager.esp"]}[profile]
    for n in extra: assert (GAME/"Data"/n).is_file(),n
    return extra
LOUD=os.environ.get("COASTER_SOUND","")          # e.g. 0.08: sound on, but hardly to be heard in the room; the recorder keeps full detail
def run(fn,profile='solo',size=(1440,810)):
    assert (LAB/"project.txt").read_text("utf8")==str(ROOT)
    assert not (LAB/"active").exists()
    extras(profile)
    assert idle(),"already in use"
    h=None
    try:
        prepare_settings(*size,profile=profile)
        assert ft().process_running("steam.exe") and not ft().game_running()
        assert list(INI.glob("*LabSaves"))==[SAVES]
        h=ft().launch("ae",hidden=True)
        if LOUD:
            import psutil,subprocess
            pid=[p.pid for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower()=="fallout4.exe"];assert len(pid)==1
            subprocess.Popen([str(ROOT/'build/listen/listen.exe'),str(pid[0]),"3000",str(ROOT/'build/listen/last.wav')],stdout=open(ROOT/'build/listen/last.txt','w'))
        x=Live(h)
        print("opened",x.call("harness.status").get("state"),flush=True)
        qadir=ROOT/'qa';qadir.mkdir(exist_ok=True)
        for _ in range(20):          # the game rewrites its list while it starts
            try:(qadir/'load.txt').write_bytes(PLUG.read_bytes());break
            except (FileNotFoundError,PermissionError):time.sleep(.5)
        fn(x)
    finally:
        if (LAB/"active").exists() and ours():
            try:
                if h is None:h=Live().h
                h.call("harness.quit")
            except Exception as e:print(str(e)[:125])
            finally:
                if h is not None:h.close()
            for _ in range(90):
                if not ours():break
                time.sleep(.5)
            if ours():stop()
            for _ in range(40):
                if not ours():break
                time.sleep(.5)
        if (LAB/"active").is_file():
            assert not ft().game_running(),"waiting for a normal quit"
            reset()
def stop():
    assert ours()
    x=Live()
    try:x.call("harness.quit")
    except Exception:pass
    finally:x.h.close()
def status():
    print(dict(installed=GAME.is_dir(),ours=ours(),idle=idle(),active=(LAB/"active").exists(),
        steam=ft().process_running("steam.exe"),other=[p.name for p in INI.glob("*LabSaves")]))
if __name__=="__main__":
    if sys.argv[1]=="deploy" and len(sys.argv)>2:deploy(sys.argv[2]);sys.exit()
    for task in sys.argv[1:]:dict(prep=prep,deploy=deploy,stop=stop,reset=reset,status=status)[task]()
