"""Кузница: рельеф (карта высот) -> кованый металл, камень, кость с единым светом сверху слева.
from forge import *;  H = ring(...)+...;  img = lit(H, mask, 'gold');  save(img, 'assets/ui/x.webp')
Все размеры в пикселях готовой картинки; рисуем в SS раз крупнее и уменьшаем."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt as edt
SS = 2
# цвет тени, середины, блика; сила блика; сила шероховатости
MAT = {
    'iron':  ((10, 9, 9), (52, 47, 43), (170, 158, 142), .55, 1.0),
    'steel': ((16, 16, 18), (92, 90, 90), (226, 220, 208), .8, .6),
    'gold':  ((28, 15, 6), (134, 92, 42), (255, 224, 150), .95, .55),
    'bronze': ((18, 11, 7), (92, 62, 36), (214, 170, 110), .7, .8),
    'bone':  ((34, 24, 15), (158, 136, 100), (244, 230, 196), .35, .5),
    'stone': ((12, 11, 11), (62, 57, 53), (130, 122, 112), .12, 1.4),
    'blood': ((22, 2, 2), (110, 14, 10), (255, 120, 90), .9, .25),
    'leather': ((9, 6, 5), (46, 30, 20), (120, 84, 56), .18, 1.0),
}
def grid(w, h):
    """x, y в пикселях готовой картинки, начало в центре"""
    y, x = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32); return (x + .5) / SS - w / 2, (y + .5) / SS - h / 2
def sm(a, b, x): t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)
def bead(d, r): """полукруглый профиль: d расстояние до оси, r полуширина"""; return np.sqrt(np.clip(r * r - d * d, 0, None))
def torus(x, y, R, r): return bead(np.abs(np.hypot(x, y) - R), r)
def seg(x, y, ax, ay, bx, by):
    px, py, dx, dy = x - ax, y - ay, bx - ax, by - ay; t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); return np.hypot(px - dx * t, py - dy * t), t
def curve(x, y, pts, r0, r1=None):
    """изогнутый прут с сужением: рога, лозы, когти. pts список точек (ломаная, давайте 12+ точек)"""
    r1 = r0 if r1 is None else r1; H = np.zeros_like(x); n = len(pts) - 1
    for i in range(n):
        d, t = seg(x, y, *pts[i], *pts[i + 1]); H = np.maximum(H, bead(d, 1) * 0 + np.sqrt(np.clip((r0 + (r1 - r0) * (i + t) / n) ** 2 - d * d, 0, None)))
    return H
def bez(p0, p1, p2, p3, n=20): t = np.linspace(0, 1, n)[:, None]; p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3)); return [tuple(q) for q in (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3]
def bevel(mask, w): """скос по краю маски шириной w px"""; return np.minimum(edt(mask) / SS, w)
def noise(shape, scale, seed=0, oct=4):
    r = np.random.default_rng(seed); o = np.zeros(shape, np.float32); a = 1
    for k in range(oct):
        s = max(.6, scale * SS / 2 ** k); n = blur(r.standard_normal(shape).astype(np.float32), s, mode='wrap'); o += a * n / (n.std() + 1e-9); a *= .55
    return o / 1.4
def glyph(path_d, size, w, h):
    """маска из svg-контура 512x512 (см. src/icons.js), по центру; нужен cairosvg или fallback через chromium"""
    import cairosvg, io; s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*SS}" height="{h*SS}" viewBox="{-w/2} {-h/2} {w} {h}"><g transform="translate({-size/2} {-size/2}) scale({size/512})"><path d="{path_d}" fill="#fff"/></g></svg>'
    return np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(s.encode()))).convert('RGBA'))[..., 3] / 255.
def lit(H, mask=None, mat='iron', rough=1., seed=1, wear=1., ao=1.):
    """H высота в px, mask 0..1 (по умолчанию H>0). Возвращает float RGBA 0..1 в SS-размере"""
    lo, mid, hi, spec, rg = MAT[mat]; lo, mid, hi = (np.array(c, np.float32) / 255 for c in (lo, mid, hi))
    mask = blur((H > .02).astype(np.float32), .7) if mask is None else mask; h = H * SS + noise(H.shape, 1.1, seed) * .22 * rg * rough * SS + noise(H.shape, 7, seed + 1) * .35 * rg * rough * SS
    h = blur(h, .8); gy, gx = np.gradient(h); n = np.stack([-gx, -gy, np.full_like(h, 1.15)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array([-.48, -.68, .56]); L /= np.linalg.norm(L); hv = L + [0, 0, 1]; hv /= np.linalg.norm(hv); d = np.clip(n @ L, 0, 1); s = np.clip(n @ hv, 0, 1) ** 26; rim = np.clip(n @ np.array([.6, .7, .2]), 0, 1) ** 3
    cav = np.clip((blur(h, 5 * SS) - h) / (3 * SS), 0, 1) * ao; edge = np.clip((h - blur(h, 2.2 * SS)) / (1.4 * SS), 0, 1) * wear; g = 1 + .22 * noise(H.shape, 14, seed + 2) * min(1, rg * rough)
    c = lo + (mid - lo) * (d * 1.35 * g)[..., None]; c = c + (hi - c) * np.clip(s * spec + edge * .28 * d, 0, 1)[..., None]; c += np.array([.20, .07, .03]) * (rim * .35)[..., None]; c *= (1 - .75 * cav)[..., None]
    return np.dstack([np.clip(c, 0, 1), np.clip(mask, 0, 1)]).astype(np.float32)
def over(*ls):
    """наложить слои снизу вверх"""
    o = np.zeros_like(ls[0])
    for l in ls: a = l[..., 3:]; A = a + o[..., 3:] * (1 - a); o = np.dstack([(l[..., :3] * a + o[..., :3] * o[..., 3:] * (1 - a)) / np.maximum(A, 1e-6), A])
    return o
def shadow(alpha, r=4, dx=0, dy=3, k=.8): a = np.roll(blur(alpha, r * SS), (int(dy * SS), int(dx * SS)), (0, 1)); return np.dstack([np.zeros((*a.shape, 3), np.float32), np.clip(a * k * 1.4, 0, 1)]).astype(np.float32)
def save(img, path, q=88):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA'); w, h = im.size; a = np.asarray(im).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; im = Image.fromarray(a.astype(np.uint8)).resize((w // SS, h // SS), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); a[..., :3] = np.clip(a[..., :3] * 255 / np.maximum(a[..., 3:], 1), 0, 255); Image.fromarray(a.astype(np.uint8)).save(path, quality=q, method=6)
