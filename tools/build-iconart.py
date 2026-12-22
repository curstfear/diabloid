"""Рисованные иконки: слои с рельефом, материалом и общим светом сверху слева, сцены умений из огня, льда, молний и дыма.
python3 tools/build-iconart.py [имя ...]   без имён собирает атласы assets/ui/icons.webp, icons-sk.webp и таблицу в src/iconart.js;
с именами кладёт контактный лист в $OUT (по умолчанию /tmp/iconart.png). Нужны numpy, scipy, pillow, cairosvg.
Рисунки свои; знаки на камнях и часть силуэтов взяты из контуров game-icons.net (CC BY 3.0, пакет @iconify-json/game-icons).
Координаты всюду 0..128, рисуем в S раз крупнее."""
import io, json, math, os, sys, re
import numpy as np, cairosvg
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = int(os.environ.get('SS', 4)); N = 128 * S
_s = open(ROOT + '/src/icons.js').read(); GL = json.loads(_s[_s.index('{'):_s.rindex('}') + 1])
GL = {k: re.search(r' d="([^"]+)"', v['body'])[1] for k, v in json.load(open(ROOT + '/node_modules/@iconify-json/game-icons/icons.json'))['icons'].items() if ' d="' in v['body']} | GL
Y, X = (np.mgrid[0:N, 0:N].astype(np.float32) + .5) / S
blur = lambda a, s: gaussian_filter(a.astype(np.float32), s * S)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def ramp(v, cols): c = np.array([hexc(q) if isinstance(q, str) else q for q in cols]); x = np.linspace(0, 1, len(c)); return np.stack([np.interp(v, x, c[:, i]) for i in range(3)], -1).astype(np.float32)
def noise(sc, seed=0, oct=4, gain=.55):
    r = np.random.default_rng(seed); o = np.zeros((N, N), np.float32); a = 1; t = 0
    for k in range(oct):
        s = sc / 2 ** k; m = max(4, int(128 / s) + 4); g = r.standard_normal((m, m)).astype(np.float32); o += a * map_coordinates(g, [(Y / s + 1) % (m - 1), (X / s + 1) % (m - 1)], order=3, mode='wrap'); t += a * a; a *= gain
        if s < .5: break
    return o / math.sqrt(t) / .62
# ---------- маски ----------
def P(d, t='', sw=0, cap='round', join='round'):
    """маска контура; t преобразование svg, sw > 0 обводка вместо заливки"""
    ds = [d] if isinstance(d, str) else d; st = f'fill="none" stroke="#fff" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="{join}"' if sw else 'fill="#fff"'
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{N}" height="{N}" viewBox="0 0 128 128"><g transform="{t}">' + ''.join(f'<path d="{q}" {st}/>' for q in ds) + '</g></svg>'
    return np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(s.encode()))).convert('RGBA'))[..., 3].astype(np.float32) / 255
MIR = 'translate(128 0) scale(-1 1)'
def P2(d, t='', **k): return np.maximum(P(d, t, **k), P(d, t + ' ' + MIR, **k))
def G(name, size=128, cx=64, cy=64, rot=0, sx=1): return P(GL[name], f'translate({cx} {cy}) rotate({rot}) scale({size/512*sx} {size/512}) translate(-256 -256)')
def E(cx, cy, rx, ry=None): return sm(1 + .6 / rx, 1 - .6 / rx, np.hypot((X - cx) / rx, (Y - cy) / (ry or rx)))
def dist(m): return distance_transform_edt(m > .5).astype(np.float32) / S
def puff(m, R, h=None): d = np.clip(dist(m) / R, 0, 1); return blur(np.sqrt(1 - (1 - d) ** 2) * (h or R * .8), .35)
def bev(m, w, k=1): return np.minimum(dist(m), w) * k
def dome(cx, cy, r, h=None, ry=None): return np.sqrt(np.clip(1 - ((X - cx) / r) ** 2 - ((Y - cy) / (ry or r)) ** 2, 0, 1)) * (h or r)
def folds(d, w, h, t='', two=False): return blur((P2 if two else P)(d, t, sw=w), w * .45) * h
def rot(a, cx=64, cy=64): a = math.radians(a); return (X - cx) * math.cos(a) + (Y - cy) * math.sin(a), -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
# ---------- материалы: цвета от тени к блику, металличность, блик, острота, зерно, грязь ----------
MAT = dict(
    iron=(['#08080a', '#26262a', '#57555a', '#9a968f', '#efe6d2'], 1, .55, 22, .30, .9), dark=(['#050507', '#17171b', '#34333a', '#6b6866', '#c9bda6'], 1, .5, 20, .30, .9),
    steel=(['#0c0d10', '#3c3e45', '#7f8086', '#c0bdb6', '#fffaf0'], 1, .8, 34, .20, .6), gold=(['#180904', '#4e290d', '#96601f', '#d9a743', '#fff0b8'], 1, .85, 30, .09, .9),
    bronze=(['#140906', '#43261a', '#7e4f2e', '#bd8751', '#f8d9a2'], 1, .6, 24, .28, .9), leather=(['#080403', '#28140b', '#58311d', '#8a5735', '#cf9a6e'], 0, .28, 14, .55, .9),
    dleather=(['#050304', '#1a100d', '#3a251b', '#66452f', '#ab7f58'], 0, .3, 16, .55, .9), wood=(['#0a0503', '#2c180c', '#603a1e', '#956338', '#d6a672'], 0, .2, 12, .6, .8),
    bone=(['#1c120b', '#6a5238', '#b09670', '#dfcba2', '#fff6dc'], 0, .3, 16, .3, .8), blood=(['#120203', '#3e0807', '#7c130d', '#b8301f', '#ff9a78'], 0, .4, 16, .35, .6),
    green=(['#050804', '#16200f', '#34451f', '#5f7238', '#a9b675'], 0, .16, 10, .55, .8), violet=(['#070410', '#1d1233', '#3f2a63', '#6f4f96', '#bda0dc'], 0, .2, 10, .4, .6),
    navy=(['#04060d', '#101a30', '#27395e', '#4d6592', '#a9bfe0'], 0, .2, 10, .4, .6), stone=(['#080808', '#262422', '#524d48', '#857c71', '#c6baa4'], 0, .1, 8, .9, .9), rock=(['#070505', '#1f1715', '#40302a', '#6b5143', '#a98a70'], 0, .1, 8, 1., .9), paper=(['#2a1a0e', '#79603d', '#b89c6c', '#dcc794', '#fff3cf'], 0, .1, 8, .25, .7))
L = np.array([-.52, -.64, .57], np.float32); L /= np.linalg.norm(L); HV = L + [0, 0, 1]; HV /= np.linalg.norm(HV)
class C:
    """холст с предумноженной альфой"""
    def __init__(s, bg=None): s.c = np.zeros((N, N, 3), np.float32); s.a = np.zeros((N, N), np.float32); (s.fill(bg) if bg is not None else 0)
    def fill(s, c): s.c[:] = c; s.a[:] = 1
    def put(s, col, m): m = np.clip(m, 0, 1); s.c = s.c * (1 - m[..., None]) + col * m[..., None]; s.a = s.a * (1 - m) + m; return s
    def add(s, col, m, a=.8): e = np.asarray(col) * np.clip(m, 0, None)[..., None]; s.c = s.c + e * (1 - np.clip(s.c, 0, 1) * .55); s.a = np.maximum(s.a, np.clip(e.max(-1) * a, 0, 1)); return s
    def mul(s, k): s.c = s.c * (k[..., None] if np.ndim(k) == 2 else k); return s
    def shade(s, m, r=2.2, dx=1.6, dy=2.6, k=.75): q = np.roll(blur(m, r), (int(dy * S), int(dx * S)), (0, 1)); return s.mul(1 - k * np.clip(q, 0, 1))
    def lay(s, m, H, mat='iron', seed=1, sh=.75, tint=None, rim=(.55, .20, .07), wear=1., amb=0., det=1., gl=1., cav=1.):
        """слой предмета: m маска, H высота в единицах"""
        cols, met, sp, pw, gr, dirt = MAT[mat] if isinstance(mat, str) else mat
        if sh: s.shade(m, k=sh)
        h = H + (noise(2.2, seed, 3) * .10 + noise(9, seed + 1, 3) * .22) * gr * det; h = blur(h, .22); gy, gx = np.gradient(h, 1 / S); z = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx * z, -gy * z
        d = np.clip(nx * L[0] + ny * L[1] + z * L[2], 0, 1); sq = np.clip(nx * HV[0] + ny * HV[1] + z * HV[2], 0, 1) ** pw
        t = .5 - ny * .42 - nx * .28; e = np.interp(t, [0, .2, .4, .5, .62, .8, 1], [.30, .14, .06, .26, .5, .78, 1.])
        v = (d * .62 + e * .42 if met else d * .82 + .05) + amb; v = v * (1 + noise(16, seed + 2, 4) * .10 * dirt) - np.clip(noise(5, seed + 3, 4) - .5, 0, 2) * .10 * dirt
        hb = blur(h, 2.4); v -= np.clip((hb - h) / 2.2, 0, .5) * .8 * cav; v += np.clip((h - blur(h, 1.1)) / .8, 0, .5) * .55 * wear * (.4 + d)
        c = ramp(np.clip(v, 0, 1), cols); c = c * tint if tint is not None else c; c += hexc(cols[-1]) * (sq * sp * gl)[..., None]; rl = np.clip(nx * .62 + ny * .70 - .12, 0, 1) ** 1.6; c += np.array(rim) * (rl * .8)[..., None]
        return s.put(np.clip(c, 0, 1.2), m)
    def rivets(s, pts, r=2, mat='gold', **k):
        m = np.zeros((N, N), np.float32); H = m.copy()
        for x, y in pts: m = np.maximum(m, E(x, y, r)); H = np.maximum(H, dome(x, y, r * 1.02, r * .9))
        return s.lay(m, H, mat, sh=.8, det=.3, **k)
    def stitch(s, d, t='', two=False, col='#c39a63', w=.9, dash=(2.4, 2.2)):
        """стежки: пунктир с тенью"""
        def q(tt): st = f'<svg xmlns="http://www.w3.org/2000/svg" width="{N}" height="{N}" viewBox="0 0 128 128"><g transform="{tt}"><path d="{d}" fill="none" stroke="#fff" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="{dash[0]} {dash[1]}"/></g></svg>'; return np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(st.encode()))).convert('RGBA'))[..., 3].astype(np.float32) / 255
        m = q(t); m = np.maximum(m, q(t + ' ' + MIR)) if two else m; s.shade(blur(m, .4) * 1.4, .4, .4, .6, .8); return s.put(hexc(col) * (.75 + .35 * sm(90, 20, X * .5 + Y))[..., None], m * .9)
    def gem(s, m, col, facets, seed=1, glow=.5, H=None):
        """камень: многоугольные грани facets [(pts, яркость)] в цвете col"""
        col = hexc(col) if isinstance(col, str) else np.array(col); s.shade(m, k=.6); v = np.zeros((N, N), np.float32) + .35
        for pts, b in facets: q = P('M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'); v = v * (1 - q) + b * q
        v = v * (1 + noise(10, seed, 3) * .12); dk = col * .10; c = np.where(v[..., None] < .5, dk + (col * .8 - dk) * (v * 2)[..., None], col * .8 + (np.clip(col * .55 + .55, 0, 1) - col * .8) * (v * 2 - 1)[..., None])
        return s.put(np.clip(c, 0, 1.1), m)
    def glow(s, m, col, k=1., rs=(1.2, 4, 10), core=1.): col = hexc(col) if isinstance(col, str) else np.array(col); [s.add(col, blur(m, r) * k * (.9, .7, .6)[min(i, 2)]) for i, r in enumerate(rs)]; return s.add(np.clip(col * .4 + .75, 0, 1), m * core * k)
    def outline(s, w=1.1, k=.85): d = distance_transform_edt(s.a < .5) / S; m = np.clip(w + .5 - d, 0, 1) * k; b = np.clip(blur(s.a, 2.6) * .5, 0, 1); m = np.maximum(m, b); s.a = s.a + m * (1 - s.a); return s
# ---------- стихии ----------
FIRE = ['#000000', '#3a0602', '#9c1d04', '#ee5a0c', '#ffa92e', '#ffe58a', '#fffbe6']; ICE = ['#000000', '#04142e', '#0d3f78', '#2f8bd0', '#86d2fa', '#dcf6ff', '#ffffff']; VOLT = ['#000000', '#0c0a34', '#2c2a96', '#5f6cf0', '#a6b8ff', '#e4ebff', '#ffffff']; STEEL = ['#000000', '#1c1210', '#54382c', '#a87c5c', '#e2c09a', '#fff0d8', '#ffffff']; RED = ['#000000', '#2c0303', '#7c0c08', '#d02a18', '#ff7a4c', '#ffd0a0', '#ffffff']; GRN = ['#000000', '#06140a', '#18431c', '#4c9a3a', '#a4e070', '#eaffc0', '#ffffff']
def warp(f, amp, sc, seed=0, dx=None): u, v = noise(sc, seed, 3) * amp, noise(sc, seed + 9, 3) * amp; return map_coordinates(f, [(Y + v) * S - .5, (X + u) * S - .5], order=1, mode='nearest')
def emit(c, v, cols, k=1): """яркость v 0..1 -> светящийся цвет, сложение экраном"""; e = ramp(np.clip(v, 0, 1), cols) * k; c.c = 1 - (1 - np.clip(c.c, 0, 1)) * (1 - np.clip(e, 0, 1)); c.a = np.maximum(c.a, np.clip(e.max(-1) * 1.1, 0, 1)); return c
def scene(col, seed=1, cx=64, cy=64, k=1., R=70):
    """тёмный фон с цветной дымкой"""
    col = hexc(col); f = warp(noise(34, seed, 5), 9, 26, seed + 3); r = np.hypot(X - cx, Y - cy) / R; g = np.exp(-r * r * 1.7); v = np.clip(g * (.55 + .30 * f), 0, 1.3) * k
    c = C(np.array([.022, .017, .02])); c.c = c.c + col * (v * .62)[..., None] + (col * .5 + .3) * (np.clip(v - .55, 0, 1) ** 1.5 * .7)[..., None] + col * (np.clip(noise(20, seed + 5, 5), 0, 2) * .035)[..., None]; return c
def fin(c, vig=.75): r = np.hypot(X - 64, Y - 64) / 64; c.mul(1 - vig * sm(.72, 1.22, r)); c.a[:] = 1; return c
def bolt(p, q, seed=1, amp=.16, n=6, br=2, w=1.7):
    """ломаная молния с ветками -> [(d, толщина)]"""
    r = np.random.default_rng(seed); pts = [np.array(p, float), np.array(q, float)]
    for k in range(n - 1):
        o = [pts[0]]
        for a, b in zip(pts, pts[1:]): d = b - a; o += [(a + b) / 2 + np.array([-d[1], d[0]]) * r.uniform(-1, 1) * amp * (1.35 if k < 2 else 1), b]
        pts = o
    D = lambda ps: 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in ps); out = [(D(pts), w)]; ln = np.hypot(*(np.array(q, float) - p))
    for _ in range(br): i = int(r.integers(len(pts) // 5, len(pts) * 4 // 5)); d = pts[-1] - pts[0]; a = math.atan2(d[1], d[0]) + r.choice([-1, 1]) * r.uniform(.4, .95); e = pts[i] + np.array([math.cos(a), math.sin(a)]) * ln * r.uniform(.22, .42); out += bolt(pts[i], e, int(r.integers(1e6)), amp * 1.1, max(3, n - 2), 0, w * .5)
    return out
def zap(c, bs, col='#6f7cff', k=1.):
    m = np.zeros((N, N), np.float32); [np.maximum(m, P(d, sw=w), out=m) for d, w in bs]; return c.glow(m, col, k, (.9, 2.6, 7), 1.15)
def sparks(c, n, seed, col, cx=64, cy=64, r0=10, r1=62, sz=(.35, 1.1), streak=0, ang=None, spread=math.pi):
    r = np.random.default_rng(seed); ds = {}
    for _ in range(n):
        a = r.uniform(-math.pi, math.pi) if ang is None else math.radians(ang) + r.uniform(-spread, spread); q = r.uniform(r0, r1); x, y = cx + math.cos(a) * q, cy + math.sin(a) * q; w = round(r.uniform(*sz), 1); l = streak * r.uniform(.3, 1) + .01; ds.setdefault(w, []).append(f'M{x:.1f} {y:.1f}l{math.cos(a)*l:.2f} {math.sin(a)*l:.2f}')
    m = np.zeros((N, N), np.float32); [np.maximum(m, P(' '.join(d), sw=w * 2), out=m) for w, d in ds.items()]; return c.glow(m, col, .9, (.7, 2.2), 1.)
def rays(cx, cy, n, seed, r0, r1, w=.5): 
    """расходящиеся лучи, 0..1"""
    a = np.arctan2(Y - cy, X - cx); r = np.hypot(X - cx, Y - cy); g = np.random.default_rng(seed).uniform(0, 1, n); v = np.interp((a / 2 / np.pi) % 1 * n, np.arange(n + 1), np.append(g, g[0])); return np.clip(v - w, 0, 1) / (1 - w) * sm(r0 * .5, r0, r) * sm(r1, r0, r)
def shard(c, b, tip, w, cols=None, seed=0, k=1.):
    """кристалл: от основания b к острию tip, ширина w, три грани"""
    b, tip = np.array(b, float), np.array(tip, float); d = tip - b; ln = np.hypot(*d); d /= ln; n = np.array([-d[1], d[0]]); r = np.random.default_rng(seed); s = r.uniform(.62, .8); e = r.uniform(-.25, .25)
    A, B = b - n * w * .38, b + n * w * .38; A1, B1 = b + d * ln * s - n * w * .5, b + d * ln * (s - .08) + n * w * .5; M0, M1 = b + n * w * e * .5, b + d * ln * (s - .12) + n * w * e; f = lambda *p: 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in p) + 'Z'
    cols = cols or ['#061c3c', '#1b62a4', '#6cc0f0', '#e8fbff']; lt = [(-n) @ L[:2], n @ L[:2]]; t = np.clip(((X - b[0]) * d[0] + (Y - b[1]) * d[1]) / ln, 0, 1); full = P(f(A, A1, tip, B1, B)); c.shade(full, 1.5, .8, 1, .6)
    for p, v in ((f(A, A1, M1, M0), .42 + .42 * lt[0]), (f(M0, M1, B1, B), .42 + .42 * lt[1]), (f(A1, tip, M1), .62 + .42 * lt[0]), (f(M1, tip, B1), .62 + .42 * lt[1])): c.put(ramp(np.clip((v + .28 * t - .12 + noise(7, seed + 3, 3) * .06) * k, 0, 1), cols), P(p))
    ln_ = np.maximum(P(f(M0, M1)[:-1] + 'L' + f'{tip[0]:.2f} {tip[1]:.2f}', sw=.7), P(f(A1, M1, B1)[:-1], sw=.6)); c.add(hexc(cols[-1]), ln_ * .55 * k); return c.add(hexc(cols[-1]), P(f(A, A1, tip)[:-1], sw=.8) * .6 * k)
def swirl(cx, cy, r, a0, a1, w, sq=1., tilt=0):
    """дуга-серп: r радиус, от a0 до a1 градусов, тает к хвосту"""
    u, v = rot(tilt, cx, cy); v = v / sq; a = (np.degrees(np.arctan2(v, u)) - a0) % 360; t = a / (a1 - a0); q = np.hypot(u, v); ww = w * np.sqrt(np.clip(t * (1.0001 - t ** 6), 0, 1)); d = (r - q) / np.maximum(ww, .01); return np.where((t <= 1), np.clip(1 - d, 0, 1) * sm(-.10, .06, d) * np.clip(t * 1.15, 0, 1), 0)
exec(open(os.path.join(ROOT, 'tools', 'build-iconart.items.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'build-iconart.skills.py')).read())
# ---------- сборка ----------
def render(name, px):
    c = ART[name](); a = np.dstack([np.clip(c.c, 0, 1), np.clip(c.a, 0, 1)]); im = [Image.fromarray(a[..., i]).resize((px, px), Image.LANCZOS) for i in range(4)]; a = np.stack([np.asarray(q) for q in im], -1); al = np.clip(a[..., 3], 0, 1); b = np.stack([gaussian_filter(a[..., i], 1.0) for i in range(3)], -1); rgb = a[..., :3] + (a[..., :3] - b) * .45
    rgb = np.clip(rgb / np.maximum(al, .02)[..., None], 0, 1); return Image.fromarray((np.dstack([rgb, al]) * 255 + .5).astype(np.uint8))
def job(a):
    try: return a[0], render(*a)
    except Exception as e: import traceback; print('СБОЙ', a[0], traceback.format_exc()[-400:]); return a[0], Image.new('RGBA', (a[1], a[1]), (255, 0, 255, 255))
def many(names, px):
    with ProcessPoolExecutor(2) as ex: return dict(ex.map(job, [(n, px) for n in names]))
def sheet(names, path, px=256):
    R = many(names, px); cols = min(len(names), 5); rows = -(-len(names) // cols); W = px + 118; o = Image.new('RGB', (cols * W, rows * (px + 8)), (24, 19, 15))
    for i, n in enumerate(names):
        x, y = i % cols * W, i // cols * (px + 8); o.paste(R[n], (x, y), R[n]); yy = y
        for z in (96, 64, 48): q = R[n].resize((z, z), Image.LANCZOS); o.paste(q, (x + px + 6, yy), q); yy += z + 6
    o.save(path)
if __name__ == '__main__':
    if len(sys.argv) > 1: ns = [n for a in sys.argv[1:] for n in (ART if a == 'all' else [k for k in ART if k == a or (a.endswith('*') and k.startswith(a[:-1]))])]; sheet(ns, os.environ.get('OUT', '/tmp/iconart.png'), int(os.environ.get('PX', 256))); sys.exit()
    os.makedirs(ROOT + '/assets/ui', exist_ok=True); uq = {}; [uq.setdefault(f, []).append(n) for n, f in ART.items()]; its, sks = ([v for v in uq.values() if v[0].startswith('sk:') == q] for q in (False, True)); tab = []
    for ns, px, cols, f, q in ((its, 160, 8, 'icons', 86), (sks, 208, 6, 'icons-sk', 84)):
        R = many([n[0] for n in ns], px); rows = -(-len(ns) // cols); o = Image.new('RGBA', (cols * px, rows * px))
        for i, n in enumerate(ns): o.paste(R[n[0]], (i % cols * px, i // cols * px))
        (o.convert('RGB') if f == 'icons-sk' else o).save(f'{ROOT}/assets/ui/{f}.webp', quality=q, method=6, alpha_quality=90); print(f, o.size, os.path.getsize(f'{ROOT}/assets/ui/{f}.webp'), len(ns)); tab.append(f"['assets/ui/{f}.webp', {cols}, {rows}, '{' '.join('='.join(n) for n in ns)}']")
    p = ROOT + '/src/iconart.js'; s = open(p).read(); s = re.sub(r'(?s)/\*АТЛАС\*/.*?/\*КОНЕЦ\*/', '/*АТЛАС*/[' + ',\n  '.join(tab) + ']/*КОНЕЦ*/', s); open(p, 'w').write(s)
