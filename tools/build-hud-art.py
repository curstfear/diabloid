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

if __name__ == '__main__':
    for n in sys.argv[1:] or JOBS: JOBS[n]()
