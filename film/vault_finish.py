"""Joins build/film-out/vault/part-*.mp4 and lays the car's sound under it, looped from the game's own recording.  python film/vault_finish.py   (FFMPEG in the environment)"""
import os, subprocess, wave
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; D = R/'build/film-out/vault'; F = os.environ['FFMPEG']; parts = sorted(D.glob('part-?.mp4'))


def pictures(p):
    t = subprocess.run([F, '-hide_banner', '-i', str(p), '-map', '0:v', '-c', 'copy', '-f', 'null', '-'], capture_output=True).stderr.decode('utf8', 'replace'); return int(t[t.rindex('frame='):].split('=')[1].split()[0])


def edge(p, n):          # brightness of one picture
    b = subprocess.run([F, '-v', 'error', '-ss', '%.3f' % (n/30), '-i', str(p), '-frames:v', '1', '-vf', 'scale=160:90,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout; return np.frombuffer(b, 'u1').astype(float)


n = [pictures(p) for p in parts]; sec = sum(n)/30; print([p.name for p in parts], n, '%.1f s' % sec)
for a, b, k in zip(parts, parts[1:], n): x, y = edge(a, k-2), edge(b, 0); print(a.stem, '->', b.stem, 'brightness %.0f -> %.0f, difference %.1f' % (x.mean(), y.mean(), abs(x-y).mean()))
with wave.open(str(R/'build/film/vault-in/sound.wav')) as g: sr = g.getframerate(); x = np.frombuffer(g.readframes(g.getnframes()), '<i2').reshape(-1, 2).astype('f')[sr:16*sr]
c = sr; w = np.sin(np.linspace(0, np.pi/2, c))[:, None]; y = np.zeros((int((sec+20)*sr), 2), 'f'); i = 0
while i < sec*sr: z = x.copy(); z[:c] *= w; z[-c:] *= w[::-1]; y[i:i+len(z)] += z[:len(y)-i]; i += len(z)-c
y = y[:int(sec*sr)]; t = np.arange(len(y))/sr; y *= (np.clip(t/4, 0, 1)*np.clip((sec-t)/4, 0, 1))[:, None]*3
with wave.open(str(D/'car.wav'), 'wb') as g: g.setparams((2, 2, sr, 0, 'NONE', '')); g.writeframes(y.clip(-32768, 32767).astype('<i2').tobytes())
(D/'parts.txt').write_text(''.join(f"file '{p.name}'\n" for p in parts)); out = D/'WastelandCoasters-Vault88.mp4'
subprocess.run([F, '-v', 'error', '-y', '-f', 'concat', '-i', str(D/'parts.txt'), '-i', str(D/'car.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', str(out)], check=True); print(out.name, out.stat().st_size, pictures(out))
