"""Copies the sources of this project into a clone of its repository, refuses private data, commits, pushes and compares a fresh clone by SHA-256.
python publish.py <clone> <message file>"""
import sys,shutil,hashlib,subprocess,tempfile,re
from pathlib import Path
R=Path(__file__).resolve().parent;C=Path(sys.argv[1]);URL='https://github.com/munument1/Fallout4-Amusement-Modding-Project.git'
WANT=['*.md','publish.py','src/*','test/*.py','test/support_uv/*.py','film/*.py','film/vault_*.json','film/*.sh','film/*.txt','view-plugin/*','view-plugin/src/*','station-kit/*.py','station-kit/*.md','station-kit/*.ps1','station-kit/station_ports.json','station-kit/walk.json','station-kit/parts.json','rides-kit/*.py','rides-kit/*.md','rides-kit/model/*.py','rides-kit/ref/*','UPLOAD-YouTube/*.txt','UPLOAD-YouTube/Showcase/*.txt','film/vault_clear.json','UPLOAD-YouTube/Thumbnail.jpg','docs/*','nexus/*.py','nexus/*.bbcode','nexus/images/01-title.jpg']
L=sorted({f for w in WANT for f in R.glob(w) if f.is_file() and f.name not in('GPT-지시서.md','instructions.py')});sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();bad=0
for f in L:
    assert f.suffix.lower() not in('.nif','.ba2','.esp','.blend','.mp4','.dll'),f
    if f.suffix.lower() not in('.png','.jpg'):
        t=f.read_text('utf8',errors='replace')
        for w in(r'[\w.]+@(?!users\.noreply)[\w-]+\.(?:com|net|org|kr|io)\b',r'(?i)users[\\/]+seung',r'gh[pousr]_\w{20,}',r'(?i)(api[_-]?key|password)\s*[=:]\s*\S{8,}'):
            for m in re.findall(w,t):print('LOOK',f.relative_to(R),str(m)[:60]);bad+=1
print(len(L),'files',round(sum(f.stat().st_size for f in L)/1e6,1),'MB')
if bad or len(sys.argv)<3:sys.exit(bad and 'private data?')
git=lambda *a,d=C:subprocess.run(['git','-c','core.autocrlf=false',*a],cwd=d,check=True,capture_output=True,text=True).stdout
for f in C.rglob('*'):
    if f.is_file() and '.git' not in f.relative_to(C).parts:f.unlink()
for f in L:t=C/f.relative_to(R);t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,t)
git('add','-A');git('commit','-q','-F',sys.argv[2]);git('push','-q','origin','HEAD:main');h=git('rev-parse','HEAD').strip()
with tempfile.TemporaryDirectory() as T:
    subprocess.run(['git','-c','core.autocrlf=false','clone','-q','--depth','1',URL,T+'/c'],check=True);D=Path(T)/'c';assert git('rev-parse','HEAD',d=D).strip()==h
    d=[str(f.relative_to(R)) for f in L if sha(f)!=sha(D/f.relative_to(R))];n=sum(f.is_file() and '.git' not in f.relative_to(D).parts for f in D.rglob('*'));print('commit',h,'| files in a fresh clone',n,'| different',d)
    subprocess.run(['cmd','/c','attrib','-r',T+'\\*','/s'],capture_output=True)
