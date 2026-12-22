"""Рисует оправы панелей: assets/ui/pan-*.webp. Запуск: python3 tools/build-panel-art.py [имена...]
Все размеры в 2x от css. Нужны numpy, scipy, pillow, cairosvg."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from forge import *
import forge
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = os.path.join(ROOT, 'assets/ui/')
MAT.update({
    'blue':  ((6, 8, 20), (50, 60, 118), (176, 192, 255), .85, .6),
    'umber': ((26, 9, 3), (138, 62, 20), (255, 176, 96), .95, .55),
    'dark':  ((6, 5, 5), (30, 27, 25), (112, 102, 92), .4, 1.),
    'rock':  ((5, 4, 4), (36, 32, 29), (86, 78, 70), .06, 1.5),
    'hide':  ((14, 9, 6), (62, 43, 27), (128, 96, 62), .1, 1.),
    'coal':  ((30, 6, 2), (150, 52, 14), (255, 200, 110), .8, .8)})
ICONS = json.loads(re.search(r'ICONS\s*=\s*(\{.*?\})', open(os.path.join(ROOT, 'src/icons.js'), encoding='utf8').read(), re.S).group(1))
def solid(shape, c, a=1.): o = np.zeros((*shape, 4), np.float32); o[..., :3] = np.array(c, np.float32) / 255; o[..., 3] = a; return o
def fade(img, m): o = img.copy(); o[..., 3] *= m; return o
def tone(img, k): o = img.copy(); o[..., :3] *= np.asarray(k)[..., None] if np.ndim(k) == 2 else k; return o
def glow(shape, c, a): o = np.zeros((*shape, 4), np.float32); o[..., :3] = np.array(c, np.float32) / 255; o[..., 3] = np.clip(a, 0, 1); return o
def rr(x, y, w, h, r): """расстояние внутрь от края скруглённого прямоугольника"""; qx, qy = np.abs(x) - w / 2 + r, np.abs(y) - h / 2 + r; return -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)
def cut(x, y, w, h, c): """то же, со срезанными углами"""; ax, ay = np.abs(x), np.abs(y); return np.minimum(np.minimum(w / 2 - ax, h / 2 - ay), (w / 2 + h / 2 - c - ax - ay) * .7071)
def dome(x, y, cx, cy, r, k=1.): return bead(np.hypot(x - cx, y - cy), r) * k
def soft(d, a=.6): return sm(-a, a, d)
def gem(x, y, cx, cy, r, mat='blood', seed=3): return [lit(torus(x - cx, y - cy, r + 2, 2.6), mat='gold', seed=seed), lit(dome(x, y, cx, cy, r, .8), mat=mat, seed=seed + 1, rough=.3)]
def emb(name, size, w, h, mat, dx=0, dy=0, k=5, seed=9):
    m = glyph(ICONS[name], size, w, h); m = np.roll(m, (int(dy * SS), int(dx * SS)), (0, 1)); H = blur(bevel(m > .5, k), 1.2); return lit(H, m, mat, rough=.6, seed=seed)
def tile(n, f):
    """бесшовный квадрат n px: рисуем с запасом по краям"""
    p = 40; h = f(((n) * SS, (n) * SS)); return np.pad(h, p, mode='wrap'), p
JOB = {}
def job(f): JOB[f.__name__] = f; return f

@job
def bg():
    """дублёная кожа на тёмном камне, бесшовная"""
    def f(sh):
        g = noise(sh, 5, 3, 4); veins = np.abs(noise(sh, 26, 7, 3)); return blur(g, 1.2) * 1.0 + np.minimum(veins, .22) * 9 + noise(sh, 40, 5, 2) * 1.2
    H, p = tile(420, f); im = lit(H, np.ones_like(H), 'rock', rough=.5, seed=4, ao=.7)[p:-p, p:-p]; n = im.shape[0]
    big = blur(np.random.default_rng(8).standard_normal((n, n)).astype(np.float32), 120, mode='wrap'); big /= big.std(); im[..., :3] *= (.74 + .12 * big)[..., None]; im[..., :3] *= np.array([1.05, .95, .86]); save(im, OUT + 'pan-bg.webp', 62)

def corner(w, c, plate, edge):
    """рама: полоса edge px и угловая накладка plate px. u, v от угла; возвращает слои"""
    x, y = grid(w, w); u, v = w / 2 - np.abs(x), w / 2 - np.abs(y); d = np.minimum(u, v); return x, y, u, v, d
@job
def frame():
    W = 360; x, y, u, v, d = corner(W, 0, 0, 0); E = 24
    bar = lit(np.where(d < E, np.minimum(np.minimum(d, E - d), 6) + 1.5 * np.exp(-((d - E / 2) / 3) ** 2), 0), soft(E - d), 'iron', seed=2)
    wire = lit(np.maximum(bead(np.abs(d - 4), 2.6), bead(np.abs(d - E + 2), 2.8)), mat='gold', seed=3)
    # угловая накладка с вогнутой дугой
    P = 88; q = np.minimum(np.minimum(np.hypot(u - P, v - P) - 62, np.minimum(u, v)), P - np.maximum(u, v)); m = q > 0
    plate = lit(np.where(m, np.minimum(q, 6), 0) + 0, soft(q), 'dark', seed=5); rim = lit(np.where(m, bead(np.abs(q - 3), 3.4), 0), mat='gold', seed=6)
    # шип внутрь, завитки и когти вдоль рамы
    sp = curve(u, v, [(30, 30), (74, 74)], 8, .6); cl = np.maximum(curve(u, v, bez((58, 22), (80, 26), (92, 34), (84, 48)), 5.5, 1.4), curve(v, u, bez((58, 22), (80, 26), (92, 34), (84, 48)), 5.5, 1.4))
    ln = np.maximum(curve(u, v, [(70, 12), (118, 12)], 7, .8), curve(v, u, [(70, 12), (118, 12)], 7, .8)); orn = lit(np.maximum(np.maximum(sp, cl), ln), mat='gold', seed=7)
    g = gem(u, v, 27, 27, 9); st = over(bar, wire, plate, rim, orn, *g); save(over(shadow(st[..., 3], 5, 0, 3, .9), st), OUT + 'pan-frame.webp', 86)
@job
def card():
    W = 210; x, y, u, v, d = corner(W, 0, 0, 0); E = 11
    bar = lit(np.where(d < E, np.minimum(np.minimum(d, E - d), 4), 0), soft(E - d), 'iron', seed=2); wire = lit(bead(np.abs(d - E + 1.5), 2.4), mat='gold', seed=3)
    P = 40; q = np.minimum(np.minimum(np.hypot(u - P, v - P) - 25, np.minimum(u, v)), P - np.maximum(u, v)); m = q > 0
    pl = lit(np.where(m, np.minimum(q, 4), 0), soft(q), 'dark', seed=5); rim = lit(np.where(m, bead(np.abs(q - 2), 2.4), 0), mat='gold', seed=6)
    orn = lit(np.maximum(np.maximum(curve(u, v, [(14, 14), (36, 36)], 5, .5), curve(u, v, [(34, 5.5), (62, 5.5)], 4.2, .5)), curve(v, u, [(34, 5.5), (62, 5.5)], 4.2, .5)), mat='gold', seed=7)
    st = over(bar, wire, pl, rim, orn, lit(dome(u, v, 12, 12, 5.5), mat='gold', seed=4)); save(over(shadow(st[..., 3], 3, 0, 2, .9), st), OUT + 'pan-card.webp', 88)
def key(name, w, h, on, tab=False, c=9):
    x, y = grid(w, h); q = cut(x, y, w - 4, h - 4, c)
    if tab: q = np.minimum(np.where(y < 0, q, np.minimum(w / 2 - 2 - np.abs(x), 99)), 99)  # ярлык: низ уходит под планку
    lea = lit(np.minimum(np.maximum(q - 9, 0), 5) * .8 + noise(x.shape, 3, 4) * .5, soft(q), 'leather' if not on else 'hide', seed=11, rough=.8); lea = tone(lea, .62 if not on else .8)
    if on:
        k = np.exp(-((h / 2 - y) / (h * .42)) ** 2) * (1 - .35 * (2 * x / w) ** 2); lea[..., :3] += np.array([.62, .20, .04]) * (k * soft(q - 8))[..., None] * .8
    else: lea[..., :3] *= (1 - .35 * sm(-h / 2, h / 2, y))[..., None]
    b = lit(np.where((q > 0) & (q < 9), np.minimum(np.minimum(q, 9 - q), 3.4) * 1.3, 0), soft(np.minimum(q, 9 - q)), 'iron' if not on else 'bronze', seed=2); wr = lit(np.where(q > 0, bead(np.abs(q - 8.5), 2. if not on else 2.6), 0), mat='gold' if on else 'bronze', seed=3)
    riv = lit(np.maximum(*(dome(np.abs(x), y * s, w / 2 - 17, -h / 2 + 17, 3.6) for s in ((1, 1) if tab else (1, -1)))), mat='gold' if on else 'bronze', seed=4)
    ins = shadow(1 - soft(q - 9), 4, 0, 2, .75); ins[..., 3] *= soft(q); st = over(lea, ins, b, wr, riv); save(st, OUT + name, 86)
@job
def keys(): key('pan-key.webp', 150, 96, 0); key('pan-key1.webp', 150, 96, 1); key('pan-tab.webp', 170, 96, 0, 1, 16); key('pan-tab1.webp', 170, 96, 1, 1, 16)
@job
def close():
    W = 96; x, y = grid(W, W); r = np.hypot(x, y); hole = tone(lit(noise(x.shape, 4, 2) * .4, soft(35 - r), 'dark'), .5); hole = over(hole, fade(shadow(soft(r - 32), 5, 0, 3, .9), soft(36 - r)))
    ring = lit(torus(x, y, 38, 7), mat='iron', seed=2); g = lit(np.maximum(torus(x, y, 32, 2.2), torus(x, y, 44, 2.2)), mat='gold', seed=3); riv = lit(sum(dome(x, y, 38 * np.cos(a), 38 * np.sin(a), 3.6) for a in np.arange(4) * np.pi / 2), mat='gold', seed=5)
    X = lit(np.maximum.reduce([curve(x, y, [(0, 0), (s * 17, t * 17)], 5.6, 2.2) for s in (-1, 1) for t in (-1, 1)]), mat='gold', seed=6); save(over(shadow(ring[..., 3], 2, 0, 2, .8), hole, ring, g, riv, shadow(X[..., 3], 2, 1, 2), X), OUT + 'pan-x.webp', 86)
def well(name, W, rim, gold, c, riv=0):
    """гнездо: кованый борт, провал внутри полупрозрачен, чтобы просвечивал цвет редкости"""
    x, y = grid(W, W); q = rr(x, y, W, W, c); inn = q - rim
    a = solid(x.shape, (6, 4, 3), soft(inn) * (.30 + .62 * np.exp(-np.maximum(inn, 0) / (W * .075)))); top = fade(shadow(1 - soft(inn), W * .035, 0, W * .035, .8), soft(inn)); lip = glow(x.shape, (255, 214, 150), soft(inn) * np.exp(-((inn - 1.2) / 1.6) ** 2) * sm(.2, .5, y / W) * .30)
    b = lit(np.where(inn < 0, np.minimum(np.minimum(q, -inn), rim * .4) * 1.2, 0), soft(-inn) * soft(q), 'steel' if not gold else 'iron', seed=2, rough=1.6); b[..., :3] *= .62 if not gold else 1.; L = [a, top, lip, b]
    if gold: L.append(lit(bead(np.abs(inn + 1), gold), mat='gold', seed=3)); L.append(lit(bead(np.abs(q - 2.5), gold * .8), mat='bronze', seed=4))
    if riv: u, v = W / 2 - np.abs(x), W / 2 - np.abs(y); L += [lit(np.where(np.minimum(np.hypot(u - 34, v - 34) - 22, np.minimum(u, v)) * (np.maximum(u, v) < 34) > 0, 5, 0) * 1., mat='dark', seed=8), lit(np.maximum(dome(u, v, 10, 10, 6), curve(u, v, [(12, 12), (28, 28)], 4, .5)), mat='gold', seed=5)]
    save(over(*L), OUT + name, 86)
@job
def wells(): well('pan-cell.webp', 100, 7, 0, 3); well('pan-slot.webp', 150, 14, 2.4, 8, 1)
def ringp(name, W, R, r, claws, mat='gold'):
    x, y = grid(W, W); d = np.hypot(x, y); inn = R - r - d; a = solid(x.shape, (6, 4, 3), soft(inn) * (.34 + .6 * np.exp(-np.maximum(inn, 0) / (W * .08)))); top = fade(shadow(1 - soft(inn), W * .04, 0, W * .04, .85), soft(inn))
    ir = lit(torus(x, y, R, r), mat='iron', seed=2); g = lit(np.maximum(torus(x, y, R - r, 2.6), torus(x, y, R + r - 1, 2.4)), mat=mat, seed=3); an = np.arange(claws) * 2 * np.pi / claws + np.pi / claws * (claws != 4) + (np.pi / 4 if claws == 4 else 0)
    cl = lit(np.maximum.reduce([curve(x, y, [((R + r + 1) * np.cos(t), (R + r + 1) * np.sin(t)), ((R - r * 2.1) * np.cos(t), (R - r * 2.1) * np.sin(t))], r * .62, r * .18) for t in an]), mat=mat, seed=5); st = over(ir, g, shadow(cl[..., 3], 2, 0, 2), cl); save(over(shadow(ir[..., 3], 3, 0, 2, .8), a, top, st), OUT + name, 86)
@job
def rings(): ringp('pan-ring.webp', 160, 64, 9, 4); ringp('pan-sock.webp', 160, 58, 13, 6)
@job
def link():
    w, h = 84, 34; x, y = grid(w, h)
    def lk(cx, a, b, r): px = np.abs(x - cx) - (a - b); return bead(np.abs(np.hypot(np.maximum(px, 0), y) - b), r)
    A = lit(np.maximum(lk(-24, 17, 9, 3.6), lk(24, 17, 9, 3.6)), mat='gold', seed=2); B = lit(np.maximum(bead(np.maximum(np.abs(y), np.abs(x) - 13), 3.8), np.maximum(dome(x, y, -14, 0, 4), dome(x, y, 14, 0, 4))), mat='gold', seed=3); st = over(A, shadow(B[..., 3], 1.5, 0, 1), B); save(over(shadow(st[..., 3], 2, 0, 2, .9), st), OUT + 'pan-link.webp', 88)
@job
def heads():
    """шапка карточки предмета, четыре редкости"""
    w, h = 340, 104
    for i, (mat, tint) in enumerate([('steel', (52, 47, 42)), ('blue', (22, 27, 66)), ('gold', (70, 50, 14)), ('umber', (84, 34, 10))]):
        x, y = grid(w, h); q = cut(x, y, w - 4, h - 12, 14); u = w / 2 - np.abs(x); t = lit(noise(x.shape, 5, 4) * .8, soft(q), 'dark', seed=5, rough=.7); t[..., :3] = t[..., :3] * .55 + np.array(tint) / 255 * (.16 + .52 * np.exp(-(y / 26) ** 2))[..., None]
        b = lit(np.maximum(np.where(q > 0, bead(np.abs(q - 4), 4), 0), 0), mat='iron', seed=2); wr = lit(np.maximum(np.where(q > 0, bead(np.abs(q - 8.5), 2), 0), np.where(q > 0, bead(np.abs(q - 14), 1.3), 0)), mat=mat, seed=3)
        o = np.maximum.reduce([curve(u, y, [(40, 0), (84, 0)], 5, .5), *(curve(u, y, bez((36, s * 6), (52, s * 26), (74, s * 26), (70, s * 12)), 4.2, 1.4) for s in (-1, 1)), *(curve(u, y, [(26, s * 10), (26, s * 34)], 4, .6) for s in (-1, 1))]); k = lit(np.maximum(0, 15 - (np.abs(u - 26) + np.abs(y)) * .8), mat=mat, seed=7); gm = lit(dome(u, y, 26, 0, 6), mat=['bone', 'blue', 'blood', 'blood'][i], seed=8, rough=.3)
        orn = lit(o, mat=mat, seed=6); st = over(t, fade(shadow(1 - soft(q - 8), 5, 0, 3, .8), soft(q)), b, wr, shadow(orn[..., 3], 2, 0, 2), orn, k, gm); save(over(shadow(st[..., 3], 2.5, 0, 2, .8), st), OUT + f'pan-h{i}.webp', 86)
@job
def div():
    w, h = 460, 30; x, y = grid(w, h); a = np.abs(x); o = np.maximum.reduce([curve(a, y, [(26, 0), (222, 0)], 2.7, .4), curve(a, y, bez((22, 0), (40, -13), (60, -9), (52, 0)), 2.6, 1), curve(a, y, bez((22, 0), (40, 13), (60, 9), (52, 0)), 2.6, 1), dome(a, y, 84, 0, 3.8)]); k = np.maximum(0, 11 - (a + np.abs(y)) * .9)
    st = over(lit(o, mat='gold', seed=2), lit(k, mat='gold', seed=3), lit(dome(x, y, 0, 0, 4.6), mat='blood', rough=.3)); save(over(shadow(st[..., 3], 2, 0, 2, .9), st), OUT + 'pan-div.webp', 86)
@job
def scroll():
    """табличка характеристик: потемневший пергамент на двух валиках"""
    W = 240; x, y = grid(W, W); n = noise(x.shape, 7, 3) * 1.5 + noise(x.shape, 2.4, 9) * .8; q = np.minimum(W / 2 - 15 - np.abs(x), W / 2 - 14 - np.abs(y)) + n * .9
    p = lit(noise(x.shape, 3, 5) * .5 + noise(x.shape, 16, 6) * 1.2, soft(q, .9), 'hide', seed=7, rough=.6); burn = np.exp(-np.maximum(q, 0) / 11); p[..., :3] = p[..., :3] * (.66 - .5 * burn)[..., None]
    a = np.abs(y); u = W / 2 - np.abs(x); rod = np.where(u > 12, bead(np.abs(a - W / 2 + 13), 8.5), 0); r = lit(rod, mat='dark', seed=2); kn = lit(np.maximum(np.where(np.abs(u - 14) < 4.5, bead(np.abs(a - W / 2 + 13), 11), 0), dome(u, a, 8, W / 2 - 13, 7)), mat='gold', seed=3); kn2 = lit(np.where(np.abs(u - 34) < 2.6, bead(np.abs(a - W / 2 + 13), 9.6), 0), mat='gold', seed=4)
    save(over(shadow(soft(q), 4, 0, 3, .9), p, shadow(r[..., 3], 4, 0, 4, .9), r, kn, kn2), OUT + 'pan-scroll.webp', 84)
@job
def switch():
    w, h = 176, 88
    for on in (0, 1):
        x, y = grid(w, h); q = rr(x, y, w - 6, 64, 32); inn = q - 9; hole = solid(x.shape, (9, 6, 5), soft(inn)); kx = 42 if on else -42
        L = [shadow(soft(q), 3, 0, 2, .8), hole]
        if on: L.append(glow(x.shape, (235, 96, 26), soft(inn) * (np.exp(-np.maximum(inn - 0, 0) / 9) * .55 + .5 * np.exp(-((x + 12) / 46) ** 2) * np.exp(-(y / 15) ** 2)))); L.append(lit(curve(x, y, [(-46, 0), (14, 0)], 4.5, 3) + 0, mat='coal', seed=4))
        else: L.append(lit(curve(x, y, [(46, 0), (-14, 0)], 4.5, 3), mat='dark', seed=4))
        L += [fade(shadow(1 - soft(inn), 5, 0, 4, .8), soft(inn)), lit(np.where(q > 0, np.minimum(np.minimum(q, np.maximum(9 - q, 0)), 3.4) * 1.3, 0), soft(np.minimum(q, 9 - q)), 'iron', seed=2), lit(bead(np.abs(q - 8.6), 2), mat='gold' if on else 'bronze', seed=3)]
        d = np.hypot(x - kx, y); kn = lit(np.where(d < 34, np.minimum(34 - d, 7) + 2 * np.cos(np.minimum(d, 20) / 20 * np.pi), 0), soft(34 - d), 'gold' if on else 'iron', seed=6); kr = lit(np.maximum(bead(np.abs(d - 24), 2.2), 0), mat='bronze' if on else 'dark', seed=7); c = lit(dome(x, y, kx, 0, 9, .8), mat='coal' if on else 'dark', seed=8, rough=.4)
        save(over(*L, shadow(kn[..., 3], 4, 0, 4, .9), kn, kr, c), OUT + f'pan-sw{on}.webp', 86)

def smax(a, b, k=6): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
@job
def doll():
    """стрельчатая ниша с барельефом рыцаря под гнёздами снаряжения"""
    w, h = 500, 620; x, y = grid(w, h); a = np.abs(x)
    def cap(ax, ay, bx, by, r0, r1, k=1.): d, t = seg(a, y, ax, ay, bx, by); r = r0 + (r1 - r0) * t; return np.sqrt(np.clip(r * r - d * d, 0, None)) * k
    def ell(cx, cy, rx, ry, hh): return hh * np.sqrt(np.clip(1 - ((a - cx) / rx) ** 2 - ((y - cy) / ry) ** 2, 0, None))
    H = np.zeros_like(x); cape = np.clip((96 + (y + 150) * .19 + 6 * np.sin(y / 23) - a) / 20, 0, 1) * (y > -170) * (y < 268) * (8 + 4 * np.sin(a / 7 + y / 90)); H = smax(H, cape)
    for f in (cap(38, 40, 44, 150, 32, 24, .8), cap(44, 150, 46, 262, 24, 17, .85), cap(48, 268, 58, 278, 17, 13), ell(45, 150, 27, 24, 30), cap(0, -120, 0, 10, 74, 48, .55), cap(24, -110, 30, -70, 42, 34, .8), cap(0, 24, 26, 60, 46, 40, .6), cap(96, -140, 118, -30, 30, 21, .9), cap(118, -30, 106, 66, 22, 16, .9), ell(108, 80, 20, 26, 22), ell(96, -146, 46, 36, 40), ell(100, -128, 46, 30, 34), cap(0, -190, 0, -150, 26, 34, .8), ell(0, -222, 36, 46, 40)): H = smax(H, f, 5)
    H += np.where((np.abs(y + 222) < 4) & (a < 26), -9, 0) + np.where((a < 3) & (y > -222) & (y < -184), -7, 0) + 5 * np.exp(-((a - 2) / 3) ** 2) * (y > -120) * (y < 20) + 3 * np.exp(-((np.abs((y + 20) % 26 - 13)) / 2.4) ** 2) * ((y > -40) & (y < 60) & (a < 48)); H = np.maximum(H, curve(a, y, bez((26, -250), (70, -290), (92, -262), (84, -226)), 11, 1.5) * 1.1)
    R, c, ys = 372, 160, -60; d = np.where(y < ys, R - np.hypot(a + c, y - ys), (R - c) - a); d = np.minimum(d, h / 2 - 26 - y); wall = noise(x.shape, 9, 5) * 1.3; an = np.where(y < ys, np.arctan2(ys - y, a + c) * R, y - ys); gv = np.abs((an + 21) % 42 - 21)
    st = np.where(d > 0, wall + H, 0); band = np.where((d <= 0) & (d > -30), np.minimum(np.minimum(-d, d + 30), 5) * sm(0, 2.5, gv) * 1.6 + 6, 3 + noise(x.shape, 6, 8) * .8 - 5 * np.exp(-(np.minimum(np.abs((y + 1000) % 78 - 39) , 99) / 2.2) ** 2)); im = lit(np.where(d > 0, st - 6, band), np.ones_like(x), 'rock', seed=3, rough=.8)
    im[..., :3] *= np.where(d > 0, 1.75 * (1 - .5 * np.exp(-np.maximum(d, 0) / 16)) * (1.1 - .55 * sm(-250, 300, y)), 1.55)[..., None]; im = over(im, fade(shadow((d < 0).astype(np.float32), 10, 0, 8, .9), soft(d))); wire = lit(np.maximum(bead(np.abs(d), 2.8), bead(np.abs(d + 31), 2.2)), mat='bronze', seed=4)
    vg = glow(x.shape, (0, 0, 0), .62 * np.clip((np.hypot(x / w * 2, y / h * 2) - .72) * 1.6, 0, 1)); rr_ = rr(x, y, w, h, 8); st = over(im, wire, vg, lit(np.where(rr_ < 9, np.minimum(rr_, 9 - rr_), 0), soft(9 - rr_), 'iron', seed=6), lit(bead(np.abs(rr_ - 8.5), 2), mat='gold', seed=7)); st[..., 3] = 1; save(st, OUT + 'pan-doll.webp', 80)
@job
def nodes():
    """оправы узлов древа: столбцы мелкий, средний, крупный, ключевой; строки: спит, доступен, взят"""
    C = 168; rows = []
    for s, (m1, m2) in enumerate([('dark', 'iron'), ('iron', 'bronze'), ('bronze', 'gold')]):
        row = []
        for k in range(4):
            x, y = grid(C, C); d = np.hypot(x, y); an = np.arctan2(y, x); R = [44, 48, 52, 50][k]; r = [9, 10, 11, 11][k]; inn = R - r - d; core = np.exp(-(d / (R * .75)) ** 2)
            L = [solid(x.shape, (9, 6, 5), soft(R - d))]
            if s == 2: L.append(glow(x.shape, (226, 92, 24), soft(inn) * (.25 + .75 * core))); L.append(glow(x.shape, (255, 214, 130), soft(inn) * core ** 4 * .7))
            if s == 1: L.append(glow(x.shape, (110, 70, 34), soft(inn) * core * .6))
            L.append(fade(shadow(1 - soft(inn), 5, 0, 4, .8), soft(inn))); sp = np.zeros_like(x); n = [0, 4, 8, 12][k]
            for i in range(n):
                t = i * 2 * np.pi / n - np.pi / 2 + (np.pi / 4 if k == 1 else 0); big = k == 3 and i % 3 == 0 or k == 2 and i % 2 == 0; L1 = R + r + [0, 8, 12 if big else 5, 21 if big else 11][k]; sp = np.maximum(sp, curve(x, y, [((R - 2) * np.cos(t), (R - 2) * np.sin(t)), (L1 * np.cos(t), L1 * np.sin(t))], [0, 6, 7, 8][k], .6))
            if n: L.append(lit(sp, mat=m2, seed=9))
            L += [lit(torus(x, y, R, r), mat=m1, seed=2 + k), lit(np.maximum(torus(x, y, R - r, 3), torus(x, y, R + r - 1, 2.6 if k else 1.6)), mat=m2, seed=3)]
            if k >= 2:
                q = 8 if k == 2 else 4; b = np.maximum.reduce([dome(x, y, R * np.cos(t), R * np.sin(t), 4.6 if k == 2 else 7) for t in np.arange(q) * 2 * np.pi / q + np.pi / q]); L.append(lit(b, mat='blood' if k == 3 and s == 2 else m2, seed=5, rough=.4))
            o = over(*L); o = over(shadow(o[..., 3], 4, 0, 4, .8), o); row.append(tone(o, .85 if s == 0 else 1.))
        rows.append(np.hstack(row))
    save(np.vstack(rows), OUT + 'pan-nodes.webp', 86)
@job
def crest():
    W = 300; x, y = grid(W, W); d = np.hypot(x, y); bg_ = lit(noise(x.shape, 6, 3), soft(116 - d), 'blood', seed=3, rough=.4); bg_[..., :3] *= (.10 + .5 * np.exp(-(d / 62) ** 2))[..., None]
    sp = np.maximum.reduce([curve(x, y, [(100 * np.cos(t), 100 * np.sin(t)), (q * np.cos(t), q * np.sin(t))], 11, .8) for i, t in enumerate(np.arange(12) * np.pi / 6 - np.pi / 2) for q in [147 if i % 4 == 0 else 132]])
    st = over(lit(sp, mat='gold', seed=9), bg_, fade(shadow(1 - soft(98 - d), 9, 0, 6, .9), soft(98 - d)), lit(torus(x, y, 108, 13), mat='iron', seed=2), lit(np.maximum(torus(x, y, 95, 3.4), torus(x, y, 121, 3.2)), mat='gold', seed=3), lit(np.maximum.reduce([dome(x, y, 108 * np.cos(t), 108 * np.sin(t), 6) for t in np.arange(12) * np.pi / 6 + np.pi / 12]), mat='gold', seed=5)); sk = emb('crowned-skull', 138, W, W, 'bone', 0, -2, 8); save(over(shadow(st[..., 3], 7, 0, 5, .9), st, shadow(sk[..., 3], 4, 0, 4, .9), sk), OUT + 'pan-crest.webp', 84)
@job
def disc():
    """каменный круг под древом: резные орбиты, лучи, три окрашенных сектора"""
    forge.SS = 1; globals()['SS'] = 1
    try:
        W = 1200; x, y = grid(W, W); d = np.hypot(x, y); an = np.degrees(np.arctan2(y, x)); k = W / 2 / 10.8; H = noise(x.shape, 7, 3) * .8 + noise(x.shape, 40, 4) * 2; cr = np.abs(noise(x.shape, 34, 12, 3)); H += np.minimum(cr, .06) * 34
        g = np.zeros_like(x)
        for r, w in ((1.45, 3), (2.33, 2), (4.25, 3), (4.42, 1.5), (6.55, 3), (6.72, 1.5), (9.35, 3.5), (9.5, 1.5), (10.25, 5)): g = np.maximum(g, np.exp(-((d - r * k) / w) ** 2) * (4 if w < 3 else 6))
        for a0 in (-30, 90, 210): q = np.abs((an - a0 + 180) % 360 - 180) * np.pi / 180 * d; g = np.maximum(g, (np.exp(-(q / 2.6) ** 2) * 5 + np.exp(-((q - 9) / 1.4) ** 2) * 3) * (d > 1.6 * k) * (d < 9.35 * k) * (np.abs((an - a0 + 180) % 360 - 180) < 90))
        # руны по внешнему поясу
        rng = np.random.default_rng(5); ru = np.zeros_like(x)
        for i in range(72):
            t = i * 5 * np.pi / 180; ex, ey = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]); P = lambda u, v: tuple(ex * (9.87 * k + u * 9) + ey * v * 6); pts = [P(-1, 0), P(1, 0)]; m = (np.abs(x - pts[0][0]) < 30) & (np.abs(y - pts[0][1]) < 30); ii = np.where(m); xx, yy = x[ii], y[ii]
            for s_ in [((-1, 0), (1, 0))] + [((rng.choice([-1, -.3, .3, 1]), 0), (rng.choice([-1, 0, 1]), rng.choice([-1, 1]))) for _ in range(rng.integers(1, 4))]: ru[ii] = np.maximum(ru[ii], np.exp(-(seg(xx, yy, *P(*s_[0]), *P(*s_[1]))[0] / 1.5) ** 2) * 4)
        im = lit(H - g - ru, np.ones_like(x), 'rock', seed=3, rough=.6); im[..., :3] *= 1.18; cols = [(-90, (1.5, .62, .5)), (30, (.92, 1.02, .62)), (150, (.78, .8, 1.18))]; tc = np.zeros((*x.shape, 3), np.float32); ws = 0
        for a0, c in cols: ww = np.exp(-(((an - a0 + 180) % 360 - 180) / 46) ** 2); tc += ww[..., None] * np.array(c); ws = ws + ww
        tc /= ws[..., None]; mix = sm(1.3 * k, 4 * k, d)[..., None]; im[..., :3] *= 1 + (tc - 1) * mix; im[..., :3] += (np.array([.20, .10, .03]) * (np.clip(g / 6, 0, 1) + np.clip(ru / 4, 0, 1) * .9)[..., None]) * .55; im[..., :3] *= (1.0 - .45 * sm(5 * k, 10.4 * k, d))[..., None]
        im[..., 3] = sm(10.75 * k, 10.3 * k, d + noise(x.shape, 5, 8) * 3) * .96; save(im, OUT + 'pan-disc.webp', 66)
    finally: forge.SS = 2; globals()['SS'] = 2
@job
def sky():
    """чёрное небо с тлеющими туманностями и звёздами, бесшовное"""
    n = 1024; rng = np.random.default_rng(4); f = lambda s, k: (lambda v: v / v.std())(blur(np.random.default_rng(k).standard_normal((n, n)).astype(np.float32), s, mode='wrap')); a = np.clip(f(70, 1) * .5 + f(30, 2) * .35 + f(12, 3) * .16, 0, 2); b = np.clip(f(80, 5) * .6 + f(26, 6) * .35, 0, 2); c = np.zeros((n, n, 3), np.float32) + np.array([.022, .017, .016]); c += a[..., None] * np.array([.085, .034, .016]); c += b[..., None] * np.array([.030, .024, .036])
    s = np.zeros((n, n), np.float32); s[rng.integers(0, n, 900), rng.integers(0, n, 900)] = rng.random(900) ** 3; s = blur(s, .8, mode='wrap') * 6 + blur(s, 3, mode='wrap') * 14; c += np.minimum(s, 1)[..., None] * np.array([1., .84, .62]) * .8; save(np.dstack([np.clip(c, 0, 1), np.ones((n, n), np.float32)]), OUT + 'pan-sky.webp', 70)
@job
def gates():
    """три врата выбора пути"""
    w, h = 560, 540
    for i in range(3):
        x, y = grid(w, h); a = np.abs(x); W0 = 236; R, c = 330, 330 - W0; ys = 30; Y = (y - ys) * 1.28; d = np.where(y < ys, R - np.hypot(a + c, Y), W0 - a)
        an = np.where(y < ys, np.arctan2(-Y, a + c) * R, y - ys); gv = np.abs((an + 24) % 48 - 24); B = 30
        slab = cut(x, y, w - 8, h - 8, 26); wl = noise(x.shape, 8, 5 + i) * 1.2 - 5 * np.exp(-(np.abs((y + 1000) % 64 - 32) / 2) ** 2); H = np.where(d < -B, wl + np.minimum(np.maximum(slab, 0), 8), 0); H = np.where((d <= 0) & (d >= -B), np.minimum(np.minimum(-d, d + B), 7) * 1.5 * sm(0, 3, gv) + 8, H)
        im = lit(H, soft(slab), 'stone' if i == 0 else 'rock', seed=3 + i, rough=.8); im[..., :3] *= np.array([(.62, .6, .57), (1.35, 1.15, .95), (1.5, 1.0, .9)][i])
        op = soft(d) * soft(slab - 4); cy = -110; g1 = np.exp(-(np.hypot(x / 150, (y - cy) / 120)) ** 2); mist = np.clip(.75 + .28 * noise(x.shape, 24, 9), 0, 2); col = np.array([(118, 108, 92), (196, 104, 28), (190, 26, 14)][i]) / 255; bt = np.exp(-((h / 2 - y) / 70) ** 2)
        hole = solid(x.shape, (7, 5, 4), op); hole[..., :3] += col * ((g1 * (.62 if i else .42) + bt * .30) * mist)[..., None]; L = [im, hole, fade(shadow((d < 0).astype(np.float32), 12, 0, 10, .95), op)]
        m = ['steel', 'gold', 'gold'][i]; L.append(tone(lit(np.where(slab > 6, np.maximum(bead(np.abs(d), 3.6), bead(np.abs(d + B), 2.8)), 0), mat=m, seed=4), .7 if i == 0 else 1.)); L.append(lit(np.where(slab > 0, bead(np.abs(slab - 5), 5), 0), mat='iron', seed=2)); L.append(tone(lit(np.where(slab > 0, bead(np.abs(slab - 11), 2.4), 0), mat=m, seed=5), .7 if i == 0 else 1.))
        ap = ys - np.sqrt(R * R - c * c) / 1.28
        if i == 0: L.append(lit(np.maximum(0, 17 - (a + np.abs(y - ap + 14)) * .7), mat='steel', seed=6))
        if i == 1:
            t = np.maximum.reduce([curve(a, y, bez((20, ap - 14), (80, ap - 34), (150, ap - 20), (176, ap + 40)), 8, 1), *(curve(a, y, [(W0 + 10, yy), (W0 - 26, yy + 8)], 9, .6) for yy in (40, 120, 200))]); L += [shadow((t > 0).astype(np.float32), 4, 0, 3), lit(t, mat='gold', seed=6), *gem(x, y, 0, ap - 12, 12)]
        if i == 2:
            hn = np.maximum.reduce([curve(a, y, bez((26, ap + 14), (100, ap - 34), (196, ap - 30), (232, ap + 62)), 17, 1.5)]); t = np.maximum.reduce([curve(a, y, [(W0 + 14, yy), (W0 - 40, yy + 14)], 11, .6) for yy in (10, 66, 122, 178, 234)] + [curve(a, y, bez((W0 + 16, -20), (W0 + 20, -80), (W0 - 10, -104), (W0 - 44, -92)), 9, 1)]); L += [shadow((np.maximum(hn, t) > 0).astype(np.float32), 5, 0, 4), lit(t, mat='gold', seed=6), lit(hn, mat='bone', seed=8), *gem(a, y, W0 + 14, 122, 9), *gem(a, y, W0 + 14, 10, 9)]
        if i: k = emb('crowned-skull' if i == 2 else 'burning-skull', 70 if i == 2 else 0.01, w, h, 'bone', 0, ap + 8, 6) if i == 2 else None; L += [shadow(k[..., 3], 4, 0, 4), k] if k is not None else []
        st = over(*L); save(over(shadow(st[..., 3], 3, 0, 3, .8), st), OUT + f'pan-gate{i}.webp', 78)
@job
def death():
    w, h = 720, 150; x, y = grid(w, h); a = np.abs(x); br = [curve(a, y, bez((40, 6), (130, -34), (230, 40), (352, 0)), 8, .8), curve(a, y, bez((52, 14), (120, 60), (190, 40), (250, 2)), 5.5, 1)]
    for p, q in (((96, -8), (84, -44)), ((140, -6), (150, -40)), ((190, 6), (176, -22)), ((230, 12), (246, -16)), ((276, 12), (288, 34)), ((120, 34), (106, 58)), ((172, 34), (186, 58)), ((62, -4), (46, -52))): br.append(curve(a, y, [p, q], 5, .5))
    b = lit(np.maximum.reduce(br), mat='iron', seed=2); g = lit(curve(a, y, bez((44, 0), (90, -10), (120, -30), (112, -52)), 4.5, 1), mat='gold', seed=4); sk = emb('crowned-skull', 116, w, h, 'bone', 0, -4, 8); st = over(b, g, shadow(sk[..., 3], 5, 0, 5, .95), sk); save(over(shadow(st[..., 3], 6, 0, 4, .9), st), OUT + 'pan-death.webp', 84)
@job
def blood():
    """кровь стекает с верхнего края"""
    w, h = 1100, 440; x, y = grid(w, h); X, Y = x + w / 2, y + h / 2; rng = np.random.default_rng(11); base = 26 + 16 * np.sin(X / 61) + 11 * np.sin(X / 23 + 1) + noise(x.shape, 34, 3, 1)[0] * 5; q = base - Y; H = np.where(q > 0, np.minimum(q * .7, 9), 0)
    for _ in range(46):
        cx, L_, r = rng.uniform(0, w), 40 + rng.random() ** 2.4 * 350, rng.uniform(3, 9); wob = 5 * np.sin(Y / 60 + cx); t = np.clip(Y / L_, 0, 1); rad = r * (1 - .45 * t) + (r * .75) * np.exp(-((Y - L_ + r) / (r * 1.7)) ** 2) + 14 * np.exp(-np.maximum(Y - base * .7, 0) / 14); H = np.maximum(H, np.where(Y < L_ + r, bead(X - cx - wob * t, 1) * 0 + np.sqrt(np.clip(rad ** 2 - (X - cx - wob * t) ** 2, 0, None)), 0))
    for _ in range(90): r = rng.random() ** 3 * 9 + 1.2; H = np.maximum(H, dome(X, Y, rng.uniform(0, w), rng.uniform(20, 300), r, .8))
    H = blur(H, 1.1); im = lit(H, soft(H - 1.2), 'blood', seed=3, rough=.25); im[..., :3] *= .72; im[..., 3] *= 1 - .5 * sm(60, h, Y); save(im, OUT + 'pan-blood.webp', 64)
@job
def rank():
    """щиток с числом ранга; дорожка из 20 гвоздей (5-й и 12-й крупные), погасшая и горящая"""
    w, h = 64, 48; x, y = grid(w, h); q = np.minimum(cut(x, y, w - 6, h - 6, 10), 99); f = lit(np.minimum(np.maximum(q, 0), 5), soft(q), 'dark', seed=3); f[..., :3] *= .6
    st = over(f, lit(np.where(q > 0, bead(np.abs(q - 3.4), 3.6), 0), mat='gold', seed=4)); save(over(shadow(st[..., 3], 2, 0, 2, .9), st), OUT + 'pan-rank.webp', 88)
    w, h = 480, 36; x, y = grid(w, h); X = x + w / 2; bar = lit(np.maximum(np.minimum(9 - np.abs(y), 3), 0) * (np.minimum(X, w - X) > 4), soft(np.minimum(9 - np.abs(y), np.minimum(X, w - X) - 4)), 'iron', seed=5); bar[..., :3] *= .8
    for on in (0, 1):
        H = np.zeros_like(x); R = np.zeros_like(x); gl = np.zeros_like(x)
        for i in range(20):
            cx = 12 + i * 24; big = i in (4, 11); d = np.abs(X - cx) + np.abs(y); H = np.maximum(H, np.maximum(0, (15 if big else 9.5) - d) * .8); gl += np.exp(-(np.hypot(X - cx, y) / (15 if big else 11)) ** 2)
            if big: R = np.maximum(R, bead(np.abs(d - 16), 2.2))
        L = [bar] + ([glow(x.shape, (240, 104, 30), gl * .55)] if on else []) + [shadow((H > 0).astype(np.float32), 1.5, 0, 1.5, .9), lit(H, mat='coal' if on else 'dark', seed=6, rough=.4), lit(R, mat='gold' if on else 'bronze', seed=7)]
        save(over(*L), OUT + f'pan-trk{on}.webp', 86)
@job
def mut():
    """карточка мутации: кожа в тонкой раме с шипами по углам, спящая и горящая"""
    w, h = 220, 150
    for on in (0, 1):
        x, y = grid(w, h); q = cut(x, y, w - 14, h - 14, 16); u, v = w / 2 - np.abs(x), h / 2 - np.abs(y); lea = lit(noise(x.shape, 4, 4) * .7, soft(q), 'hide' if on else 'leather', seed=11, rough=.7); lea[..., :3] *= .72 if on else .6
        if on: lea[..., :3] += np.array([.60, .19, .04]) * (np.exp(-np.maximum(q, 0) / 20) * soft(q - 5) * .75)[..., None]
        m = 'gold' if on else 'bronze'; b = lit(np.where(q > 0, np.minimum(np.minimum(q, np.maximum(9 - q, 0)), 3.4) * 1.3, 0), soft(np.minimum(q, 9 - q)), 'iron', seed=2); wr = lit(np.where(q > 0, bead(np.abs(q - 8.5), 2.2), 0), mat=m, seed=3)
        sp = lit(np.maximum.reduce([curve(u, v, [(15, 15), (3, 3)], 6, .6), curve(u, v, [(15, 15), (34, 34)], 5, .5), curve(u, v, bez((14, 18), (22, 30), (18, 40), (12, 44)), 3.4, .8), curve(u, v, bez((18, 14), (30, 22), (40, 18), (44, 12)), 3.4, .8)]), mat=m, seed=6); st = over(lea, fade(shadow(1 - soft(q - 9), 5, 0, 3, .8), soft(q)), b, wr, shadow(sp[..., 3], 2, 0, 1), sp); save(over(shadow(st[..., 3], 2.5, 0, 2, .8), st), OUT + f'pan-mut{on}.webp', 84)
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or JOB: t = time.time(); JOB[n](); print(n, round(time.time() - t, 1))
