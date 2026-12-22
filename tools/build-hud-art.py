"""Рисует оправы HUD, титула и кнопок: python3 tools/build-hud-art.py [имя ...]  ->  assets/ui/hud-*.webp
Всё в 2x от css-размера. Силуэты черепов и эмблем: game-icons.net (CC BY 3.0), остальное из формул."""
import sys, os, re, json; R0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, R0)
from forge import *
import forge
from PIL import ImageDraw, ImageFont
OUT = R0 + '/../assets/ui/hud-'; JOBS = {}; os.makedirs(R0 + '/../assets/ui', exist_ok=True)
MAT.update({
    'oldgold': ((20, 10, 4), (118, 78, 34), (255, 222, 146), 1.0, .5),
    'dark':  ((5, 4, 4), (33, 29, 27), (140, 126, 110), .5, .9),
    'face':  ((6, 5, 4), (31, 25, 21), (92, 78, 62), .12, .9),
    'hide':  ((8, 5, 4), (48, 32, 22), (130, 96, 64), .15, 1.1),
    'enamel': ((14, 1, 1), (96, 14, 9), (255, 130, 90), .55, .5),
    'steel2': ((9, 9, 12), (74, 74, 80), (222, 220, 214), .9, .5),
    'silver': ((16, 15, 18), (112, 110, 112), (246, 240, 226), .9, .4),
})
def job(f): JOBS[f.__name__.replace('_', '-')] = f; return f
def put(name, img, q=86): save(img, f'{OUT}{name}.webp', q); print(name, os.path.getsize(f'{OUT}{name}.webp') // 1024, 'KB')
ICON = None
def icon(n, size, w, h, dx=0, dy=0):
    global ICON
    ICON = ICON or json.load(open(R0 + '/../node_modules/@iconify-json/game-icons/icons.json'))['icons']
    m = glyph(' '.join(re.findall(r' d="([^"]+)"', ICON[n]['body'])), size, w, h); return np.roll(m, (int(dy * SS), int(dx * SS)), (0, 1))
def poly(w, h, pts):
    """маска многоугольника, координаты от центра"""
    im = Image.new('L', (w * SS * 2, h * SS * 2)); ImageDraw.Draw(im).polygon([((x + w / 2) * SS * 2, (y + h / 2) * SS * 2) for x, y in pts], fill=255)
    return np.asarray(im.resize((w * SS, h * SS), Image.LANCZOS)) / 255.
def puff(m, w, soft=.8, k=1.):
    """надутый рельеф из силуэта: w радиус закругления, k высота"""
    e = np.minimum(edt(m > .5) / SS, w) / w; return blur(k * w * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)), soft * SS)
def rim(m, at, r): """валик вдоль края маски на расстоянии at"""; return bead(np.abs(edt(m > .5) / SS - at), r) * (m > .3)
def horn(x, y, pts, r0, r1=1, rings=0, depth=1.6, flat=1.):
    """рог/коготь/перо: сужающийся прут, rings поперечных колец. Возвращает высоту и маску"""
    H = np.zeros_like(x); n = len(pts) - 1; m = np.zeros_like(x)
    for i in range(n):
        d, t = seg(x, y, *pts[i], *pts[i + 1]); u = (i + t) / n; r = r0 + (r1 - r0) * u ** .85; h = np.sqrt(np.clip(r * r - d * d, 0, None)) * flat
        if rings: h = np.where(h > 0, h - depth * np.exp(-((u * rings % 1) - .5) ** 2 / .03) * (r / r0) * (u < .9), h)
        H = np.maximum(H, h); m = np.maximum(m, np.clip((r - d) * SS + .5, 0, 1))
    return np.clip(H, 0, None), m
def metal(H, m=None, mat='oldgold', rough=.45, seed=1, **k): return lit(H, m, mat, rough=rough, seed=seed, **k)
def tint(im, col, a):
    """подмешать цвет: a карта 0..1"""; o = im.copy(); o[..., :3] = o[..., :3] * (1 - a[..., None]) + np.array(col, np.float32) / 255 * a[..., None]; return o
def dim(im, k): o = im.copy(); o[..., :3] *= k if np.isscalar(k) else k[..., None]; return o
def cut(im, m): o = im.copy(); o[..., 3] *= m; return o
def light(shape, col, a): return np.dstack([np.ones((*shape, 3), np.float32) * np.array(col, np.float32) / 255, np.clip(a, 0, 1)]).astype(np.float32)
def stack(*ls, r=2.5, dy=2, k=.75):
    """слои снизу вверх, под каждым тень на предыдущие"""
    o = None
    for l in ls: o = over(shadow(l[..., 3], r, 1, dy, k), l) if o is None else over(o, shadow(l[..., 3], r, 1, dy, k), l)
    return o
def mir(im): return im[:, ::-1]
def two(x, y, f): """симметричная пара"""; return [f(s) for s in (-1, 1)]

# ---- кнопки: три части, крайние 52 px не тянутся ----
def plate(kind):
    w, h = 260, 100; x, y = grid(w, h); X, Y = w / 2 - 3, h / 2 - 5
    half = [(-X + 16, -Y), (-X + 15, -Y + 9), (-X + 7, -Y + 16), (-X + 8, -Y + 27), (-X, 0)]; L = half + [(a, -b) for a, b in half[-2::-1]]; m = poly(w, h, L + [(-a, b) for a, b in L[::-1]])
    e = edt(m > .5) / SS; g = {'red': 'oldgold', 'q': 'steel2'}.get(kind, 'oldgold'); f = {'red': 'enamel', 'q': 'face'}.get(kind, 'hide')
    base = metal(bevel(m, 4) * .9, m, 'dark', .7); inner = np.clip(e - 10, 0, 1); face = metal(np.minimum(np.clip(e - 10, 0, None), 5) * .5, inner, f, .55 if kind == 'red' else .8, 3)
    v = np.clip(1.28 - np.abs(y + 10) / 62, .35, 1.3) * (.72 + .28 * sm(0, 22, e)); face = dim(face, v)
    if kind == 'red': face = tint(face, (190, 40, 18), .22 * np.exp(-((y - 16) / 20) ** 2) * inner)
    gold = metal(rim(m, 5.2, 2.7) + rim(m, 10.6, 1.1), None, g, .4, 5); s = []
    for q in (-1, 1):
        cx = q * (X - 25); d = np.abs(x - cx) * 1.25 + np.abs(y); s.append(metal(np.clip(10 - d, 0, 7) * .8, None, g, .2, 6))
        for t in (-1, 1): s.insert(0, metal(horn(x, y, bez((cx + q * 1, t * 7), (cx + q * 9, t * 17), (cx - q * 2, t * 32), (cx - q * 20, t * 27)), 2.6, .8)[0], None, g, .2, 7))
    o = stack(over(base, face), gold, r=1.8, dy=1.5, k=.7); o = stack(o, *s, r=1.6, dy=1.5, k=.7)
    if kind != 'q': o = over(o, *[light(x.shape, (255, 120, 60) if kind == 'red' else (255, 190, 90), .85 * np.exp(-((x - q * (X - 25)) ** 2 + y ** 2) / 9)) for q in (-1, 1)])
    return dim(o, .8) if kind == 'q' else o
@job
def btn(): put('btn', plate('')); put('btn-red', plate('red')); put('btn-q', plate('q'))

# ---- шары: 2x от 150x140, стекло радиусом 40 css, центр сдвинут на GY ----
def feather(x, y, pts, r0):
    """перо: плоский клинок с хребтом и бороздками"""
    H = np.zeros_like(x); n = len(pts) - 1
    for i in range(n):
        d, t = seg(x, y, *pts[i], *pts[i + 1]); u = (i + t) / n; r = r0 * (.62 + .5 * np.sin(np.pi * u ** .8)) * np.sqrt(np.clip(1 - u ** 5, 0, 1)); q = np.clip(1 - d / np.maximum(r, .1), 0, 1)
        H = np.maximum(H, (q > 0) * (np.minimum(q * 4, 1) * 2.2 + 3.4 * np.exp(-(d / 1.6) ** 2) * (u < .93) + .5 * np.sin(d * 2.6 + u * 26) * (q > .15)))
    return blur(H, .7)
GW, GH, GY = 300, 280, -4
def orb_ring(x, y, hue):
    r = np.hypot(x, y); a = np.arctan2(y, x)
    notch = 1.3 * np.clip(np.cos(a * 36) * 4, -1, 1); base = metal(bead(np.abs(r - 91), 10) * .8 + notch * (np.abs(r - 91) < 6), None, 'dark', .8)
    g = metal(bead(np.abs(r - 81), 2.7) + bead(np.abs(r - 101), 2.2), None, 'oldgold', .4, 4)
    return stack(base, g, r=2)
def talon(x, y, a, L=30, w=8, R=99, mat='steel2'):
    """коготь, впившийся в стекло: a угол, L длина внутрь"""
    c, s = np.cos(a), np.sin(a); p = lambda r, t: (c * r - s * t, s * r + c * t); H, m = horn(x, y, bez(p(R + 7, -2), p(R + 2, 9), p(R - L * .7, 9), p(R - L, -1)), w, .7, 0)
    u, v = (x * c + y * s) - R - 2, -x * s + y * c; k = metal(puff(np.clip((9 - np.abs(u) * 1.1 - np.abs(v) * .62) * SS, 0, 1), 6), None, 'oldgold', .4, 9)
    return stack(metal(H * 1.1, m, mat, .5, 8), k, r=2.4)
@job
def orb_hp():
    x, y = grid(GW, GH); y = y - GY; L = [orb_ring(x, y, 0)]
    for s in (1, -1):
        if s < 0:  # внутренняя сторона упирается в перемычку, большой рог только снаружи
          H, m = horn(x, y, bez((s * 22, 100), (s * 128, 122), (s * 160, 40), (s * 128, -30), 30), 11, 1, 11, 1.6); L.append(dim(metal(H, m, 'bone', .6, 22), .5))
          H, m = horn(x, y, bez((s * 14, 88), (s * 92, 122), (s * 152, 14), (s * 104, -104), 34), 20, 1, 13, 2.4); b = metal(H, m, 'bone', .6, 12); u = sm(-90, 80, y); b = dim(b, .42 + .5 * (1 - u) * 1.0 + .06); L.append(b)
        H, m = horn(x, y, bez((s * 30, 96), (s * 62, 118), (s * 92, 104), (s * 104, 70)), 8, .8, 7, 1.4); L.append(dim(metal(H, m, 'bone', .5, 13), .62))
        L.append(talon(x, y, -np.pi / 2 + s * .62, 27, 7.5))
    L.append(talon(x, y, -np.pi / 2, 34, 9))
    m = icon('daemon-skull', 78, GW, GH, 0, 78 + GY); dark = blur(((np.abs(x) / 30) ** 2 + ((y - 82) / 33) ** 2 < 1).astype(np.float32), 1.2)
    back = metal(puff(dark > .5, 12) * .5, dark, 'dark', .3); sk = metal(puff(m, 8, .9) + puff(m, 2.5, .5) * .7, m, 'bone', .5, 15); sk = dim(sk, .55 + .45 * sm(118, 60, y))
    o = stack(*L, back, sk, r=3, dy=2.5)
    for s in (-1, 1): d = ((x - s * 12.5) ** 2 + (y - 79) ** 2); o = over(o, light(x.shape, (255, 60, 16), .8 * np.exp(-d / 46)), light(x.shape, (255, 214, 120), np.exp(-d / 7)))
    put('orb-hp', o)
@job
def orb_mp():
    x, y = grid(GW, GH); y = y - GY; L = [orb_ring(x, y, 1)]
    for s in (-1, 1):
        T = [(116, -108), (131, -78), (138, -47), (139, -17), (135, 10), (130, 34), (116, 56), (98, 76)]
        for k, t in enumerate(T if s > 0 else []):                              # маховые: от верхнего длинного к нижнему
            a = np.radians(6 + k * 9); p = (np.cos(a) * 93, np.sin(a) * 93); c = [(s * u, v) for u, v in bez(p, (p[0] + 16 - k, p[1] - 6), (t[0] + 3, p[1] + (t[1] - p[1]) * .5), t)]; L.append(dim(metal(feather(x, y, c, 10 - k * .35), None, 'silver', .35, 20 + k), .7 + .04 * k))
        H, m = horn(x, y, bez((s * 10, 98), (s * 58, 108), (s * 98, 78), (s * 101, 8), 26), 7, 3, 16, 1.6); L.append(metal(H, m, 'oldgold', .4, 14))
        L.append(metal(puff(np.clip((5 - np.hypot(x - s * 101, y - 4)) * SS, 0, 1), 8), None, 'oldgold', .3, 31))
        L.append(talon(x, y, -np.pi / 2 + s * .55, 22, 5.5, mat='oldgold'))
    # навершие: камень в золотом гнезде
    d = np.hypot(x, (y + 97) * .82); L.append(metal(bead(np.abs(d - 11), 3.4) + (np.clip(9 - np.abs(x) * 1.6 - np.abs(y + 117) * .8, 0, 6)), None, 'oldgold', .3, 40)); gem = dim(metal(puff(np.clip((9 - d) * SS, 0, 1), 9), None, 'steel2', .1), .5)
    # шлем ангела
    hm = np.maximum(poly(GW, GH, [(a, b + GY) for a, b in [(0, 46), (13, 52), (22, 66), (23, 84), (16, 100), (0, 121), (-16, 100), (-23, 84), (-22, 66), (-13, 52)]]), 0); hm = blur(hm, 1.6); hm = np.clip((hm - .5) * 5 + .5, 0, 1)
    slit = np.maximum(poly(GW, GH, [(a, b + GY) for a, b in [(-17, 74), (-3, 80), (-2.6, 108), (2.6, 108), (3, 80), (17, 74), (15, 84), (5, 88), (4, 104), (-4, 104), (-5, 88), (-15, 84)]]), 0)
    H = puff(hm, 17, 1.2) * 1.15 + bead(np.abs(edt(hm > .5) / SS - 3), 2) * .8; helm = metal(H - 4 * blur(slit, 1), hm, 'silver', .3, 41); helm = dim(helm, .95 - .85 * blur(slit, .6)); crest = metal(horn(x, y, bez((0, 78), (0, 66), (0, 50), (0, 38)), 4.5, 1)[0] + rim(hm, 1.8, 2), None, 'oldgold', .3, 42)
    o = stack(*L, helm, crest, r=2.6, dy=2.2); o = over(o, gem, light(x.shape, (40, 110, 255), .62 * np.clip((9 - d) * SS, 0, 1)), light(x.shape, (190, 225, 255), .9 * np.exp(-((x + 3) ** 2 + (y + 100) ** 2) / 6)))
    for s in (-1, 1): d = ((x - s * 10) ** 2 * .5 + (y - 80) ** 2 * 1.3); o = over(o, light(x.shape, (50, 130, 255), .85 * np.exp(-d / 26)), light(x.shape, (220, 240, 255), np.exp(-d / 4)))
    put('orb-mp', o)

def gothic(x, y, cx, yb, w, h):
    """стрельчатая арка: низ yb, полуширина w, высота h"""
    R = w * 1.7; ys = yb - h + np.sqrt(R * R - (R - w) ** 2); X = np.abs(x - cx); up = np.hypot(X + R - w, y - ys); return np.where(y > ys, (X < w), up < R) * (y < yb) * 1.
def stud(x, y, cx, cy, r, mat='oldgold', seed=3): return metal(puff(np.clip((r - np.hypot(x - cx, y - cy)) * SS, 0, 1), r), None, mat, .3, seed)
def rhomb(x, y, cx, cy, a, b, h=6, mat='oldgold', seed=6): return metal(np.clip(1 - np.abs(x - cx) / a - np.abs(y - cy) / b, 0, 1) * h, None, mat, .2, seed)
def ruby(x, y, cx, cy, r, col=(200, 20, 10)):
    d = np.hypot(x - cx, y - cy); g = tint(metal(puff(np.clip((r - d) * SS, 0, 1), r), None, 'steel2', .1), col, np.full(x.shape, .6)); return over(g, light(x.shape, (255, 210, 180), .9 * np.exp(-((x - cx + r * .35) ** 2 + (y - cy + r * .4) ** 2) / (r * .5))))
def polar(x, y, a): c, s = np.cos(a), np.sin(a); return x * c + y * s, -x * s + y * c
def spike(x, y, a, R, L, w, h=6, mat='steel2', seed=8):
    """огранённый шип наружу от окружности R"""
    u, v = polar(x, y, a); t = (u - R) / L; k = np.clip(1 - np.abs(v) / np.maximum(w * (1 - t), .1), 0, 1) * (t > 0) * (t < 1); return metal(k * h * (1 - t * .6), None, mat, .3, seed)

@job
def bridge():
    w, h = 292, 156; x, y = grid(w, h); top = -52 + 13 * np.abs(np.abs(x) - 48) / 48 * 1.; body = ((y > top) & (y < 66)).astype(np.float32); body = np.clip(blur(body, .8), 0, 1)
    A = np.maximum(gothic(x, y, -48, 36, 38, 82), gothic(x, y, 48, 36, 38, 82)); e = edt(A < .5) / SS; stone = metal(bevel(body > .5, 5), body, 'iron', 1.3, 2); stone = dim(stone, .5 + .4 * sm(70, -50, y))
    rec = np.dstack([np.zeros((*x.shape, 3), np.float32) + np.array([.05, .036, .028]) * (1 + 1.6 * np.exp(-((np.abs(x) - 48) ** 2 + (y - 0) ** 2) / 900))[..., None], A]); L = [over(stone, rec.astype(np.float32))]
    L.append(metal(bead(np.abs(e - 3), 3.4) * (y < 36) * (A < .5), None, 'oldgold', .4, 4)); ed = edt(body > .5) / SS; L.append(metal(bead(np.abs(ed - 4), 2.4) * (y < 20), None, 'oldgold', .4, 5))
    L.append(metal((np.abs(y - 52) < 15) * np.minimum(6, 15.5 - np.abs(y - 52)) * 1., None, 'dark', .8, 9)); L.append(metal(bead(np.abs(y - 38), 2.6) + bead(np.abs(y - 67), 2.6), None, 'oldgold', .4, 7))
    for q in (-1, 1): L.append(metal(bead(np.abs(np.maximum(np.abs(x - q * 48) - 34, np.abs(y - 52) - 7)), 1.7), None, 'oldgold', .3, 7)); L.append(rhomb(x, y, q * 48, -66 + 4, 8, 15, 8))
    L.append(metal(horn(x, y, [(0, 34), (0, 0), (0, -30)], 6, 5)[0], None, 'dark', .6, 11)); m = icon('horned-reptile', 52, w, h, 0, -36); L.append(metal(puff(m, 6), m, 'oldgold', .4, 12)); L.append(rhomb(x, y, 0, 52, 8, 13, 7))
    put('bridge', stack(*L, r=2, dy=2))
@job
def sk():
    x, y = grid(152, 152); r = np.hypot(x, y); a = np.arctan2(y, x); L = [metal(bead(np.abs(r - 54), 9) * .8 + .9 * np.sign(np.cos(a * 24)) * (np.abs(r - 54) < 5), None, 'dark', .8)]
    for k in range(4): L.insert(0, spike(x, y, np.pi / 4 + k * np.pi / 2, 56, 17, 9))
    L.append(metal(bead(np.abs(r - 47), 2.9) + bead(np.abs(r - 61.5), 1.9), None, 'oldgold', .35, 4))
    for k in range(4): q = np.pi / 4 + k * np.pi / 2; L.append(stud(x, y, 55 * np.cos(q), 55 * np.sin(q), 5))
    put('sk', stack(*L, r=2))
@job
def atk():
    x, y = grid(280, 280); r = np.hypot(x, y); a = np.arctan2(y, x); L = []
    for k in range(8):
        q = k * np.pi / 4 + .12; c, s = np.cos(q), np.sin(q); P = lambda R, t: (c * R - s * t, s * R + c * t); long = k % 2 == 1
        H, m = horn(x, y, bez(P(92, -4), P(108, -4), P(118 if long else 110, 4), P(127 if long else 116, 24 if long else 17)), 11 if long else 8, .8, 6, 1.2); L.append(metal(H, m, 'bone' if long else 'steel2', .5, 20 + k)); L[-1] = dim(L[-1], .72 if long else .9)
    L.append(metal(bead(np.abs(r - 88), 14) * .75 + 1.1 * np.sign(np.cos(a * 32)) * (np.abs(r - 89) < 7), None, 'dark', .8)); L.append(metal(bead(np.abs(r - 77), 4) + bead(np.abs(r - 101), 2.8) + bead(np.abs(r - 82.5), 1.2), None, 'oldgold', .35, 4))
    for k in range(4): L.append(talon(x, y, np.pi / 4 + k * np.pi / 2 + .12, 32, 8, 92, 'bone'))
    for k in range(4): q = k * np.pi / 2; cx, cy = 90 * np.cos(q), 90 * np.sin(q); L += [stud(x, y, cx, cy, 10), ruby(x, y, cx, cy, 6)]
    put('atk', stack(*L, r=2.6))
@job
def lock():
    x, y = grid(132, 132); L = []
    for q in (.72, np.pi - .72):
        u, v = polar(x, y, q); P = 13
        for off, flat in ((0, 1), (P, 0)):
            uu = (u + off + P) % (2 * P) - P; lim = np.abs(u) < 54
            if flat: d = np.abs(np.hypot(np.clip(np.abs(uu) - 4.5, 0, None), v) - 5.2); L.append(metal(bead(d, 2.4) * lim, None, 'steel2', .5, 5))
            else: d = np.hypot(np.clip(np.abs(uu) - 7, 0, None), v); L.append(metal(bead(d, 2.6) * lim, None, 'steel2', .5, 6))
    L.append(metal(bead(np.abs(np.where(y < -8, np.hypot(x, y + 8), np.abs(x)) - 10), 3.2) * (y < 4) * (y > -22), None, 'steel2', .4, 7)); m = poly(132, 132, [(-17, -2), (17, -2), (19, 4), (15, 20), (0, 26), (-15, 20), (-19, 4)]); L.append(metal(puff(m, 5), m, 'iron', .8, 8)); L.append(metal(rim(m, 2.4, 1.9), None, 'oldgold', .3, 9))
    o = stack(*L, r=2); o = over(o, light(x.shape, (0, 0, 0), np.clip((3.6 - np.hypot(x, y - 8)) * 2, 0, 1) + np.clip((1.8 - np.abs(x)) * 2, 0, 1) * (y > 8) * (y < 17))); put('lock', dim(o, .92))
@job
def stick():
    x, y = grid(272, 272); r = np.hypot(x, y); a = np.arctan2(y, x); base = metal(np.minimum(np.clip(19 - np.abs(r - 108), 0, None), 5) - 1.4 * (np.abs(np.cos(a * 6 + np.pi / 2)) < .05), np.clip((19 - np.abs(r - 108)) * SS, 0, 1), 'stone', 1.2, 3); base = dim(base, .8); rn = np.zeros_like(x)
    RU = ['0-8,0 8;0-8,6-3;6-3,0 2', '-4 8,-4-8;-4-8,5 0;5 0,-4 4', '0 8,0-8;0-8,-6-1;0-8,6-1', '-5 8,-5-8;5 8,5-8;-5-3,5 3', '5-8,-4 0;-4 0,5 8', '0 8,0-8;-6-4,6 4', '-5 8,-5-8;-5-8,5-3;5-3,-5 1;-5 1,5 8', '-6-8,6 8;6-8,-6 8', '0 8,0-8;0 0,-6-7;0 0,6-7', '-4 8,-4-8;-4-7,5-1;-4 0,5 6', '0-8,6 0;6 0,0 8;0 8,-6 0;-6 0,0-8', '-5 8,0-8;0-8,5 8']
    for k, R in enumerate(RU):
        q = k * np.pi / 6; cx, cy = 108 * np.cos(q), 108 * np.sin(q); u, v = polar(x - cx, y - cy, q + np.pi / 2)
        for sgm in R.split(';'):
            n = [tuple(map(float, re.findall(r'-?\d+', t))) for t in sgm.split(',')]; d, _ = seg(u, v, *n[0], *n[1]); rn = np.maximum(rn, np.clip((1.7 - d) * SS, 0, 1))
    base = dim(base, 1 - .75 * rn); base = over(base, light(x.shape, (255, 150, 60), blur(rn, 3) * .35), light(x.shape, (255, 186, 96), blur(rn, .6) * .75)); g = metal(bead(np.abs(r - 90), 3) + bead(np.abs(r - 127), 2.6), None, 'steel2', .5, 5); L = [base, dim(g, .8)]
    for k in range(4): q = np.pi / 12 + k * np.pi / 2; L.append(rhomb(*[*polar(x, y, q)], 108, 0, 22, 7, 7, 'oldgold'))
    put('stick', stack(*L, r=2))
@job
def knob():
    x, y = grid(124, 124); r = np.hypot(x, y); m = icon('death-skull', 58, 124, 124, 0, 1); dome = metal(28 * np.sqrt(np.clip(1 - (r / 60) ** 2, 0, 1)), np.clip((56 - r) * SS, 0, 1), 'dark', .8, 3)
    L = [dome, metal(bead(np.abs(r - 52), 5) + bead(np.abs(r - 43), 1.6), None, 'steel2', .5, 4)] + [stud(x, y, 52 * np.cos(q), 52 * np.sin(q), 4.6) for q in np.arange(8) * np.pi / 4 + np.pi / 8] + [dim(metal(puff(m, 9) + puff(m, 3) * .5, m, 'bone', .5, 6), .8)]; put('knob', stack(*L, r=2.4))
@job
def mm():
    x, y = grid(300, 300); r = np.hypot(x, y); a = np.arctan2(y, x); L = []
    for k in range(8):
        q = k * np.pi / 4; L.append(spike(x, y, q, 116, 30 if k % 2 == 0 else 20, 12 if k % 2 == 0 else 9, 8))
        if k % 2 == 0:
            for s in (-1, 1): c, n = np.cos(q), np.sin(q); P = lambda R, t: (c * R - n * t * s, n * R + c * t * s); H, m = horn(x, y, bez(P(112, 18), P(124, 22), P(134, 18), P(137, 8)), 5, .8); L.append(metal(H, m, 'oldgold', .3, 5))
    L.append(metal(bead(np.abs(r - 112), 11) * .8 + 1. * np.sign(np.cos(a * 40)) * (np.abs(r - 113) < 5), None, 'dark', .8)); L.append(metal(bead(np.abs(r - 103), 3.2) + bead(np.abs(r - 121), 2.2), None, 'oldgold', .35, 4))
    for k in range(8): q = k * np.pi / 4; cx, cy = 112 * np.cos(q), 112 * np.sin(q); L.append(stud(x, y, cx, cy, 8 if k % 2 == 0 else 5)); k % 2 or L.append(ruby(x, y, cx, cy, 4.6))
    put('mm', stack(*L, r=2.2))
@job
def slot():
    w = 112; x, y = grid(w, w); Q = 48; c = 12; m = poly(w, w, [(-Q + c, -Q), (Q - c, -Q), (Q, -Q + c), (Q, Q - c), (Q - c, Q), (-Q + c, Q), (-Q, Q - c), (-Q, -Q + c)]); e = edt(m > .5) / SS; fr = metal(bevel(m, 5) * (1 - sm(9, 13, e)) * .9, m, 'iron', .9, 2); inn = np.clip(e - 11, 0, 1)
    rec = np.dstack([np.array([.115, .085, .062], np.float32) * (1.25 * np.exp(-(x * x + y * y) / 900) + .28)[..., None], inn]).astype(np.float32); L = [over(dim(fr, .85), rec), metal(rim(m, 11.5, 2.3) + rim(m, 2.2, 1.4), None, 'oldgold', .35, 4)] + [rhomb(x, y, sx * 38, sy * 38, 9, 9, 6) for sx in (-1, 1) for sy in (-1, 1)]; put('slot', stack(*L, r=1.8, dy=1.5))
@job
def lv():
    w = 140; x, y = grid(w, w); R = 60; k = 8; pts = []
    for q in range(4):
        c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]; c2, s2 = [(1, 0), (0, 1), (-1, 0), (0, -1)][(q + 1) % 4]; pts += [(c * R, s * R), (c * R * .8 + c2 * k * .6, s * R * .8 + s2 * k * .6), (c * R * .5 + c2 * R * .5 - 0, s * R * .5 + s2 * R * .5), (c2 * R * .8 + c * k * .6, s2 * R * .8 + s * k * .6)]
    m = poly(w, w, pts); e = edt(m > .5) / SS; inn = np.clip(e - 10, 0, 1); en = metal(np.minimum(np.clip(e - 10, 0, None), 8) * .6, inn, 'enamel', .5, 3); en = dim(en, .3 + .7 * np.exp(-(x * x + y * y) / 700))
    L = [spike(x, y, q * np.pi / 2 + np.pi / 4, 38, 18, 9) for q in range(4)] + [over(metal(bevel(m, 6), m, 'dark', .8), en), metal(rim(m, 4, 2.4) + rim(m, 10, 1.6), None, 'oldgold', .35, 4)] + [stud(x, y, cx, cy, 5) for cx, cy in ((0, -R + 3), (0, R - 3), (R - 3, 0), (-R + 3, 0))]; put('lv', stack(*L, r=2))
@job
def boss():
    w, h = 760, 112; x, y = grid(w, h); X = np.abs(x); Y = y + 6; L = []
    body = poly(w, h, [(-322, -24), (-300, -21), (300, -21), (322, -24), (330, -10), (372, -6), (330, 2), (318, 20), (230, 20), (214, 34), (-214, 34), (-230, 20), (-318, 20), (-330, 2), (-372, -6), (-330, -10)]); win = ((X < 304) & (np.abs(Y + 1) < 11.5)) * 1.; thin = ((X < 200) & (np.abs(Y - 26) < 3.6)) * 1.; hole = blur(np.maximum(win, thin), .5); e = edt(np.maximum(win, thin) < .5) / SS
    L.append(cut(metal(bevel(body, 7), body, 'dark', .8, 2), 1 - hole)); L.append(cut(metal(bead(np.abs(e - 2.2), 2.6) + rim(body, 2.4, 1.7), None, 'oldgold', .35, 4), 1 - hole))
    for s in (-1, 1):
        H, m = horn(x, y, bez((s * 306, -20), (s * 316, -44), (s * 340, -50), (s * 362, -38)), 9, .8, 8, 1.3); L.append(dim(metal(H, m, 'bone', .5, 6), .75)); H, m = horn(x, y, bez((s * 306, 10), (s * 318, 34), (s * 336, 38), (s * 352, 28)), 8, .8, 7, 1.2); L.append(dim(metal(H, m, 'bone', .5, 7), .65))
        L.append(rhomb(x, y, s * 334, -10, 40, 11, 9, 'steel2')); L.append(stud(x, y, s * 314, -7, 9)); L.append(ruby(x, y, s * 314, -7, 5.4))
        for k in range(3): H, m = horn(x, y, bez((s * 22, -10 + k * 12), (s * (52 - k * 5), -20 + k * 14), (s * (76 - k * 12), -30 + k * 22), (s * (92 - k * 16), -36 + k * 34)), 6, .7); L.append(metal(H, m, 'oldgold', .35, 9 + k))
    m = icon('daemon-skull', 82, w, h, 0, 1); bk = np.clip((1 - (x / 31) ** 2 - ((y - 4) / 36) ** 2) * 14, 0, 1); L.append(metal(puff(bk, 9) * .5, bk, 'dark', .4)); sk = metal(puff(m, 8, .9) + puff(m, 2.5, .5) * .7, m, 'bone', .5, 15); o = stack(*L, sk, r=2.4)
    for s in (-1, 1): d = (x - s * 13) ** 2 + (y - 2) ** 2; o = over(o, light(x.shape, (255, 60, 16), .85 * np.exp(-d / 46)), light(x.shape, (255, 220, 130), np.exp(-d / 7)))
    put('boss', o)
@job
def rail():
    w, h = 240, 36; x, y = grid(w, h); win = ((np.abs(x) < 92) & (np.abs(y) < 5.5)) * 1.; body = np.clip(blur(((np.abs(y) < 13) & (np.abs(x) < 108)) * 1., .6), 0, 1); hole = blur(win, .4); e = edt(win < .5) / SS
    L = [cut(metal(bevel(body, 5), body, 'dark', .5, 2), 1 - hole), cut(metal(bead(np.abs(e - 2), 2.3) + bead(np.abs(np.abs(y) - 12), 1.5) * (np.abs(x) < 106), None, 'oldgold', .1, 4), 1 - hole)]
    for s in (-1, 1): L += [rhomb(x, y, s * 104, 0, 15, 17, 9), ruby(x, y, s * 104, 0, 4.5)]
    put('rail', stack(*L, r=1.4, dy=1))
def scrolls(x, y, W, k=1.):
    L = []
    for s in (-1, 1):
        L.append(metal(horn(x, y, [(s * 20 * k, 0), (s * W * .5, 0), (s * W, 0)], 2.6, .5)[0], None, 'oldgold', .3, 4))
        for t in (-1, 1): L.append(metal(horn(x, y, bez((s * 18 * k, 0), (s * 46 * k, t * 18 * k), (s * 78 * k, t * 12 * k), (s * 70 * k, t * 4 * k)), 2.8, .8)[0], None, 'oldgold', .3, 5)); L.append(metal(horn(x, y, bez((s * 62 * k, 0), (s * 84 * k, t * 11 * k), (s * 112 * k, t * 9 * k), (s * 126 * k, t * 2 * k)), 2.2, .6)[0], None, 'oldgold', .3, 6))
        L.append(rhomb(x, y, s * 134 * k, 0, 8, 5, 4))
    return L
@job
def rule():
    x, y = grid(560, 44); put('rule', stack(*scrolls(x, y, 272, .9), rhomb(x, y, 0, 0, 17, 17, 10), ruby(x, y, 0, 0, 5.5), r=1.6, dy=1.5))
@job
def ban():
    x, y = grid(760, 104); L = scrolls(x, y + 0, 374, 1.35)
    for s in (-1, 1):
        for k in range(4): H, m = horn(x, y, bez((s * 14, 6 - k * 5), (s * (50 - k * 4), 2 - k * 9), (s * (78 - k * 10), -6 - k * 11), (s * (100 - k * 18), -22 - k * 8)), 6.5, .7); L.append(dim(metal(H, m, 'steel2', .4, 9 + k), .9))
    m = icon('daemon-skull', 84, 760, 104, 0, 2); bk = np.clip((1 - (x / 32) ** 2 - ((y - 5) / 36) ** 2) * 14, 0, 1); L.append(metal(puff(bk, 9) * .5, bk, 'dark', .4)); sk = metal(puff(m, 8, .9) + puff(m, 2.5, .5) * .7, m, 'oldgold', .4, 15); o = stack(*L, sk, r=2.2)
    for s in (-1, 1): d = (x - s * 13) ** 2 + (y - 3) ** 2; o = over(o, light(x.shape, (255, 70, 20), .9 * np.exp(-d / 46)), light(x.shape, (255, 225, 140), np.exp(-d / 7)))
    put('ban', o)
@job
def tablet():
    w = 176; x, y = grid(w, w); Q = 80; c = 13; m = poly(w, w, [(-Q + c, -Q), (Q - c, -Q), (Q - c, -Q + c), (Q, -Q + c), (Q, Q - c), (Q - c, Q - c), (Q - c, Q), (-Q + c, Q), (-Q + c, Q - c), (-Q, Q - c), (-Q, -Q + c), (-Q + c, -Q + c)]); e = edt(m > .5) / SS; f = dim(metal(bevel(m, 3), m, 'hide', .9, 3), .3 + .42 * np.exp(-(e / 14) ** 2)); f[..., 3] *= .95
    L = [f, metal(rim(m, 3, 2.3) + rim(m, 8, .9), None, 'oldgold', .3, 4)] + [rhomb(x, y, sx * 69, sy * 69, 10, 10, 7) for sx in (-1, 1) for sy in (-1, 1)]; put('tablet', stack(*L, r=1.8, dy=1.5))
@job
def logo():
    b = R0 + '/../assets/fonts/grenze-gotisch-latin-700-normal.woff2'
    w, h = 960, 300; x, y = grid(w, h); ft = ImageFont.truetype(b, 268 * SS); im = Image.new('L', (w * SS, h * SS)); d = ImageDraw.Draw(im); bb = d.textbbox((0, 0), 'Diabloid', font=ft); d.text(((w * SS - bb[2] - bb[0]) / 2, (h * SS - bb[3] - bb[1]) / 2 - 10 * SS), 'Diabloid', font=ft, fill=255); m = np.asarray(im) / 255.; e = edt(m > .5) / SS; out = np.clip(9 - edt(m < .5) / SS, 0, 9) * (m < .5) + 9 * (m >= .5)
    back = metal(np.minimum(out, 5), np.clip(blur((out > .5) * 1., .7), 0, 1), 'dark', .8, 2); H = np.minimum(e, 9) * 1.25 - 1.7 * np.exp(-((e - 6.2) / 1.3) ** 2); g = metal(H, m, 'gold', .6, 5, wear=1.6); v = sm(-30, 118, y); n = noise(x.shape, 9, 77, 5)
    g = tint(g, (255, 226, 150), .34 * sm(50, -110, y) * g[..., 0]); hot = np.clip(v * 1.15 + n * .16 - .28, 0, 1); g = tint(g, (206, 40, 8), hot * .66); o = over(back, g); cr = np.exp(-(noise(x.shape, 16, 31, 5) / .055) ** 2) * m * sm(-70, 60, y) * sm(1, 5, e); o = over(o, light(x.shape, (255, 110, 24), blur(cr, 1.6) * .8), light(x.shape, (255, 226, 130), cr * .85))
    gl = blur(out / 9, 16 * SS); o = over(light(x.shape, (190, 44, 8), gl * .55 * sm(-120, 90, y)), shadow(back[..., 3], 5, 0, 5, .9), o); put('logo', o, 84)
def medal(name, ico, size):
    w = 216; x, y = grid(w, w); r = np.hypot(x, y); a = np.arctan2(y, x); L = []
    for k in range(4):
        q = k * np.pi / 2; L.append(spike(x, y, q, 84, 22, 13, 9, 'oldgold')); q += np.pi / 4; c, n = np.cos(q), np.sin(q)
        for s in (-1, 1): P = lambda R, t: (c * R - n * t * s, n * R + c * t * s); H, m = horn(x, y, bez(P(84, 26), P(98, 26), P(106, 14), P(102, 2)), 6, 1.2); L.append(metal(H, m, 'steel2', .4, 6))
        L.append(stud(x, y, c * 100, n * 100, 5.5))
    L.append(metal(bead(np.abs(r - 80), 13) * .75 + 1.1 * np.sign(np.cos(a * 32)) * (np.abs(r - 81) < 6), None, 'dark', .8)); disc = np.clip((70 - r) * SS, 0, 1); dk = metal(6 * np.sqrt(np.clip(1 - (r / 72) ** 2, 0, 1)) + .5 * np.cos(a * 24) * sm(20, 60, r), disc, 'enamel', .7, 3); L.append(dim(dk, .35 + .75 * np.exp(-((x + 8) ** 2 + (y + 14) ** 2) / 1900))); L.append(metal(bead(np.abs(r - 70), 3.8) + bead(np.abs(r - 91), 2.6), None, 'oldgold', .35, 4))
    m = icon(ico, size, w, w); L.append(metal(puff(m, 7) + puff(m, 2.4) * .7, m, 'silver', .5, 9)); put(name, stack(*L, r=3, dy=3))
@job
def medal_war(): medal('medal-war', 'battered-axe', 100)
@job
def medal_ran(): medal('medal-ran', 'crossbow', 100)
@job
def medal_mag(): medal('medal-mag', 'wizard-staff', 100)

if __name__ == '__main__':
    for n in sys.argv[1:] or JOBS:
        try: JOBS[n]()
        except Exception as e: import traceback; print('!!', n); traceback.print_exc()
