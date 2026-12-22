#!/usr/bin/env python3
"""Сборка звуков игры из записей CC0: слои -> эквалайзер, питч, помещение -> выравнивание громкости -> mp3-спрайты.

  python3 -I tools/build-sfx.py <free-sfx-library> <VSCO-2-CE> [--only имя,имя] [--wav папка]

Источники (все CC0): https://github.com/Robj1925/free-sfx-library , https://github.com/sgossner/VSCO-2-CE
Нужны numpy, scipy, ffmpeg. Результат: assets/sfx/{core,big,amb_*}.mp3 и sfx.json
"""
import json, os, re, subprocess, sys
import numpy as np
from scipy import signal

SR = 44100
LIB, VS = sys.argv[1], sys.argv[2]
opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sfx')
L = LIB + '/sounds/lavender-cc0-sounds/'
PACK = {
    'CR1': L + '80-CC0-creature-SFX/', 'CR2': L + '80-CC0-creature-sfx-2/', 'RPG': L + '80-CC0-RPG-SFX/', 'WM': L + '100-CC0-wood-metal-SFX/', 'S1': L + '100-CC0-SFX/',
    'V2': L + '100-cc0-sfx-2/sfx100v2_', 'BF': L + '75-cc0-breaking-falling-hit-sfx/bfh1_', 'BG': L + '25-CC0-bang-sfx/', 'MUD': L + '25-CC0-mud-sfx/mud_', 'SL': L + '40-cc0-water-splash-slime-sfx/',
    'KI': L + 'kenney_impactsounds/Audio/', 'KR': L + 'kenney_rpgaudio/Audio/', 'WO': L + 'Micro Pack - Organic Wooshes/', 'KN': L + 'Micro Pack - Kitchen Knives/',
    'EM': L + 'Micro Pack - NazdyNate - Electromagnetic Sounds/NazdyNate ', 'BE': L + 'beast_or_animal/', 'MA': L + 'warfork-cc0/sounds/players/male/', 'CE': L + 'bb - Novice Cello (Nov 2021)/',
    'RE': LIB + '/sounds/redeclipse-ambience/', 'BL': LIB + '/sounds/sound-cc0/', 'BM': LIB + '/sounds/barty-motion-graphics/',
    'VP': VS + '/Percussion/', 'VD': VS + '/VSCO 1 Percussion/drums/', 'VG': VS + '/VSCO 1 Percussion/varMetal/Gong/', 'VM': VS + '/VSCO 1 Percussion/varMetal/various/', 'VW': VS + '/VSCO 1 Percussion/varWood/', 'NB': VS + '/Miscellania Raw/Misc 2/NepaleseBells/',
}
used, cache = {}, {}

def load(ref):
    if ref in cache: return cache[ref]
    pk, name = ref.split(':', 1)
    p = next((PACK[pk] + name + e for e in ('.ogg', '.wav', '_main.wav') if os.path.exists(PACK[pk] + name + e)), None)
    if not p: raise SystemExit('нет файла ' + ref)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64); x -= x.mean(); used.setdefault(pk, set()).add(name)
    on = np.argmax(np.abs(x) > np.abs(x).max() * .03); x = x[max(0, on - 90):]  # тишина в начале ломает склейку слоёв
    cache[ref] = x; return x

def filt(x, hp=0, lp=0, o=2):
    if hp: x = signal.sosfilt(signal.butter(o, hp, 'hp', fs=SR, output='sos'), x)
    if lp: x = signal.sosfilt(signal.butter(o, min(lp, 20000), 'lp', fs=SR, output='sos'), x)
    return x

def peakrms(x, w=.06):
    n = max(1, int(SR * w)); c = np.cumsum(np.r_[0, x ** 2, np.zeros(n)]); return np.sqrt((c[n:] - c[:-n]).max() / n) + 1e-9

def layer(ref, db=0, at=0, p=1, hp=0, lp=0, s=0, d=0, fi=.001, fo=.03, rev=0, dr=0):
    """db громкость, at начало, p высота, s/d вырезка в исходных секундах, rev задом наперёд, dr насыщение (низ слышен на телефоне)"""
    x = load(ref); x = x[int(s * SR):int((s + d) * SR) if d else None].copy()
    if p != 1:
        n = int(len(x) / p); x = np.interp(np.arange(n) * p, np.arange(len(x)), filt(x, lp=.45 * SR / p) if p > 1 else x)
    x = filt(x, hp, lp)
    if rev: x = x[::-1].copy()
    if dr: x = np.tanh(x / peakrms(x) * dr)
    a, b = min(len(x), int(fi * SR) + 1), min(len(x), int(fo * SR) + 1)
    x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b) ** 2
    return np.r_[np.zeros(int(at * SR)), x / peakrms(x) * 10 ** (db / 20)]

_ir = {}
def room(x, mix, t, dark=3500):
    """каменное помещение: ранние отражения и глухой хвост"""
    if (t, dark) not in _ir:
        r = np.random.default_rng(7); n = int(SR * t * 1.1); k = np.arange(n) / SR
        h = r.standard_normal(n) * 10 ** (-3 * k / t) * np.minimum(1, k / .02); h = filt(h, 180, dark, 1)
        for ms, g in ((11, .9), (19, -.7), (29, .55), (41, -.45), (57, .3)): h[int(ms * SR / 1000)] += g * 12
        _ir[t, dark] = h / np.sqrt((h ** 2).sum())
    w = signal.fftconvolve(x, _ir[t, dark]); y = np.r_[x, np.zeros(len(w) - len(x))]; return y + w * mix

_kw = signal.butter(2, 120, 'hp', fs=SR, output='sos')
def loud(x):
    """заметность на слух: низ до 120 Гц телефон не играет, верх около 3 кГц ухо слышит лучше"""
    y = signal.sosfilt(_kw, x); y = y + .6 * filt(y, 1500, 6000, 1); return 20 * np.log10(peakrms(y, .12))

def finish(x, target, dur):
    x = filt(x, 32); 
    if dur and len(x) > dur * SR:
        x = x[:int(dur * SR)]; n = int(min(.45, dur * .4) * SR); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    for _ in range(4):  # громкость после мягкого ограничения пиков
        x = x * 10 ** ((target - loud(x)) / 20); a = np.abs(x); x = np.where(a > .55, np.sign(x) * (.55 + .4 * np.tanh((a - .55) / .4)), x)
    e = np.abs(x) > 10 ** (-58 / 20); end = len(x) - np.argmax(e[::-1]); x = x[:end]; n = min(len(x), 400); x[-n:] *= np.linspace(1, 0, n); return x

SFX = {}  # имя: (спрайт, громкость, предельная длина, [варианты])
def snd(name, tgt, dur, *variants, sp='core', rm=None):
    if len(variants) == 1 and callable(variants[0][0] if isinstance(variants[0], tuple) else None): f, n = variants[0]; variants = [f(i) for i in range(n)]
    SFX[name] = (sp, tgt, dur, variants, rm)
Y = layer
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfx-recipes.py'), encoding='utf-8').read())

def stats(x):
    X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); e = np.cumsum(x ** 2); t = np.argmax(e > e[-1] * .9) / SR
    return dict(len=len(x) / SR, t90=t, L=loud(x), pk=20 * np.log10(np.abs(x).max()), hz=(X * f).sum() / X.sum(), low=X[f < 150].sum() / X.sum())

def enc(x, path, q, ch):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-map_metadata', '-1', '-c:a', 'libmp3lame', *q, path], input=x.astype(np.float32).tobytes(), check=True)

def main():
    only = (opt('--only') or '').split(',') if opt('--only') else None; wav = opt('--wav'); os.makedirs(OUT, exist_ok=True)
    mark = np.zeros(int(.12 * SR)); mark[int(.06 * SR)] = .9; mark = filt(mark, 0, 9000) * 2  # щелчок-метка: декодеры по-разному срезают начало mp3
    sprites = {}; meta = {}
    for name, (sp, tgt, dur, vs, rm) in SFX.items():
        if only and name not in only: continue
        for i, v in enumerate(vs):
            n = max(map(len, v)); x = np.zeros(n)
            for a in v: x[:len(a)] += a
            if rm: x = room(x, *rm)
            x = finish(x, tgt, dur); s = stats(x); print('%-9s %d  %.2f с  90%%:%.2f  гр %.1f  пик %.1f  центр %5.0f Гц  низ %.2f' % (name, i, s['len'], s['t90'], s['L'], s['pk'], s['hz'], s['low']))
            buf = sprites.setdefault(sp, [mark]); at = sum(map(len, buf)) / SR; meta.setdefault(name, dict(f=sp, v=[]))['v'].append([round(at, 4), round(len(x) / SR, 3)]); buf += [x, np.zeros(int(.05 * SR))]
            if wav: os.makedirs(wav, exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', f'{wav}/{name}{i}.wav'], input=x.astype(np.float32).tobytes())
    if only: return
    for k, b in sprites.items(): x = np.concatenate(b); enc(x, f'{OUT}/{k}.mp3', ['-q:a', '5'], 1); print(k, '%.1f с' % (len(x) / SR), os.path.getsize(f'{OUT}/{k}.mp3'))
    amb = {}
    for k, (chan, tgt) in AMB.items():
        cs = []
        for x in chan:  # бесшовная петля: конец перетекает в начало
            n = int(AMB_LEN * SR); f = int(AMB_FADE * SR); x = np.resize(x, n + f); t = np.linspace(0, np.pi / 2, f); y = x[:n].copy(); y[:f] = x[:f] * np.sin(t) + x[n:n + f] * np.cos(t); cs.append(y)
        y = np.stack(cs, 1); y *= 10 ** ((tgt - max(20 * np.log10(np.sqrt((signal.sosfilt(_kw, c) ** 2).mean())) for c in y.T)) / 20); y = np.tanh(y / .7) * .7
        pad = int(.15 * SR); m = np.repeat(mark[:, None], 2, 1); z = np.concatenate([m, y[-pad:], y, y[:pad]]); enc(z, f'{OUT}/amb_{k}.mp3', ['-b:a', '56k', '-joint_stereo', '1'], 2)
        amb[k] = [round((len(m) + pad) / SR, 5), AMB_LEN]; print('amb', k, os.path.getsize(f'{OUT}/amb_{k}.mp3'))
    json.dump(dict(mark=.06, sfx=meta, amb=amb), open(f'{OUT}/sfx.json', 'w'), separators=(',', ':'))
    for k in sorted(used): print(k, ', '.join(sorted(used[k])))
main()
