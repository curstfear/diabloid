#!/usr/bin/env python3
"""Offline orchestral score for the game: samples -> assets/music/*.mp3

usage: python3 tools/build-music.py <samples dir> <cache dir> [track ...]

<samples dir> holds two git clones (only the folders named in INSTR are needed):
  VSCO-2-CE  https://github.com/sgossner/VSCO-2-CE   CC0 1.0 (Versilian Studios, Ivy Audio)
  sso        https://github.com/peastman/sso         CC Sampling Plus 1.0 (Mattias Westlund et al.)

The music itself is composed below by hand (section SCORE): one motif, a turn around
the tonic that leaps a fifth and repeats the turn there, bent into a different mode
for every place. Needs numpy, scipy, soundfile and ffmpeg.
"""
import sys, os, re, glob, json, pickle, subprocess
import numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import gaussian_filter1d, minimum_filter1d

SR = 44100
SND = sys.argv[1] if len(sys.argv) > 1 else 'snd'
CACHE = sys.argv[2] if len(sys.argv) > 2 else 'cache'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'music')
os.makedirs(CACHE, exist_ok=True)

S = 'sso/Sonatina Symphonic Orchestra/Samples/'
V = 'VSCO-2-CE/'
SEMI = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}


def midi(n):
    m = re.match(r'([A-Ga-g])([#b]?)(-?\d)$', n)
    return SEMI[m[1].lower()] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)


# ---------------------------------------------------------------- INSTRUMENTS
# name: ([(glob, regex giving the note)], kind)   kind: sus | short | hit
N = r'([A-Ga-g]#?\d)'
INSTR = {
    'solo':     ([(S + 'Violin 2/violin_arco_vib_*', 'vib_' + N)], 'sus'),
    'solo2':    ([(V + 'Strings/Solo Violin/Arco Vib/*_f.wav', 'Vib_' + N)], 'sus'),
    'solospic': ([(V + 'Strings/Solo Violin/spic/*_v2_*', 'spic_' + N)], 'short'),
    'vln':      ([(S + '1st Violins/*-sus-*', 'sus-' + N)], 'sus'),
    'vln_v':    ([(V + 'Strings/Violin Section/susVib/*_v2*', 'Vib_' + N)], 'sus'),
    'vla':      ([(S + 'Violas/*-sus-*', 'sus-' + N)], 'sus'),
    'vla_v':    ([(V + 'Strings/Viola Section/susvib/*_v2*', '_' + N + '_')], 'sus'),
    'vc':       ([(S + 'Celli/*-sus-*', 'sus-' + N)], 'sus'),
    'vc_v':     ([(V + 'Strings/Cello Section/susvib/*v3*', 'susvib_' + N)], 'sus'),
    'cb':       ([(S + 'Basses/*-sus-*', 'sus-' + N)], 'sus'),
    'vln_t':    ([(S + '1st Violins/*-trm-*', 'trm-' + N)], 'sus'),
    'vla_t':    ([(S + 'Violas/*-trm-*', 'trm-' + N)], 'sus'),
    'vc_t':     ([(S + 'Celli/*-trm-*', 'trm-' + N)], 'sus'),
    'cb_t':     ([(S + 'Basses/*-trm-*', 'trm-' + N)], 'sus'),
    'vln_s':    ([(V + 'Strings/Violin Section/Spic/*_v2_*', 'Spic_' + N)], 'short'),
    'vla_s':    ([(V + 'Strings/Viola Section/spic/*_v2_*', 'spic_' + N)], 'short'),
    'vc_s':     ([(V + 'Strings/Cello Section/spic/*_v2_*', 'spic_' + N)], 'short'),
    'cb_s':     ([(S + 'Basses/*-stc-*', '-' + N + r'\.')], 'short'),
    'vc_m':     ([(S + 'Celli/*-stc-*', '-' + N + r'\.')], 'short'),
    'vln_m':    ([(S + '1st Violins/*-stc-*', '-' + N + r'\.')], 'short'),
    'hn_p':     ([(S + 'Horns/*-sus-mp-*', 'mp-' + N)], 'sus'),
    'hn_f':     ([(S + 'Horns/*-sus-ff-*', 'ff-' + N)], 'sus'),
    'hn_s':     ([(S + 'Horns/*-stc-*', '-' + N + r'\.')], 'short'),
    'tbn':      ([(S + 'Trombones/*-sus-*', 'sus-' + N)], 'sus'),
    'tbn_s':    ([(S + 'Trombones/*-stc-*', '-' + N + r'\.')], 'short'),
    'tuba':     ([(V + 'Brass/Tuba/sus/*_v2_*', 'sus_' + N)], 'sus'),
    'tuba_s':   ([(V + 'Brass/Tuba/stac/*_v2_*', 'stac_' + N)], 'short'),
    'choir':    ([(S + 'Chorus/chorus-*', 'male-' + N)], 'sus'),
    'org16':    ([(S + 'Organ/pedal-bourdon16ft/*', r'(\d{3})-')], 'sus'),
    'org8':     ([(S + 'Organ/great-opendiapason8ft/*', r'(\d{3})-')], 'sus'),
    'orgst':    ([(S + 'Organ/great-stoppeddiapason8ft/*', r'(\d{3})-')], 'sus'),
    'org4':     ([(S + 'Organ/great-principal4ft/*', r'(\d{3})-')], 'sus'),
    'harp':     ([(V + 'Strings/Harp/*', 'Harp_' + N)], 'hit'),
    'bell':     ([(S + 'Percussion/chimes-*', 'chimes-' + N)], 'hit'),
    'timp':     ([(V + 'Percussion/Timpani/*_v4_*', r'Timpani(\d)'), (V + 'Percussion/Timpani/Timpani1_Hit_v3*', r'Timpani(\d)')], 'hit'),
    'timp_p':   ([(V + 'Percussion/Timpani/*_Hit_v3_*', r'Timpani(\d)')], 'hit'),
}


# inharmonic instruments: the heard pitch, read off the partials (principal mode of the
# kettledrums; an octave under the 4th partial for the tubular bells)
TIMP = {1: 42.44, 2: 46.83, 3: 49.55, 4: 52.48, 5: 54.6}


def mono(x): return x.mean(axis=1)


def load(path):
    x, sr = sf.read(os.path.join(SND, path), dtype='float32', always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    x = x[:, :2]
    if sr != SR: x = signal.resample_poly(x, SR, sr, axis=0).astype('float32')
    return x


def env(x, w=441):
    m = mono(x) if x.ndim == 2 else x
    n = len(m) // w
    return np.sqrt((m[:n * w].reshape(n, w) ** 2).mean(1) + 1e-14)


def yin(x, lo, hi):
    """median f0 over frames; lo/hi in Hz"""
    W = max(2048, int(3 * SR / lo)); tm = int(SR / lo) + 2; out = []
    for s in np.linspace(0, max(0, len(x) - W - tm), 7).astype(int):
        f = x[s:s + W + tm]
        if len(f) < W + tm: f = np.pad(f, (0, W + tm - len(f)))
        n = 1 << int(np.ceil(np.log2(2 * W + tm)))
        r = np.fft.irfft(np.conj(np.fft.rfft(f[:W], n)) * np.fft.rfft(f, n), n)[:tm]
        c = np.cumsum(np.r_[0, f.astype('f8') ** 2])
        d = c[W] + (c[W:W + tm] - c[:tm]) - 2 * r
        d[0] = 0; cm = d * np.arange(tm) / np.maximum(np.cumsum(d), 1e-12); cm[0] = 1
        a = int(SR / hi); seg = cm[a:tm - 1]
        g = seg.min(); i = a + int(np.argmax(seg < g + .12))
        while i + 1 < tm - 1 and cm[i + 1] < cm[i]: i += 1
        y0, y1, y2 = cm[i - 1:i + 2]; q = y0 - 2 * y1 + y2
        out.append(SR / (i + (.5 * (y0 - y2) / q if q > 0 else 0)))
    return float(np.median(out))


def finetune(x, f0):
    """comb over a smoothed log-frequency spectrum, +-70 cents around f0"""
    n = 1 << 18; w = np.hanning(len(x)); X = np.abs(np.fft.rfft(x * w, n))
    c = np.arange(-70, 71, 2.); sc = np.zeros(len(c)); fr = np.arange(len(X)) * SR / n
    for h in range(1, 9):
        if f0 * h > 8000: break
        g = np.interp(f0 * h * 2 ** (np.arange(-110, 111, 2.) / 1200), fr, X)
        g = gaussian_filter1d(g, 6); g /= g.max() + 1e-12
        sc += g[20:-20] * (1 if h < 6 else .5)
    return f0 * 2 ** (c[int(sc.argmax())] / 1200)


def loop_points(x, a, b, xf):
    """best loop inside [a, b): the window before `end` must look like the one before `start`"""
    m = mono(x)[a:b]; L = len(m); w = xf
    if L < 4 * w: return None
    best = None
    for s in np.linspace(w, w + .3 * (L - 3 * w), 6).astype(int):
        t = m[s - w:s]; lo = s + max(w, int(.45 * (L - s)))
        seg = m[lo - w:L]
        if len(seg) <= w: continue
        cc = signal.fftconvolve(seg, t[::-1], 'valid')
        en = np.cumsum(np.r_[0, seg.astype('f8') ** 2]); en = en[w:] - en[:-w]
        q = cc / np.sqrt(np.maximum(en, 1e-12) * (t @ t + 1e-12))
        i = int(q.argmax())
        if best is None or q[i] > best[0]: best = (float(q[i]), a + s, a + lo + i)
    return best


def analyse(name):
    pats, kind = INSTR[name]; out = []
    seen = set()
    for pat, rx in pats:
        for p in sorted(glob.glob(os.path.join(SND, glob.escape(''), pat))):
            r = os.path.relpath(p, SND)
            if r in seen: continue
            m = re.search(rx, os.path.basename(p))
            if not m: continue
            seen.add(r)
            nom = int(m[1]) if m[1].isdigit() else midi(m[1])
            x = load(r); e = env(x); pk = e.max(); ipk = int(e.argmax())
            on = max(0, int(np.argmax(e > pk * 10 ** (-32 / 20))) * 441 - 220)
            hot = np.nonzero(e > pk * 10 ** (-14 / 20))[0]
            if kind == 'sus':
                a = hot[0] * 441 + int(.35 * SR); b = hot[-1] * 441 - int(.12 * SR)
                if b - a < .5 * SR: a = hot[0] * 441 + int(.1 * SR)
            else:
                a = ipk * 441; b = min(len(x), a + int((.35 if kind == 'short' else 1.2) * SR))
            seg = mono(x)[a:min(b, a + 3 * SR)].astype('f8')
            f = yin(seg, 440 * 2 ** ((nom - 69 - 14) / 12) if nom > 40 else 24, 440 * 2 ** ((nom - 69 + 26) / 12))
            f = finetune(seg, f); mm = 69 + 12 * np.log2(f / 440)
            if name.startswith('timp'): mm = TIMP[nom]
            if name == 'bell': mm = nom + 11.76
            d = dict(path=r, nom=nom, m=mm, on=on, pk=ipk * 441, a=a, b=b,
                     rms=float(np.sqrt((seg ** 2).mean())), top=float(np.abs(x).max()), n=len(x))
            if kind == 'sus': d['loop'] = loop_points(x, a, b, int({'choir': .55}.get(name, .2 if name[-2:] == '_t' else .12) * SR))
            out.append(d)
    return out


def bank(name):
    f = os.path.join(CACHE, name + '.pkl')
    if not os.path.exists(f): pickle.dump(analyse(name), open(f, 'wb'))
    return pickle.load(open(f, 'rb'))


if sys.argv[3:4] == ['--pitch']:
    for k in sys.argv[4:] or INSTR:
        b = bank(k)
        off = [d['m'] - d['nom'] for d in b]
        o = round(float(np.median(off)) / 12) * 12 if b else 0
        bad = [f"{os.path.basename(d['path'])}:{d['m'] - d['nom'] - o:+.2f}" for d in b if abs(d['m'] - d['nom'] - o) > .35]
        lp = [d['loop'][0] if d.get('loop') else 0 for d in b if 'loop' in d]
        print(f"{k:9s} n={len(b):3d} octave={o:+d} spread={np.std([v - o for v in off if abs(v - o) < .5]) * 100:.0f}c range={min(d['m'] for d in b):.0f}-{max(d['m'] for d in b):.0f}"
              + (f" loop min={min(lp):.2f} med={np.median(lp):.2f}" if lp else ''), 'BAD ' + ' '.join(bad) if bad else '')
    sys.exit()

# ---------------------------------------------------------------- PLAYER
_B, _X = {}, {}


def samples(name):
    if name not in _B:
        base = name.split(':')[0]
        b = bank(base)
        if base != 'timp' and base != 'timp_p' and base != 'bell':
            o = round(float(np.median([d['m'] - d['nom'] for d in b])) / 12) * 12
            b = [d for d in b if abs(d['m'] - d['nom'] - o) < 2]          # wrong readings are left out
        if name.endswith(':f'): b = [d for d in b if d['m'] > 66.4]       # women
        if name.endswith(':m'): b = [d for d in b if d['m'] < 66.4]       # men
        _B[name] = b
    return _B[name]


def wave(path):
    if path not in _X: _X[path] = load(path)
    return _X[path]


def stretch(d, start, need):
    """source from `start`, prolonged to `need` samples by correlation-matched crossfaded loops"""
    x = wave(d['path']); lp = d.get('loop')
    if start + need <= d.get('b', len(x)) or not lp:
        y = x[start:start + need]
        return y if len(y) == need else np.pad(y, ((0, need - len(y)), (0, 0)))
    q, a, b = lp; q = max(0., q)
    w = min(int((.55 if 'Chorus' in d['path'] else .12) * SR), a, b - a - 1)
    if start >= b - w: start = a
    t = np.linspace(0, np.pi / 2, w, dtype='f4')[:, None]; gi, go = np.sin(t), np.cos(t)
    n = np.sqrt(gi ** 2 + go ** 2 + 2 * gi * go * q)
    joint = (x[a - w:a] * gi + x[b - w:b] * go) / n
    parts, have = [x[start:b - w]], b - w - start
    while have < need:
        parts += [joint, x[a:b - w]]; have += b - a
    return np.concatenate(parts)[:need]


def interp(y, pos):
    i = pos.astype(np.int64); f = (pos - i).astype('f4')[:, None]
    y = np.concatenate([y[:1], y, y[-1:], y[-1:]]); i += 1
    a, b, c, e = y[i - 1], y[i], y[i + 1], y[i + 2]
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - e + f * (3 * (b - c) + e - a)))


class Track:
    def __init__(s, name, bpm, meter, bars, tail=4.5):
        s.name, s.spb, s.meter, s.bars = name, 60 / bpm, meter, bars
        s.loop = bars * meter * s.spb
        s.n = int((s.loop + tail) * SR)
        s.log = []; s.bus = {}; s.rng = np.random.default_rng(sum(map(ord, name)) * 7 + 1); s.rr = {}

    def buf(s, bus):
        if bus not in s.bus: s.bus[bus] = np.zeros((s.n, 2), 'f4')
        return s.bus[bus]

    def pick(s, inst, m, far=0):
        b = samples(inst); dist = np.array([abs(d['m'] - m) for d in b])
        ok = np.nonzero(dist < dist.min() + .75 + far)[0]
        k = s.rr.get((inst, round(m)), int(s.rng.integers(99))); s.rr[(inst, round(m))] = k + 1
        return b[ok[k % len(ok)]]

    def put(s, bus, t, y):
        a = int(round(t * SR)); y = y[max(0, -a):]; a = max(0, a)
        if a >= s.n: return
        y = y[:s.n - a].copy()
        if a + len(y) == s.n: y[-2000:] *= np.linspace(1, 0, 2000)[:, None][-len(y):]
        s.buf(bus)[a:a + len(y)] += y

    def tone(s, bus, inst, t, dur, m, db=0, atk=.05, rel=.2, legato=False, bend0=0, bend1=0, far=0, cents=0, shape=0):
        """one held note; bend0/bend1: semitones to slide in from / out to"""
        if t < 0: dur += t; t = 0
        s.log.append((bus, t, dur, m))
        d = s.pick(inst, m, far); n = int((dur + rel) * SR)
        if n < 64: return
        r = 2 ** ((m + cents / 100 - d['m']) / 12)
        curve = None
        if bend0 or bend1:
            c = np.zeros(n, 'f4')
            k = min(n, int(.085 * SR)); c[:k] += bend0 * (.5 + .5 * np.cos(np.linspace(0, np.pi, k)))
            k = min(n, int((rel + .05) * SR)); c[-k:] += bend1 * (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))
            curve = r * 2 ** (c / 12)
        pos = np.arange(n) * r if curve is None else np.concatenate([[0], np.cumsum(curve[:-1])])
        need = int(pos[-1]) + 4
        st = d['a'] + int(s.rng.uniform(0, .45) * min(SR, d['b'] - d['a'])) if legato and 'a' in d else d['on']
        y = interp(stretch(d, st, need), pos)
        g = np.ones(n, 'f4')
        k = min(n, max(32, int(atk * SR))); g[:k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** (1 if legato else 1.4)
        k = min(n, max(32, int(rel * SR))); g[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 1.3
        if shape:                                         # swell inside the note
            u = np.linspace(0, 1, n); g *= 10 ** (shape * (np.sin(np.pi * u ** .8) - .5) / 20)
        s.put(bus, t, y * (g * (.05 * 10 ** (db / 20) / d['rms']))[:, None])

    def hit(s, bus, inst, t, m, db=0, dur=None, rel=.12, cents=0):
        """a short or struck note, its attack placed on t"""
        s.log.append((bus, t, dur or 1, m))
        d = s.pick(inst, m); r = 2 ** ((m + cents / 100 - d['m']) / 12)
        pre = min(d['pk'] - d['on'], int(.035 * SR)) if INSTR[inst][1] == 'short' else 0
        st = d['pk'] - pre if INSTR[inst][1] == 'short' and d['pk'] - d['on'] > .06 * SR else d['on']
        x = wave(d['path'])[st:]
        n = int((len(x) - 4) / r); n = min(n, int((dur + rel) * SR)) if dur else n
        y = interp(x, np.arange(n) * r)
        k = min(n, int(rel * SR)); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]
        y[:64] *= np.linspace(0, 1, 64)[:, None][:len(y)]
        lag = min(.03, pre / SR / r)
        s.put(bus, max(0, t - lag), y * (.05 * 10 ** (db / 20) / d['rms']))

    def shot(s, bus, path, t, db=0, st=0, dur=None, rel=.3, fade=0, rev=False):
        """an unpitched sample; the level is set by its peak"""
        x = wave(path); e = env(x); on = max(0, int(np.argmax(e > e.max() * .03)) * 441 - 110)
        r = 2 ** (st / 12); x = x[on:]; n = int((len(x) - 4) / r)
        if dur: n = min(n, int((dur + rel) * SR))
        y = interp(x, np.arange(n) * r); k = min(n, int(rel * SR)); y[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
        if fade: k = min(n, int(fade * SR)); y[:k] *= np.linspace(0, 1, k)[:, None] ** 2
        s.put(bus, t, y * (.3 * 10 ** (db / 20) / np.abs(y).max()))

    def at(s, beat): return beat * s.spb
    def bar(s, b): return (b - 1) * s.meter * s.spb


# ---------------------------------------------------------------- NOTATION
def line(txt, bar=1, meter=4, tr=0):
    """'D4/1.5 Eb4/.5 r/2 | ...' -> [(beat, beats, midi, new bow)]; every bar is checked"""
    out, t, fresh = [], (bar - 1) * meter, True
    for b in txt.split('|'):
        t0 = t
        for tok in b.split():
            p, d = tok.split('/'); d = float(d)
            if p == 'r': fresh = True
            else:
                nb = fresh or p[0] == "'"
                out.append((t, d, midi(p.lstrip("'")) + tr, nb)); fresh = False
            t += d
        assert abs(t - t0 - meter) < 1e-6, (b, t - t0)
    return out


def harmony(txt, meter=4):
    """one bar per '|', chords inside it by ';': '[beats] S A T B bass'"""
    out, t = [], 0
    for b in txt.split('|'):
        cs = [c.split() for c in b.split(';')]
        for c in cs:
            d = float(c.pop(0)) if re.match(r'^[\d.]+$', c[0]) else meter / len(cs)
            assert len(c) == 5, c
            out.append((t, d, [midi(x) for x in c])); t += d
        assert abs(t / meter - round(t / meter)) < 1e-6, b
    return out


def voices(H, v, lo=1, hi=999, meter=4, tie=True, maxlen=99):
    """voice v of the harmony between two bars, repeated notes tied"""
    out = []
    for t, d, c in H:
        if not (lo - 1) * meter <= t < hi * meter: continue
        if tie and out and out[-1][2] == c[v] and abs(out[-1][0] + out[-1][1] - t) < 1e-6 and out[-1][1] + d <= maxlen:
            out[-1] = (out[-1][0], out[-1][1] + d, c[v], out[-1][3])
        else: out.append((t, d, c[v], not out))
    return out


def chord_at(H, beat):
    for t, d, c in reversed(H):
        if t <= beat + 1e-6: return c


# ---------------------------------------------------------------- PLAYING STYLES
def solo(T, notes, db=0, bus='solo', inst='solo', swell=2.2):
    """legato violin: overlapping bows, slides into the leaps, long notes breathe"""
    for i, (b, d, m, fresh) in enumerate(notes):
        nx = notes[i + 1] if i + 1 < len(notes) else None
        tied = nx and not nx[3] and abs(b + d - nx[0]) < 1e-6
        iv0 = m - notes[i - 1][2] if i and not fresh else 0
        iv1 = nx[2] - m if tied else 0
        t = T.at(b) + (T.rng.normal(0, .007) if b else 0) + (.012 if d >= 1.5 else 0)
        L = T.at(d)
        sl = lambda iv: float(np.clip(iv * (.45 if abs(iv) > 2 else .25), -2.2, 2.2))
        lvl = db + (1.2 if d >= 1.5 else 0) + (-.8 if d <= .5 else 0) + T.rng.normal(0, .4)
        if fresh: T.tone(bus, inst, t, L + .02, m, lvl, atk=.09, rel=.10 if tied else .38, bend1=sl(iv1) * .5, shape=swell if L > 1 else 0)
        else: T.tone(bus, inst, t - .035, L + .055, m, lvl, atk=.075, rel=.10 if tied else .38, legato=True,
                     bend0=-sl(iv0), bend1=sl(iv1) * .5, shape=swell if L > 1 else 0)


def section(T, notes, layers, bus, db=0, atk=.3, rel=.55, early=.08, spread=6, swell=1.5):
    """a desk of players on one line; layers: [(instrument, dB)]"""
    for b, d, m, fresh in notes:
        for inst, g in layers:
            t = T.at(b) - early + T.rng.normal(0, .014)
            T.tone(bus, inst, t, T.at(d) + early, m, db + g, atk=atk * (.6 if T.at(d) < .7 else 1), rel=rel, legato=T.at(b) == 0 or atk > .12,
                   far=.6, cents=T.rng.normal(0, spread / 2), shape=swell if T.at(d) > 1.5 else 0)


def choir(T, notes, db=0, bus='choir', atk=.32, rel=.7, who=None, dens=2):
    for b, d, m, fresh in notes:
        g = who or ('choir:f' if m >= 64 else 'choir:m')
        if g == 'choir:f' and m < 63: continue
        if g == 'choir:m' and m < 40: m += 12
        for k in range(dens):
            t = T.at(b) - .06 + T.rng.normal(0, .018) * (b > 0)
            T.tone(bus, g, t, T.at(d) + .06, m, db - 3 * (dens - 1) + T.rng.normal(0, .4), atk=min(atk, .5 * T.at(d)), rel=rel,
                   legato=True, far=1.2, cents=(-1) ** k * 5 + T.rng.normal(0, 2), shape=1.8 if T.at(d) > 1.5 else 0)


def shout(T, beat, ms, db=0, d=.16, bus='shout'):
    """a choral accent: same 'ah', hit hard and let go"""
    for m in ms:
        g = 'choir:f' if m >= 65 else 'choir:m'
        for k in range(2):
            T.tone(bus, g, T.at(beat) + abs(T.rng.normal(0, .008)), d, m, db + T.rng.normal(0, .5), atk=.022, rel=.26,
                   legato=True, far=1.2, cents=(-1) ** k * 6)


def spic(T, inst, bus, steps, div, bar, notefn, db=0, meter=4, acc=4.5, double=0):
    """steps: one bar of 'X' 'x' 'o' '.' ; notefn(step index, beat) -> midi"""
    for i, ch in enumerate(steps.replace(' ', '')):
        if ch == '.': continue
        b = (bar - 1) * meter + i / div; v = {'X': 0, 'x': -acc, 'o': -acc * 1.9}[ch]
        m = notefn(i, b)
        if m is None: continue
        T.hit(bus, inst, max(0, T.at(b) + T.rng.normal(0, .004)), m + double, db + v + T.rng.normal(0, .7), dur=.3, cents=T.rng.normal(0, 3))


D1 = V + 'VSCO 1 Percussion/drums/'
MT = V + 'VSCO 1 Percussion/varMetal/'
KIT = {
    'boom': [D1 + 'bass/bdrum_fff_1.wav', D1 + 'bass/bdrum_fff_2.wav', D1 + 'bass/bdrum_ff_1.wav'],
    'soft': [D1 + 'bass/bdrum_mp_1.wav', D1 + 'bass/bdrum_mp_2.wav'],
    'taiko': [D1 + 'other/ethnic/giant/mallet/EthnicLargeMallet_hit_ff_1.wav', D1 + 'other/ethnic/giant/mallet/EthnicLargeMallet_hit_ff_2.wav',
              D1 + 'other/ethnic/giant/mallet/EthnicLargeMallet_hit_f_1.wav'],
    'tom': [D1 + f'tenor/tenor_lower/tenor_ff_{i}.wav' for i in (1, 2, 3)],
    'stick': [D1 + f'other/ethnic/giant/sticks/EthnicLargeSticks_hit_f_{i}.wav' for i in (1, 2)],
    'anvil': [MT + 'various/brake_fff.wav', MT + 'various/brake_fff_2.wav'],
    'crash': [S + 'Percussion/piatti.wav'], 'cymswell': [S + 'Percussion/cymbal_roll-a-mf.wav'],
    'gong': [MT + 'Gong/gong_hit_ff.wav'], 'gongsoft': [MT + 'Gong/gong_hit_mp.wav'], 'tam': [S + 'Percussion/tamtam-a.wav'],
    'scrape': [MT + 'Gong/gong_scrape_1.wav', MT + 'Gong/gong_scrape_2.wav'],
}


def drum(T, kind, beat, db=0, st=0, bus='drums', **k):
    f = KIT[kind]; i = T.rr.get(kind, 0); T.rr[kind] = i + 1
    T.shot(bus, f[i % len(f)], max(0, T.at(beat) + (T.rng.normal(0, .004) if beat else 0)), db + T.rng.normal(0, .5), st, **k)


def drums(T, kind, steps, div, bar, db=0, st=0, meter=4, bus='drums', acc=5):
    for i, ch in enumerate(steps.replace(' ', '')):
        if ch != '.': drum(T, kind, (bar - 1) * meter + i / div, db + {'X': 0, 'x': -acc, 'o': -2 * acc}[ch], st, bus)


def timp(T, beat, m, db=0, bus='timp', inst='timp'):
    while m < 38: m += 12
    while m > 55: m -= 12
    T.hit(bus, inst, max(0, T.at(beat) + (T.rng.normal(0, .004) if beat else 0)), m, db, dur=2.2, rel=1.2)


def troll(T, b0, b1, m, db0, db1, bus='timp'):
    """kettledrum roll out of single strokes, so the pitch stays true"""
    t = b0; k = 0
    while t < b1 - .02:
        u = (t - b0) / (b1 - b0)
        timp(T, t, m, db0 + (db1 - db0) * u + (-1) ** k * .7, bus, 'timp_p' if db0 + (db1 - db0) * u < -7 else 'timp')
        t += (.078 + T.rng.normal(0, .004)) / T.spb; k += 1


def arp(T, H, lo, hi, idx, div, meter, inst='harp', bus='harp', db=0, up=0):
    """broken chord over the written voicing"""
    for b in range((lo - 1) * meter * div, hi * meter * div):
        k = idx[b % len(idx)]
        if k is None: continue
        c = chord_at(H, b / div); n = sorted(set(c[:4])); m = n[k % len(n)] + 12 * (k // len(n)) + up if k >= 0 else c[4] + 12
        T.hit(bus, inst, T.at(b / div) + abs(T.rng.normal(0, .009)) * (b > 0), m, db + T.rng.normal(0, 1) + (1.5 if b % (div * meter) == 0 else 0))


# ---------------------------------------------------------------- MIX
def peq(x, f, g, q=.8):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / 2 / q; c = np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return signal.lfilter(b / a[0], a / a[0], x, axis=0).astype('f4')


def shelf(x, f, g):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / 2 * 1.414; k = 2 * np.sqrt(A) * al
    b = np.array([A * ((A + 1) + (A - 1) * c + k), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - k)])
    a = np.array([(A + 1) - (A - 1) * c + k, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - k])
    return signal.lfilter(b / a[0], a / a[0], x, axis=0).astype('f4')


def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype('f4')
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, fs=SR, output='sos'), x, axis=0).astype('f4')


def hall():
    """stone nave: sparse early reflections, then noise whose highs die first"""
    r = np.random.default_rng(11); n = int(4.2 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for f0, f1, rt, g in [(60, 250, 2.9, .8), (250, 700, 2.9, 1), (700, 1800, 2.6, 1), (1800, 4000, 1.9, .8), (4000, 8000, 1.15, .55), (8000, 15000, .65, .3)]:
        x = signal.sosfilt(signal.butter(2, (f0, f1), 'band', fs=SR, output='sos'), r.normal(size=(n, 2)), axis=0)
        ir += g * x / np.sqrt(f1 - f0) * (10 ** (-3 * t / rt))[:, None]
    ir *= np.clip((t - .035) / .06, 0, 1)[:, None] ** 1.2
    ir /= np.sqrt((ir ** 2).sum(0))
    er = np.zeros((n, 2))
    for ch in (0, 1):
        for k in range(16):
            tt = .014 + .085 * ((k + r.uniform(0, .9)) / 16) ** 1.15
            er[int(tt * SR), ch] = r.choice([-1, 1]) * np.exp(-tt * 16)
    er = lp(er, 6500, 1); er /= np.sqrt((er ** 2).sum(0))
    return (ir * .92 + er * .5).astype('f4')


# pan, width, high-pass, wet, [(freq, gain, q)], dark cut-off used at low dynamics
MIX = {
    'solo':  (-.12, .45, 170, .34, [(320, -1.5, .9), (2600, 2, .7), (6500, -2, .9)], None),
    'vln':   (-.42, .8, 170, .5, [(400, -1.5, .8), (3200, -1.5, .8)], 2600),
    'vla':   (.16, .8, 110, .5, [(330, -2, .8)], 2200),
    'vc':    (.36, .8, 55, .42, [(240, -2, .9)], 1800),
    'cb':    (.42, .6, 32, .3, [(180, -1.5, .9)], 1200),
    'trem':  (.0, 1.1, 90, .5, [(300, -2, .8)], 2400),
    'spic':  (.05, 1., 60, .17, [(300, -1.5, .9), (2800, 1.5, .8)], None),
    'spichi': (-.3, .9, 170, .24, [(2800, 1, .8)], None),
    'choir': (.0, 1.25, 95, .72, [(300, -2, .8), (1100, 1.2, .9), (2900, 1.5, .8)], 1700),
    'chant': (.0, .9, 80, .7, [(260, -2, .8), (1000, 1.5, .8)], 1500),
    'shout': (.0, 1.2, 95, .42, [(300, -2, .8), (1200, 2.5, .8), (3000, 3, .8)], None),
    'horn':  (-.34, .7, 70, .62, [(280, -1.5, .8)], 1500),
    'tbn':   (.34, .7, 50, .5, [(260, -2, .8), (2200, 1.5, .8)], 1600),
    'timp':  (.08, .7, 40, .24, [(230, -2, .8)], None),
    'drums': (.0, .9, 42, .2, [(260, -3, .7), (3500, 1.5, .8)], None),
    'metal': (.15, 1.1, 60, .5, [], None),
    'org':   (.0, 1.1, 30, .45, [(260, -1.5, .8)], 2200),
    'harp':  (-.4, .7, 60, .5, [(300, -1.5, .8)], None),
    'bell':  (.3, .8, 150, .75, [], None),
}
AIR = dict(spic=6, spichi=4, drums=5, timp=5, shout=3, choir=1.5, chant=2.5, vln=2, vla=2, vc=3, cb=3, tbn=4, horn=4, harp=3, org=2, bell=2)     # the far-miked samples are dull
PADS = ('vln', 'vla', 'vc', 'trem', 'choir', 'horn', 'org', 'harp', 'chant')


def curve(T, pts):
    """[(bar, dB), ...] -> gain in dB per sample"""
    b = [T.bar(p[0]) for p in pts]; g = [p[1] for p in pts]
    c = np.interp(np.arange(0, T.n, 441) / SR, b, g); c = gaussian_filter1d(c, 12, mode='nearest')
    return np.interp(np.arange(T.n), np.arange(len(c)) * 441, c).astype('f4')


def mix(T, dyn, level):
    """dyn: bus -> automation; level: bus -> dB. Returns the wet stereo mix and per-bus stems"""
    ir = _X.setdefault('IR', hall()); out = np.zeros((T.n, 2), 'f4'); stems = {}
    duck = 0
    if 'solo' in T.bus:
        e = np.sqrt(signal.sosfiltfilt(signal.butter(1, 1.2, fs=SR / 441, output='sos'), env(T.bus['solo']) ** 2).clip(0))
        e = np.interp(np.arange(T.n), np.arange(len(e)) * 441, e / (np.percentile(e[e > e.max() * .05], 60) + 1e-9)).clip(0, 1).astype('f4')
        duck = 1 - .3 * e                                   # accompaniment steps back ~3 dB under the soloist
    for b, x in T.bus.items():
        pan, width, cut, wet, eq, dark = MIX[b]
        x = hp(x, cut)
        for q in eq: x = peq(x, *q)
        if b in AIR: x = shelf(x, 2500, AIR[b])
        if b in ('drums', 'timp', 'spic', 'shout'):          # tape-like rounding of the peaks: smaller crest, more overtones for phone speakers
            p = np.abs(x).max() * .5; x = np.tanh(x / p) * p
        g = curve(T, dyn.get(b, [(1, 0)]))
        if dark:
            br = np.clip((g + 16) / 16, .08, 1)[:, None]; x = lp(x, dark, 1) * (1 - br) + x * br
        x = x * (10 ** ((g + level.get(b, 0)) / 20))[:, None]
        if b in PADS and 'solo' in T.bus: x = x * duck[:, None]
        m, s = x.mean(1), (x[:, 0] - x[:, 1]) / 2 * width
        a = (pan + 1) * np.pi / 4; L, R = np.cos(a) * 1.414, np.sin(a) * 1.414
        x = np.stack([(m + s) * L, (m - s) * R], 1).astype('f4')
        w = signal.fftconvolve(x, ir, axes=0)[:T.n].astype('f4')
        x = x * (1 - .25 * wet) + w * wet * 1.15
        stems[b] = x; out += x
    return out, stems


def lufs(x):
    p = os.path.join(CACHE, f'_{os.getpid()}.wav'); sf.write(p, x, SR, subtype='FLOAT')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(p); r = r[r.rindex('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', r)[1])
    return g('I'), g('LRA'), g('Peak')


def limit(x, ceil):
    """look-ahead limiter on a 4x-oversampled peak reading"""
    pk = np.zeros(len(x), 'f4')
    for ch in (0, 1):
        o = np.abs(signal.resample_poly(x[:, ch], 4, 1)); pk = np.maximum(pk, o[:4 * len(x)].reshape(-1, 4).max(1))
    g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); w = int(.006 * SR)
    g = minimum_filter1d(g, 2 * w + 1); k = np.hanning(2 * w + 1); g = np.convolve(np.pad(g, w, mode='edge'), k / k.sum(), 'valid')
    rel = np.exp(-1 / (.12 * SR)); r = signal.lfilter([1 - rel], [1, -rel], g[::1] - 1) + 1
    return x * np.minimum(g, r)[:, None].astype('f4'), float(20 * np.log10(g.min()))


def master(T, x, target, ceil):
    x = hp(x, 27); x = peq(x, 270, -1, .6); x = shelf(x, 5000, 2)
    if T.name.endswith('_fight'): x = peq(shelf(x, 2200, 3.5), 85, -2, .7)             # must cut through on a phone
    if T.name == 'boss': x = shelf(x, 2500, 1.5)
    for _ in range(3):
        i, lra, pk = lufs(x); x = x * 10 ** ((target - i) / 20)
        y, gr = limit(x, 10 ** (ceil / 20))
        if abs(lufs(y)[0] - target) < .15: break
        x = y if gr > -1.5 else x * 10 ** ((target - lufs(y)[0]) / 40)
    k = int(1.2 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
    return y, gr


def deliver(T, y, br='120k'):
    w = os.path.join(CACHE, T.name + '.wav'); sf.write(w, y, SR, subtype='FLOAT')
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, T.name + '.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', br, '-joint_stereo', '1', '-write_xing', '1', p], check=True)
    j = os.path.join(OUT, 'music.json'); J = json.load(open(j)) if os.path.exists(j) else {}
    J[T.name] = {'file': T.name + '.mp3', 'loop': round(T.loop, 6), 'gain': 1}
    json.dump({k: J[k] for k in ORDER if k in J}, open(j, 'w'), indent=1)


ORDER = ['title', 'grave', 'grave_fight', 'crypt', 'crypt_fight', 'abyss', 'abyss_fight', 'boss']


# ================================================================ SCORE
STR = dict(vln=[('vln', -2), ('vln_v', -3)], vla=[('vla', -2), ('vla_v', -3)], vc=[('vc', -2), ('vc_v', -3)], cb=[('cb', 0)])


def strings(T, H, m, S_=(1, 999), low=(1, 999), db=0, up=0, atk=.35, rel=.6):
    """the written four voices on the desks: S+A violins, T violas, B cellos, bass basses"""
    for v, sec in ((0, 'vln'), (1, 'vln'), (2, 'vla'), (3, 'vc')):
        rng = S_ if v < 3 else low
        n = [(a, b, c if (sec != 'vln' or c >= 55) else c + 12, f) for a, b, c, f in voices(H, v, *rng, m, maxlen=3 * m)]
        section(T, n, STR[sec], sec, db + (up if v == 0 else 0), atk, rel)
    section(T, voices(H, 4, *low, m, maxlen=2 * m), STR['cb'], 'cb', db, atk, rel)


def satb(T, H, m, lo, hi, db=0, vs=(0, 1, 2, 3), atk=.32, rel=.75):
    for v in vs: choir(T, voices(H, v, lo, hi, m, maxlen=3 * m), db - (1 if v in (1, 2) else 0), atk=atk, rel=rel)


# ------------------------------------------------ TITLE, D minor, 58
def title():
    T = Track('title', 58, 4, 18, 5); m = 4
    H = harmony("""A4 D4 A3 D3 D2 | A4 D4 F3 D3 D2 ; Bb4 Eb4 G3 Eb3 D2
      | F4 D4 A3 D3 D2 | F4 D4 Bb3 D3 Bb1 | G4 D4 Bb3 G2 G1 | E4 D4 A3 A2 A1 ; E4 C#4 A3 A2 A1
      | F4 D4 A3 D3 D2 | G4 Eb4 Bb3 Eb3 Eb2 | G4 D4 Bb3 E3 E2 | G4 E4 A3 C#3 A1 ; G4 E4 C#4 A2 A1
      | D5 A4 F4 D3 D2 | E5 A4 E4 C3 C2 | F5 Bb4 D4 Bb2 Bb1 | F5 A4 C4 A2 A1 | G5 Bb4 D4 G2 G1
      | F5 A4 D4 A2 F2 ; Eb5 Bb4 G3 Eb3 Eb2 | D5 Bb4 G3 E3 E2 ; C#5 A4 G3 E3 A1 | D5 A4 F3 D3 D2""")
    V1 = line("""D4/1.5 Eb4/.5 D4/1 A4/1 | A4/1 Bb4/1.5 A4/.5 F4/1 | 'G4/1.5 A4/.5 Bb4/1 D5/1 | D5/1.5 C#5/1.5 r/.25 'A4/.75
      | 'D5/1.5 Eb5/.5 D5/1 A5/1 | Bb5/1.5 A5/.5 G5/1 Eb5/1 | 'G5/1.5 F5/.5 E5/1 D5/1 | C#5/1.5 Bb4/.5 A4/1.5 r/.5
      | 'A5/1.5 Bb5/.5 A5/1 D6/1 | C6/1.5 A5/.5 E5/1 A5/1 | 'Bb5/1.5 A5/.5 F5/1 D5/1 | 'C5/1 F5/1 A5/1.5 G5/.5
      | 'G5/1 Bb5/1.5 A5/.5 G5/1 | F5/1 D5/1 'Eb5/1.5 D5/.5 | Bb4/1 D5/1 C#5/1.5 E5/.5 | D5/3 r/1""", 3)
    solo(T, V1)
    satb(T, H, m, 1, 18)
    strings(T, H, m, S_=(1, 18), db=0)
    arp(T, H, 3, 17, [-1, 1, 2, 3, 4, 3, 2, 1], 2, m)
    # cellos answer with the motif in long notes under the climax
    section(T, line("A3/3 Bb3/1 | A3/2 E4/2 | D4/3 F4/1 | C4/2 A3/2 | Bb3/3 D4/1 | A3/2 G3/2 | E3/2 C#3/2 | D3/4", 11), [('hn_p', 0)], 'horn', 0, .22, .5)
    troll(T, 38.5, 40, 50, -17, -4); timp(T, 40, 38, -1); timp(T, 56, 43, -7); timp(T, 68, 38, -9)
    drum(T, 'cymswell', 36.2, -11, bus='metal', dur=T.at(3.8), fade=1.5, rel=1.5)
    drum(T, 'gong', 40, -7, bus='metal'); drum(T, 'gongsoft', 0, -9, -3, bus='metal')
    drum(T, 'soft', 40, -3)
    for b, n in ((0, 62), (24, 62), (68, 62)): T.hit('bell', 'bell', T.at(b), n, 0)
    dyn = dict(choir=[(1, -5), (2.5, -2), (3.2, -9), (6, -8), (7, -6), (9.5, -4), (10.8, -1), (11, 0), (13, 1), (15, 1.5), (16, 0), (17, -2), (18, -4), (19, -5)],
               solo=[(3, -2), (6, -1), (7, 0), (8, 1), (10, -1), (11, 2), (13, 2), (15, 2), (16, 0), (18, -2), (19, -6)],
               vln=[(1, -9), (3, -9), (9, -6), (11, -1), (15, 0), (17, -4), (18, -6), (19, -7)],
               harp=[(1, -4), (3, -4), (10, -2), (11, 0), (16, 0), (18, -5)])
    for k in ('vla', 'vc', 'cb'): dyn[k] = [(1, -5), (3, -6), (8, -4), (10.5, -2), (11, 0), (15, 1), (17, -2), (19, -5)]
    return T, dyn, dict(solo=10, choir=1.5, vln=0, vla=0, vc=3, cb=4, horn=-1, harp=-5, bell=-14, timp=2, drums=4, metal=3), -16, -1.5


# ------------------------------------------------ GRAVEYARD, G minor, 63, in three
GRAVE = """G4 D4 Bb3 G2 G1 | G4 Eb4 Bb3 G2 G1 | G4 Eb4 C4 G2 G1 | F#4 D4 A3 D3 F#1
  | D4 Bb3 G3 G2 G1 | D4 Bb3 F3 G2 G1 | Eb4 Bb3 G3 Eb3 Eb2 | Eb4 C4 A3 Eb3 C2 | D4 Bb3 G3 D3 Bb1 | Eb4 C4 Ab3 Eb3 Ab1 | D4 C4 G3 D3 D2 | D4 A3 F#3 D3 D2
  | G4 Eb4 Bb3 Eb3 Eb2 | F4 D4 Bb3 D3 D2 | G4 Eb4 C4 C3 C2 | G4 D4 B3 G2 B1 | G4 Eb4 C4 C3 C2 | A4 Eb4 C4 F3 F2 | Bb4 F4 D4 Bb2 Bb1 | A4 F#4 D4 A2 F#1
  | Bb4 G4 D4 G2 G1 | Bb4 G4 Eb4 G2 Eb2 | C5 Ab4 Eb4 Ab2 Ab1 | A4 F#4 D4 A2 D2 | G4 D4 Bb3 G2 G1 | G4 Eb4 C4 G2 G1 | 2 Eb4 C4 Ab3 Ab2 Ab1 ; 1 D4 C4 F#3 A2 D2 | D4 Bb3 G3 G2 G1"""


def grave():
    T = Track('grave', 63, 3, 28); m = 3; H = harmony(GRAVE, m)
    solo(T, line("""G4/1.5 Ab4/.5 G4/1 | D5/2 C5/.5 Bb4/.5 | 'Bb4/1 G4/1 Eb5/1 | Eb5/1.5 D5/.5 C5/1 | 'D5/2 Bb4/1 | C5/1.5 Bb4/.5 Ab4/1 | G4/2 A4/1 | F#4/2 r/1
      | 'Eb5/1.5 F5/.5 G5/1 | F5/2 D5/1 | 'Eb5/1 D5/.5 C5/.5 G5/1 | F5/1.5 D5/.5 B4/1 | 'C5/1 Eb5/1 G5/1 | A5/1.5 G5/.5 F5/1 | Bb5/2 F5/1 | A5/1 F#5/1 D5/1
      | 'G5/1.5 Ab5/.5 G5/1 | Bb5/1.5 G5/.5 Eb5/1 | 'C5/1 Eb5/1 Ab5/1 | G5/.5 F#5/1.5 D5/1 | 'G5/1 D5/1 Bb4/1 | C5/1.5 Bb4/.5 G4/1 | Ab4/1.5 G4/.5 F#4/1 | G4/2 r/1""", 5, 3))
    strings(T, H, m, atk=.5, rel=.8)
    # a thin mist of tremolo over the open graves
    section(T, voices(H, 0, 1, 4, m) + voices(H, 0, 11, 12, m) + voices(H, 0, 25, 28, m), [('vln_t', -3)], 'trem', 0, .8, .9)
    satb(T, H, m, 1, 4); satb(T, H, m, 13, 24); satb(T, H, m, 25, 28, -1, vs=(1, 2, 3))
    arp(T, H, 5, 28, [-1, None, 1, 2, 3, 2], 2, m)
    for b, n in ((0, 67), (36, 67), (60, 67), (81, 62)): T.hit('bell', 'bell', T.at(b), n, -1)
    timp(T, 35, 50, -13, inst='timp_p'); timp(T, 36, 51, -9); timp(T, 60, 43, -8); timp(T, 0, 43, -11)
    dyn = dict(choir=[(1, -8), (2.5, -4), (4.8, -8), (5, -12), (12.5, -8), (14, -4), (18, -1), (19, 0), (21, -1), (23, 0), (24.5, -3), (26, -6), (29, -7)],
               solo=[(5, -2), (9, 0), (12, -2), (13, 0), (18, 2), (20, 1), (21, 2), (24, 1), (26, -1), (29, -5)],
               vln=[(1, -7), (5, -9), (12, -8), (18, -3), (23, -2), (25, -7), (29, -8)], harp=[(1, 0), (5, -3), (13, 0), (24, 0), (28, -5)])
    for k in ('vla', 'vc', 'cb'): dyn[k] = [(1, -5), (5, -4), (12, -5), (18, -1), (23, 0), (25, -3), (29, -5)]
    return T, dyn, dict(solo=8.5, choir=1.5, vln=.5, vla=1, vc=3, cb=3.5, trem=-9, harp=-5, bell=-15, timp=2), -16.5, -4.4


def grave_fight():
    T = Track('grave_fight', 63, 3, 28); m = 3; H = harmony(GRAVE, m)
    low = ['X.xx x.xx X.xx X.xx X.xx xxxx'.replace(' ', ''), 'X.xx x.xx X.xx x.xx X.X. X.xx'.replace(' ', '')]      # eighths of the double tempo, split in two
    def bassline(i, b):
        c = chord_at(H, b); r = c[4]; r += 12 * (r < 36); k = i % 24
        return r + (12 if k in (6, 14) else 7 if k in (11, 19) and (c[0] - r) % 12 not in (6,) and any((x - r) % 12 == 7 for x in c) else 0)
    def broken(i, b):
        c = sorted(set(chord_at(H, b)[:3])); return c[[0, 1, 2, 1, 0, 2, 1, 2, 0, 1, 2, 1][i // 2 % 12] % len(c)]
    for b in range(1, 29):
        end = b in (4, 12, 20, 28)
        spic(T, 'vc_s', 'spic', low[b % 2], 8, b, bassline, 0, m); spic(T, 'cb_s', 'spic', 'X.......X...x...X...x...', 8, b, lambda i, t: chord_at(H, t)[4], -1, m)
        spic(T, 'vla_s', 'spic', 'X.x.x.X.x.x.X.x.x.X.x.x.', 8, b, broken, -3, m)
        if b >= 13 and b <= 24: spic(T, 'vln_s', 'spichi', 'X.x.x.x.X.x.x.x.X.x.x.x.', 8, b, broken, -3, m, double=12)
        drums(T, 'boom', 'X.....x.....' if not end else 'X.....x.X.x.', 4, b, 0, 0, m)
        drums(T, 'taiko', '..x.x...x.xx' if b % 2 else '..x.x.X.x.X.', 4, b, -3, -2, m)
        if end: drums(T, 'tom', '......xxXxXX', 4, b, -4, -3, m)
        r = chord_at(H, (b - 1) * m)[4]; timp(T, (b - 1) * m, r, 0); timp(T, (b - 1) * m + 2.5, r, -6)
        if end: troll(T, b * m - 1.5, b * m, chord_at(H, b * m - .5)[4], -10, -2)
        c = chord_at(H, (b - 1) * m)
        if b % 2: shout(T, (b - 1) * m, c[:4], 0); shout(T, (b - 1) * m + 1.5, c[:4], -3)
        else: shout(T, (b - 1) * m + 2, chord_at(H, (b - 1) * m + 2)[:4], -2, .28)
        if b in (1, 13, 21): drum(T, 'crash', (b - 1) * m, -9, bus='metal')
    satb(T, H, m, 13, 24, 0, vs=(0, 1), atk=.12)
    # horns: the motif, then roots and thirds leaning on the harmony
    hn = line("G3/1.5 Ab3/.5 G3/1 | D4/3 | Eb4/2 Bb3/1 | C4/2 A3/1 | Bb3/1.5 A3/.5 G3/1 | Ab3/2 C4/1 | D4/3 | D4/2 r/1 | 'Eb4/1.5 F4/.5 G4/1 | F4/2 D4/1 | Eb4/2 C4/1 | D4/2 B3/1 | 'C4/1.5 D4/.5 Eb4/1 | F4/2 C4/1 | D4/2 F4/1 | F#4/2 r/1 | 'G4/1.5 Ab4/.5 G4/1 | G4/2 Eb4/1 | C4/2 Eb4/1 | D4/2 r/1", 5, 3)
    section(T, hn, [('hn_f', 0)], 'horn', 0, .07, .3, .02)
    section(T, [n for n in voices(H, 3, 13, 24, m, tie=False)], [('tbn', 0)], 'tbn', 0, .07, .3, .02)
    dyn = dict(horn=[(1, -3), (13, 0), (24, 0)], choir=[(13, -6), (18, -1), (24, 0), (25, -4)])
    return T, dyn, dict(spic=6, spichi=5, drums=14, timp=4, shout=1.5, choir=-5, horn=-1, tbn=-2, metal=6), -16.5, -6.2


# ------------------------------------------------ CRYPT, E phrygian, 52
CRYPT = """G3 E3 B2 E2 E1 | A3 F3 C3 E2 E1 | G3 E3 B2 E2 E1 | G3 E3 C3 E2 E1 | A3 F3 D3 F2 F1 ; A3 F3 C3 F2 F1 | G3 E3 B2 E2 E1
  | A3 E3 C3 A2 A1 | A3 F3 C3 A2 A1 | A3 F3 D3 F2 F1 | A3 E3 B2 E2 E1 ; G#3 E3 B2 E2 E1
  | C4 E3 C3 A2 A1 | C4 A3 F3 F2 F1 | C4 G3 E3 G2 G1 | A3 F3 D3 F2 F1 | B3 G3 E3 E2 E1 | C4 A3 F3 E2 E1 | A3 F3 D3 F2 F1 | B3 E3 B2 E2 E1"""


def organ(T, H, lo, hi, m, db=0, stops=(('orgst', 0), ('org8', -5)), ped=0):
    for v in (0, 1, 2, 3):
        for b, d, n, f in voices(H, v, lo, hi, m, maxlen=4 * m):
            for s, g in stops: T.tone('org', s, T.at(b), T.at(d), n, db + g - 3, atk=.05, rel=.22, cents=T.rng.normal(0, 1.5))
    for b, d, n, f in voices(H, 4, lo, hi, m, maxlen=4 * m): T.tone('org', 'org16', T.at(b), T.at(d), n, db + ped, atk=.09, rel=.3)


def crypt():
    T = Track('crypt', 52, 4, 18); m = 4; H = harmony(CRYPT)
    organ(T, H, 1, 18, m)
    chant = line("""E3/1.5 F3/.5 E3/1 B3/1 | C4/1.5 B3/.5 G3/2 | 'A3/1.5 G3/.5 F3/1 G3/1 | E3/3 r/1
      | A3/1.5 B3/.5 C4/1 E4/1 | F4/1.5 E4/.5 C4/1 A3/1 | 'D4/1 C4/.5 B3/.5 A3/1 F3/1 | E3/3.5 r/.5""", 3)
    choir(T, chant, 0, 'chant', .16, .45, 'choir:m')
    def under(b, n):                                        # organum: the fourth below, or the nearest chord tone where it would grate
        c = {x % 12 for x in chord_at(H, b)}
        return n - next((k for k in (5, 4, 7, 3) if (n - k) % 12 in c), 5)
    choir(T, [(b, d, under(b, n), f) for b, d, n, f in chant], -2.5, 'chant', .16, .45, 'choir:m')
    satb(T, H, m, 1, 2, -2, vs=(0, 1, 2)); satb(T, H, m, 11, 18, 0, vs=(0, 1, 2, 3))
    choir(T, line("E5/4 | F5/4 | E5/4 | D5/4 | B4/4 | C5/4 | A4/4 | B4/4", 11), -4, atk=.8, rel=1)
    solo(T, line("""E4/1.5 F4/.5 E4/1 C5/1 | C5/1 A4/1.5 G4/.5 F4/1 | 'G4/1.5 A4/.5 G4/1 E5/1 | F5/1 E5/.5 D5/.5 A4/2
      | 'B4/1.5 C5/.5 B4/1 G4/1 | A4/1.5 G4/.5 F4/2 | 'F4/1 D4/1.5 E4/.5 F4/1 | E4/3 r/1""", 11))
    arp(T, H, 1, 18, [0, 2, 1, 3, 2, 4, 3, 2], 2, m, up=12)
    section(T, voices(H, 3, 7, 18, m), STR['vc'], 'vc', 0, .5, .8); section(T, voices(H, 4, 1, 18, m, maxlen=8), STR['cb'], 'cb', 0, .5, .8)
    section(T, voices(H, 2, 11, 18, m), STR['vla'], 'vla', 0, .6, .8)
    for b, n in ((0, 64), (8, 64), (20, 64), (36, 64), (40, 69), (56, 64), (68, 64)): T.hit('bell', 'bell', T.at(b), n, 0)
    for b in (8, 24, 40): drum(T, 'soft', b, -4)
    drum(T, 'scrape', 4, -14, bus='metal'); drum(T, 'gongsoft', 40, -10, -4, bus='metal')
    dyn = dict(chant=[(3, -3), (5, -1), (7, 0), (8.5, 1), (10, -2)], choir=[(1, -8), (2.5, -6), (3, -9), (11, -6), (13, -3), (14.5, -2), (16, -5), (18, -8), (19, -9)],
               solo=[(11, -1), (13, 1), (14, 2), (16, 0), (19, -4)], org=[(1, -4), (3, -5), (7, -3), (9, -1), (10.5, -2), (11, -6), (14, -5), (18, -4), (19, -4)],
               harp=[(1, 0), (10, 0), (11, -3), (18, -2)])
    return T, dyn, dict(org=2, chant=2.5, choir=1, solo=9, harp=-3, vc=-1, vla=-3, cb=-1, bell=-7, drums=2, metal=2), -16.5, -4.4


def crypt_fight():
    T = Track('crypt_fight', 52, 4, 18); m = 4; H = harmony(CRYPT)
    def ost(i, b):
        c = chord_at(H, b); r = c[4] + 12 * (c[4] < 36); k = i % 32
        return r + (1 if r % 12 == 4 and k in (12, 28) and c[1] % 12 == 4 else 12 if k in (6, 22) else 0)       # the phrygian step
    def up3(i, b):
        c = sorted(set(chord_at(H, b)[:3])); return c[[2, 1, 0, 1, 2, 0, 1, 2][i // 2 % 8] % len(c)] + 12
    for b in range(1, 19):
        end = b in (6, 10, 18)
        spic(T, 'vc_s', 'spic', 'X.xx X.xx X.xx x.x. X.xx X.xx X.xx X.x.', 8, b, ost, 0)
        spic(T, 'cb_s', 'spic', 'X...x...X...x...X...x...X...x...', 8, b, lambda i, t: chord_at(H, t)[4], -2)
        spic(T, 'vla_s', 'spic', 'X.x.x.X.x.x.X.x.X.x.x.X.x.x.X.x.', 8, b, up3, -4)
        if b >= 11: spic(T, 'vln_s', 'spichi', 'X.xxx.xxX.xxx.xxX.xxx.xxX.xxx.xx', 8, b, up3, -5, double=12)
        drums(T, 'boom', 'X...x.x.X...x...' if not end else 'X...x.x.X.x.X.X.', 4, b)
        drums(T, 'taiko', '..x...X...x...x.' if b % 2 else '..x...X...x.x.xx', 4, b, -2, -4)
        drums(T, 'anvil', '....X.......X...', 4, b, -13, -5, bus='metal')
        if end: drums(T, 'tom', '........x.x.XxXX', 4, b, -4, -4)
        r = chord_at(H, (b - 1) * m)[4]; timp(T, (b - 1) * m, r, 0); timp(T, (b - 1) * m + 1.5, r, -5); timp(T, (b - 1) * m + 2, r, -2)
        if end: troll(T, b * m - 2, b * m, chord_at(H, b * m - .5)[4], -10, -2)
        c = chord_at(H, (b - 1) * m); c2 = chord_at(H, (b - 1) * m + 2)
        up = [c[0] + 12, c[1] + 12] if b % 2 == 0 or b > 10 else []
        shout(T, (b - 1) * m, c[:3] + up, 0); shout(T, (b - 1) * m + 1.5, c[:3], -3)
        if b % 2 == 0: shout(T, (b - 1) * m + 2.5, c2[:3], -3); shout(T, (b - 1) * m + 3, c2[:3] + up, -1, .3)
        for v in range(4):                                  # organ stabs
            for q, g in ((0, 0), (1.5, -3)): T.tone('org', 'org4', T.at((b - 1) * m + q), .22, c[v] + 12, g - 4, atk=.01, rel=.15); T.tone('org', 'org8', T.at((b - 1) * m + q), .22, c[v], g, atk=.01, rel=.15)
        if b in (1, 7, 11): drum(T, 'crash', (b - 1) * m, -10, bus='metal')
    tb = line("""E3/1.5 F3/.5 E3/1 B2/1 | A2/3 r/1 | E3/1.5 F3/.5 E3/1 B2/1 | C3/3 r/1 | 'D3/2 C3/2 | E3/3 r/1 | 'E3/1.5 D3/.5 C3/1 A2/1 | F3/2 C3/2 | 'D3/1.5 E3/.5 F3/1 D3/1 | E3/3 r/1
      | 'E3/1.5 F3/.5 E3/1 C3/1 | F3/2 A3/2 | 'G3/1.5 A3/.5 G3/1 E3/1 | F3/2 D3/2 | 'E3/1.5 F3/.5 E3/1 B2/1 | F3/2 A3/2 | 'A3/1.5 G3/.5 F3/1 D3/1 | E3/3 r/1""")
    section(T, tb, [('tbn', 0), ('hn_f', -4)], 'tbn', 0, .06, .28, .02)
    dyn = dict(tbn=[(1, -3), (7, -1), (11, 0), (18, 0)])
    return T, dyn, dict(spic=6, spichi=4, drums=14, timp=4, shout=0, tbn=-1, org=-4, metal=5), -16.5, -6.2


# ------------------------------------------------ ABYSS, C octatonic, 66
ABYSS = """G4 C4 G3 C3 C2 | G4 Db4 G3 C3 C2 | G4 Eb4 C4 G2 C2 | Gb4 Eb4 C4 Gb2 C2 | A4 F#4 C#4 C3 C2 | A4 F#4 C4 A2 C2 | Bb4 Gb4 Eb4 Bb2 C2 | A4 E4 C4 A2 C2
  | Ab4 E4 C4 Ab2 B1 | B4 G4 Eb4 G2 B1 | C5 G4 Eb4 C3 C2 | C#5 A4 F#4 C#3 F#1 | Eb5 G4 C4 C3 C2 | F5 Ab4 Db4 Db3 Db2 | Eb5 Ab4 B3 Eb3 Ab1 | E5 G4 B3 E3 E2
  | Eb5 G4 C4 C3 C2 | Eb5 A4 F#4 C3 C2 | G4 Eb4 C4 G2 C2 | Ab4 F4 Db4 C3 C2 | G4 Db4 G3 C3 C2 | G4 C4 G3 C3 C2"""


def abyss():
    T = Track('abyss', 66, 4, 22, 5); m = 4; H = harmony(ABYSS)
    satb(T, H, m, 1, 22, atk=.7, rel=1.1)
    # inner semitones rubbing against the chord, swelling and dying
    choir(T, line("r/2 Ab4/2 | r/2 Ab4/2 | r/4 | r/2 F4/2 | r/4 | r/2 G4/2 | r/2 A4/2 | r/2 Bb4/2 | r/2 G4/2 | r/2 C5/2", 1), -5, atk=1, rel=.9)
    for v, sec, u in ((0, 'vln_t', 12), (1, 'vln_t', 12), (2, 'vla_t', 0), (3, 'vc_t', 0)):
        section(T, [(a, d, n + u, f) for a, d, n, f in voices(H, v, 1, 22, m)], [(sec, 0)], 'trem', -1 if u else 0, .7, .9)
    section(T, voices(H, 4, 1, 22, m, maxlen=8), [('cb', 0), ('cb_t', -5)], 'cb', 0, .5, .9)
    section(T, voices(H, 3, 1, 22, m, maxlen=8), STR['vc'], 'vc', 0, .6, .9)
    solo(T, line("""F#5/1.5 G5/.5 F#5/1 C6/1 | C6/1 A5/1 F#5/2 | r/4 | r/4 | 'E5/1.5 F5/.5 E5/1 Ab5/1 | G5/1.5 Eb5/.5 B4/2 | r/4 | r/4
      | 'G5/1.5 Ab5/.5 G5/1 C6/1 | Db6/1.5 C6/.5 Ab5/1 F5/1 | 'Eb5/1 Ab5/1 B5/1.5 Bb5/.5 | B5/1 G5/1 E5/2 | 'G5/1.5 Ab5/.5 G5/1 Eb5/1 | C5/1 Eb5/1 F#5/2 | G5/3 r/1""", 5))
    br = line("""C3/1.5 Db3/.5 C3/1 Gb3/1 | Gb3/2 r/2 | r/4 | r/4 | 'Eb3/1.5 E3/.5 Eb3/1 Bb3/1 | A3/3 r/1 | r/4 | r/4 | 'C4/1.5 Db4/.5 C4/1 G4/1 | A4/1 F#4/1 C#4/2
      | r/4 | r/4 | r/4 | r/4 | 'C3/1.5 Db3/.5 C3/1 Gb3/1 | Gb3/3 r/1""", 3)
    section(T, br, [('hn_p', 0), ('hn_f', -7)], 'horn', 0, .16, .5, .04)
    section(T, [(b, d, n - 12 * (n > 56), f) for b, d, n, f in br], [('tbn', 0)], 'tbn', 0, .14, .5, .04)
    section(T, voices(H, 4, 9, 12, m) + voices(H, 4, 17, 18, m), [('tuba', 0)], 'tbn', -2, .25, .6)
    for b, k, g, st in ((0, 'gong', -4, -3), (16, 'gongsoft', -6, 0), (32, 'gongsoft', -5, -5), (40, 'gong', 0, 0), (64, 'gongsoft', -3, -2), (76, 'tam', -10, -3)): drum(T, k, b, g, st, 'metal')
    for b in (10, 30, 60): drum(T, 'scrape', b, -13, -4, 'metal', fade=.5)
    drum(T, 'cymswell', 36, -8, bus='metal', dur=T.at(4), fade=2, rel=1.2)
    for b in (0, 8, 16, 24, 32, 40, 44, 64, 72): drum(T, 'soft', b, -2, -2)
    troll(T, 36, 40, 47, -16, -2); timp(T, 40, 48, 0); troll(T, 30, 32, 48, -18, -9); timp(T, 64, 48, -4); troll(T, 84, 87.5, 48, -13, -22)
    dyn = dict(choir=[(1, -12), (2, -4), (2.8, -7), (4, -2), (5, -5), (6, -3), (7, -6), (8.5, -2), (9, -5), (10.8, 0), (11, 2), (12.5, 1), (13, -3), (14.5, 0), (16, -1), (17, -4), (18.5, -1), (19, -5), (20.5, -2), (22, -8), (23, -12)],
               trem=[(1, -10), (2.5, -5), (3, -9), (4.8, -4), (5, -7), (8.8, -3), (9, -8), (10.9, 0), (11, -1), (12.8, -2), (13, -7), (16, -5), (18.8, -3), (19, -8), (20.8, -4), (22, -9), (23, -10)],
               solo=[(5, -1), (9, 0), (13, 1), (15, 2), (17, 1), (19, -1), (20, -4)], horn=[(3, -3), (7, -2), (11, 1), (13, 0), (17, -3), (19, -5)], tbn=[(3, -4), (7, -3), (11, 1), (13, 0), (17, -4), (19, -6)])
    for k in ('vc', 'cb'): dyn[k] = [(1, -4), (5, -4), (10, -1), (11, 0), (13, -3), (19, -4), (23, -5)]
    return T, dyn, dict(choir=0, trem=-2, cb=3, vc=1, solo=8, horn=2, tbn=.5, metal=4, drums=8, timp=5), -16.5, -4.4


def abyss_fight():
    T = Track('abyss_fight', 66, 4, 22, 5); m = 4; H = harmony(ABYSS)
    cells = ['X.xX..X.x.X.xx..X.xX..X.X.x.X.x.', 'X.xX..X.x.X.xx..X.xX..X.XxxxXxXx']
    def ost(i, b):
        c = chord_at(H, b); r = c[4] + 12 * (c[4] < 36); k = i % 32
        if k in (6, 22): return r + 12
        if k in (10, 26): return min((x for x in range(r + 1, r + 12) if x % 12 in {y % 12 for y in c[:4]}), key=lambda x: abs(x - r - 6), default=r)
        return r
    def shard(i, b):
        c = sorted(set(chord_at(H, b)[:3])); return c[[0, 2, 1, 2][i // 2 % 4] % len(c)]
    for b in range(1, 23):
        end = b in (4, 10, 16, 22)
        spic(T, 'vc_s', 'spic', cells[end], 8, b, ost, 0); spic(T, 'cb_s', 'spic', 'X..x..X...x...x.X..x..X...x...x.', 8, b, lambda i, t: chord_at(H, t)[4], -1)
        spic(T, 'vla_s', 'spic', 'x.x.X.x.x.x.X.x.x.x.X.x.x.x.X.xx', 8, b, shard, -3)
        if 9 <= b <= 18: spic(T, 'vln_s', 'spichi', 'X.xxX.xxX.xxX.xxX.xxX.xxX.xxX.xx', 8, b, shard, -4, double=12)
        drums(T, 'boom', 'X..x..X...x.x...' if b % 2 else 'X..x..X...X.X...', 4, b)
        drums(T, 'taiko', '..X..X..x.X..xX.' if not end else '..X..X..X.X.XXXX', 4, b, -2, -3)
        drums(T, 'stick', 'x.xxx.xxx.xxx.xx', 4, b, -13, -2, acc=2)
        if end: drums(T, 'tom', '........X.xxXXXX', 4, b, -4, -5)
        r = chord_at(H, (b - 1) * m)[4]
        for q, g in ((0, 0), (.75, -5), (1.5, -2), (2.5, -5)): timp(T, (b - 1) * m + q, r, g)
        if end: troll(T, b * m - 2, b * m, r, -9, -1)
        c = chord_at(H, (b - 1) * m)
        shout(T, (b - 1) * m, c[:4], 1); shout(T, (b - 1) * m + .75, c[:3], -4)
        if b % 2 == 0: shout(T, (b - 1) * m + 1.5, c[:4], -1); shout(T, (b - 1) * m + 3, c[:4], 0, .35)
        for q, d_, g in ((0, .3, 0), (.75, .16, -3), (1.5, .4, -1)) if b % 2 else ((0, .3, 0), (2.5, .16, -3), (3, .5, -1)):
            for v in (2, 3): T.tone('tbn', 'tbn', T.at((b - 1) * m + q), d_, c[v] - (12 if c[v] > 58 else 0), g, atk=.025, rel=.18)
            T.tone('tbn', 'tuba', T.at((b - 1) * m + q), d_, c[4] + 12 * (c[4] < 29), g - 2, atk=.03, rel=.2)
        if b in (1, 5, 11, 17): drum(T, 'crash', (b - 1) * m, -8, bus='metal'); drum(T, 'gong', (b - 1) * m, -9, -2, 'metal')
    section(T, line("""r/4 | r/4 | C4/1.5 Db4/.5 C4/1 Gb4/1 | Gb4/2 r/2 | 'F#4/1.5 G4/.5 F#4/1 C#4/1 | A3/3 r/1 | 'Eb4/1.5 E4/.5 Eb4/1 Bb3/1 | A3/3 r/1 | 'E4/1.5 F4/.5 E4/1 C4/1 | Eb4/3 r/1
      | 'C4/1.5 Db4/.5 C4/1 G4/1 | A4/1 F#4/1 C#4/2 | 'G4/1.5 Ab4/.5 G4/1 Eb4/1 | F4/2 Ab3/2 | 'Ab3/2 B3/2 | B3/2 G3/2 | 'C4/1.5 Db4/.5 C4/1 Eb4/1 | F#4/3 r/1 | r/4 | 'Ab3/2 Db4/2 | G3/3 r/1 | r/4"""),
            [('hn_f', 0)], 'horn', 0, .06, .3, .02)
    dyn = dict(horn=[(1, -1), (11, 1), (18, 0)])
    return T, dyn, dict(spic=6, spichi=5, drums=14, timp=4, shout=0, horn=-1, tbn=1, metal=5), -16.5, -6.2


# ------------------------------------------------ BOSS, D minor, 132
BOSS = """A4 F4 D4 D3 D2 | A4 F4 D4 D3 D2 | Bb4 G4 Eb4 Eb3 D2 | A4 F4 D4 D3 D2
  | A4 F4 D4 D3 D2 | A4 F4 D4 D3 D2 | Bb4 F4 D4 D3 Bb1 | Bb4 G4 D4 D3 G1 | Bb4 G4 Eb4 Eb3 Eb2 | Bb4 G4 Eb4 Eb3 Eb2 | A4 E4 C#4 E3 A1 | G4 E4 C#4 E3 A1
  | D5 A4 F4 D3 D2 | E5 G4 E4 C3 C2 | F5 Bb4 D4 Bb2 Bb1 | E5 A4 C#4 A2 A1 | D5 Bb4 G4 G2 G1 | D5 A4 F4 A2 F1 | D5 Bb4 G4 E3 E1 | C#5 A4 G4 E3 A1
  | D5 A4 F4 D3 D2 | C5 A4 F4 C3 F1 | D5 Bb4 G4 G2 G1 | D5 Bb4 F4 Bb2 Bb1 | Eb5 Bb4 G4 Bb2 Eb2 | D5 Bb4 G4 D3 D2 | D5 A4 E4 D3 A1 | C#5 A4 E4 G2 A1
  | A4 D4 A3 D3 D2 | Bb4 D4 Bb3 D3 D2 | Bb4 E4 G3 D3 D2 | G4 E4 C#4 E3 D2 | A4 F4 D4 A2 F1 | Bb4 G4 Eb4 Bb2 G1 | Bb4 G4 D4 Bb2 E1 | A4 E4 C#4 A2 A1
  | F5 A4 D4 D3 D2 | F5 Bb4 D4 Bb2 Bb1 | F5 A4 C4 A2 F1 | E5 G4 C4 G2 C2 | D5 Bb4 G4 G2 G1 | D5 A4 F4 A2 F1 | Eb5 Bb4 G4 G2 Eb1 | C#5 A4 E4 A2 A1
  | A4 F4 D4 D3 D2 | Bb4 G4 Eb4 Eb3 D2 | A4 F4 D4 D3 D2 | A4 E4 C#4 G2 A1"""


def boss():
    T = Track('boss', 132, 4, 48); m = 4; H = harmony(BOSS)
    scale = {2, 4, 5, 7, 9, 10, 1}
    def nb(x, up):
        x += up
        while x % 12 not in scale: x += up
        return x
    def ost(i, b):
        c = chord_at(H, b); r = c[4] + 12 * (c[4] < 38); k = i % 16
        return r + 12 if k == 6 else (r + 1 if r % 12 == 2 else nb(r, 1)) if k == 12 else (r + 7 if any((x - r) % 12 == 7 for x in c) else r) if k == 14 else r
    for b in list(range(1, 29)) + list(range(37, 49)):
        spic(T, 'vc_s', 'spic', 'X.xxx.X.x.xxX.x.' if b % 4 else 'X.xxx.X.x.xxXxXx', 4, b, ost, 0)
        spic(T, 'cb_s', 'spic', 'X..x..X...x.X...', 4, b, lambda i, t: chord_at(H, t)[4] + 12 * (chord_at(H, t)[4] < 28), -1)
        spic(T, 'vla_s', 'spic', 'X.xxx.X.x.xxX.x.', 4, b, lambda i, t: ost(i, t) + 12, -4)
        drums(T, 'boom', 'X.....X...x.X...' if b % 4 else 'X.....X...X.X.X.', 4, b)
        drums(T, 'taiko', '..x.x...x.x...xx' if b % 2 else '..x.x.X.x.x.X.xx', 4, b, -3, -3)
        r = chord_at(H, (b - 1) * m)[4]
        for q, g in ((0, 0), (1.5, -3), (3, -2)): timp(T, (b - 1) * m + q, r, g)
        if b % 4 == 0: drums(T, 'tom', '........x.xxXxXX', 4, b, -4, -4); troll(T, b * m - 2, b * m, r, -10, -1)
        if (b - 1) % 8 == 4 or b in (1, 37): drum(T, 'crash', (b - 1) * m, -6, bus='metal')
    drum(T, 'gong', 0, -4, bus='metal'); drum(T, 'gong', 112, -2, -3, 'metal'); drum(T, 'gong', 144, -2, bus='metal')
    # breakdown: only the pulse is left
    for b in range(29, 37):
        drums(T, 'boom', 'X.......x.......' if b < 35 else 'X...x...X.X.X.X.', 4, b, -1); timp(T, (b - 1) * m, chord_at(H, (b - 1) * m)[4], -3)
        if b > 32: spic(T, 'vc_s', 'spic', 'x.oox.oox.oox.oo' if b < 36 else 'x.xxX.xxX.xxXxXx', 4, b, ost, -3)
    troll(T, 136, 144, 45, -20, 0); drum(T, 'cymswell', 137, -4, bus='metal', dur=T.at(7), fade=2.5, rel=.6)
    # --- themes: men and women in octaves
    A = line("""D4/1.5 Eb4/.5 D4/1 A4/1 | A4/1 F4/1 D4/2 | 'Bb4/1.5 A4/.5 F4/1 D4/1 | G4/1 Bb4/1 D5/2 | 'Eb5/1.5 D5/.5 Bb4/1 G4/1 | Bb4/2 G4/2 | 'A4/1.5 Bb4/.5 A4/1 E5/1 | C#5/3 r/1""", 5)
    A2 = line("""D5/1.5 Eb5/.5 D5/1 A5/1 | A5/1 F5/1 C5/2 | 'Bb4/1.5 C5/.5 D5/1 G5/1 | F5/2 D5/2 | 'G5/1.5 F5/.5 Eb5/1 Bb4/1 | D5/2 Bb4/1 G4/1 | 'D5/1.5 E5/.5 D5/2 | C#5/3 r/1""", 21)
    D = line("F5/3 E5/1 | D5/2 F5/2 | 'A5/3 G5/1 | E5/2 C5/2 | 'D5/1 G5/1 Bb5/2 | A5/2 F5/2 | 'G5/2 Bb5/1 G5/1 | E5/2 A5/2", 37)
    dn = lambda L, k=-12: [(b, d, n + k, f) for b, d, n, f in L]
    choir(T, [(b, d, n, f) for b, d, n, f in dn(A)], 1.5, atk=.07, rel=.28, who='choir:m')
    choir(T, A, -1, atk=.07, rel=.28)
    for L, g in ((A2, 0), (D, 1)):
        choir(T, L, g, atk=.07, rel=.3, who='choir:f'); choir(T, dn(L), g, atk=.07, rel=.3, who='choir:m')
    satb(T, H, m, 21, 28, -3, vs=(1, 2, 3), atk=.12); satb(T, H, m, 37, 44, -3, vs=(1, 2, 3), atk=.12)
    satb(T, H, m, 13, 20, -1, vs=(0, 1, 2, 3), atk=.15); satb(T, H, m, 29, 36, 0, atk=.5)
    for b in list(range(1, 5)) + list(range(13, 21)) + list(range(45, 49)):
        c = chord_at(H, (b - 1) * m); shout(T, (b - 1) * m, c[:4], 1); shout(T, (b - 1) * m + 1.5, c[:4], -2)
        if b % 2 == 0: shout(T, (b - 1) * m + 3, c[:4], 0, .24)
    for b in range(5, 13): shout(T, (b - 1) * m, chord_at(H, (b - 1) * m)[:3], -3)
    # --- brass
    section(T, dn(A), [('hn_f', 0)], 'horn', 0, .05, .25, .01); section(T, dn(A2, -12), [('hn_f', 0)], 'horn', 0, .05, .25, .01); section(T, dn(D, -12), [('hn_f', 0)], 'horn', 1, .05, .25, .01)
    for b in list(range(1, 29)) + list(range(37, 49)):
        c = chord_at(H, (b - 1) * m)
        for q, d_, g in (((0, .42, 0), (1.5, .3, -2), (3, .3, -2)) if b < 21 or b > 44 else ((0, 1.35 * T.spb, 0), (1.5, 1.3 * T.spb, -1), (3, .85 * T.spb, -1))):
            for v in (1, 2, 3):
                n = c[v] - 12 * (c[v] > 60); T.tone('tbn', 'tbn', T.at((b - 1) * m + q), d_, n, g, atk=.022, rel=.15)
            T.tone('tbn', 'tuba', T.at((b - 1) * m + q), d_, c[4] + 12 * (c[4] < 29), g - 1, atk=.03, rel=.16)
    # --- strings
    for lo, hi, g in ((5, 12, -3), (21, 28, 0), (37, 44, 1)):
        for v, sec in ((0, 'vln'), (1, 'vln'), (2, 'vla')): section(T, voices(H, v, lo, hi, m), STR[sec], sec, g, .14, .35, .03)
        section(T, voices(H, 3, lo, hi, m), STR['vc'], 'vc', g, .14, .35, .03)
    for v, sec, u in ((0, 'vln_t', 12), (1, 'vln_t', 0), (2, 'vla_t', 0), (3, 'vc_t', 0)):
        section(T, [(a, d, n + u if n + u >= 55 or 'vln' not in sec else n + 12, f) for a, d, n, f in voices(H, v, 29, 36, m)], [(sec, 0)], 'trem', 0, .4, .5)
    section(T, voices(H, 4, 29, 36, m), STR['cb'], 'cb', 0, .4, .5)
    # --- violin: the motif shrunk to sixteenths, anchor - neighbour - anchor - chord tone
    def run(bar, anchors, db=0):
        for k, a in enumerate(anchors.split()):
            x = midi(a); b = (bar - 1) * m + k; c = {y % 12 for y in chord_at(H, b)}
            y = x - 1
            while y % 12 not in c or x - y < 3: y -= 1
            for j, n in enumerate((x, nb(x, 1 if k % 2 == 0 else -1), x, y)):
                T.hit('fiddle', 'solospic', T.at(b + j / 4) + T.rng.normal(0, .003) * (b > 0), n, db + (1.8 if j == 0 else -1.2 if j != 3 else -.4) + T.rng.normal(0, .5), dur=.2, rel=.1)
    for i, a in enumerate(("D5 F5 A5 D6", "C6 G5 E5 G5", "Bb5 F5 D5 F5", "A5 E5 C#5 E5", "G5 Bb5 D6 G6", "F6 D6 A5 F5", "E5 G5 Bb5 D6", "C#6 A5 G5 E5")): run(13 + i, a)
    for i, a in enumerate(("A5 D6 F6 D6", "Bb5 D6 F6 D6", "C6 A5 F5 A5", "G5 C6 E6 C6", "Bb5 D6 G6 D6", "A5 D6 F6 A6", "G6 Eb6 Bb5 G5", "A5 C#6 E6 A6")): run(37 + i, a)
    solo(T, line("""A5/2 D6/2 | F6/2 C6/2 | D6/3 Bb5/1 | F6/2 D6/2 | 'Eb6/3 G6/1 | G6/2 D6/2 | 'E6/1.5 F6/.5 E6/2 | E6/1 C#6/1 A5/1 r/1""", 21), 0)
    solo(T, line("""D5/3 Eb5/1 | D5/2 A5/2 | Bb5/3 A5/1 | G5/2 E5/2 | 'F5/3 G5/1 | Bb5/2 G5/1 Eb5/1 | 'D5/1 E5/1 G5/1 Bb5/1 | A5/1 C#6/1 E6/1.5 r/.5""", 29), 1)
    dyn = dict(choir=[(1, 0), (5, 0), (13, -4), (20.5, -2), (21, 0), (28, 0), (29, -9), (32, -5), (34.5, -3), (36.9, 1), (37, 1), (45, 0)],
               trem=[(29, -8), (33, -5), (36.9, 1)], cb=[(29, -3), (36.9, 2)], solo=[(21, 0), (29, 1), (36, 3)],
               spic=[(1, -1), (5, -2), (13, -1), (20, 0), (28, 0), (32, -4), (37, 0)], drums=[(1, 0), (28.9, 0), (29, -2), (36.5, 0)])
    return T, dyn, dict(choir=1.5, shout=3, spic=7, drums=13.5, timp=5, tbn=1.5, horn=2.5, vln=1, vla=0, vc=0, cb=2, trem=-3, solo=10, fiddle=9, metal=4), -13, -1.3


MIX['fiddle'] = (-.1, .5, 180, .2, [(320, -1.5, .9), (2700, 2.5, .7)], None)

if __name__ == '__main__':
    import time
    for name in (a for a in (sys.argv[3:] or ORDER) if a in ORDER):
        t0 = time.time(); T, dyn, lev, target, ceil = globals()[name]()
        x, stems = mix(T, dyn, lev); y, gr = master(T, x, target, ceil)
        deliver(T, y)
        i, lra, pk = lufs(y)
        if os.environ.get('STEMS'): pickle.dump((T.loop, T.spb * T.meter, T.log, stems, y), open(os.path.join(CACHE, name + '.stems'), 'wb'))
        rms = {k: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9) for k, v in stems.items()}; tot = 20 * np.log10(np.sqrt((x ** 2).mean()))
        print(f"{name:12s} loop {T.loop:.3f}s file {T.n / SR:.2f}s  I {i:.1f} LUFS LRA {lra:.1f} TP {pk:.1f} dB  limiter {gr:.1f} dB  {time.time() - t0:.0f}s\n   " +
              ' '.join(f'{k}:{v - tot:+.0f}' for k, v in sorted(rms.items(), key=lambda q: -q[1])), flush=True)
