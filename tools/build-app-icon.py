"""Иконка игры: рогатый череп с горящими глазницами. python3 tools/build-app-icon.py -> assets/icon-512.png, icon-192.png
Всё важное лежит в круге радиусом 205: телефон может обрезать края."""
import os, sys; R0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, R0)
from forge import *
W = 512; x, y = grid(W, W); y = y - 26; ax = np.abs(x); S2 = x.shape
MAT['skull'] = ((16, 8, 7), (136, 106, 74), (250, 226, 184), .5, .8); MAT['horn'] = ((10, 6, 6), (66, 46, 38), (214, 168, 120), .75, .8)
def ell(cx, cy, rx, ry, h, a=0.): u, v = ax - cx, y - cy; c, s = np.cos(a), np.sin(a); u, v = u * c + v * s, -u * s + v * c; return h * np.sqrt(np.clip(1 - (u / rx) ** 2 - (v / ry) ** 2, 0, 1)), (u / rx) ** 2 + (v / ry) ** 2
def smax(a, b, k=9): return np.logaddexp(a / k, b / k) * k
def rod(pts, r0, r1): # ax: зеркально
    return curve(ax, y, pts, r0, r1)
def horn():
    P = bez((62, -66), (206, -62), (214, -176), (108, -232), 26); H = np.zeros(S2, np.float32); n = len(P) - 1
    for i in range(n):
        d, t = seg(ax, y, *P[i], *P[i + 1]); q = (i + t) / n; r = 35 * (1 - q) ** .8 + 2; H = np.maximum(H, np.sqrt(np.clip(r * r - d * d, 0, None)) * (1 + .11 * np.sin(q * 74) * (1 - q)))
    return H
cr = ell(0, -34, 104, 108, 92)[0]; ch = ell(60, 44, 46, 32, 66, -.3)[0]; mx = ell(0, 72, 58, 58, 70)[0]; H = smax(smax(cr, ch), mx) - 9 * np.log(3); H = np.clip(H, 0, None)
H = smax(H, rod(bez((8, 22), (34, 8), (66, -14), (98, -30), 12), 17, 12) * 1.0 + np.where(ax < 110, 56, 0) * (rod(bez((8, 22), (34, 8), (66, -14), (98, -30), 12), 17, 12) > 0), 5) - 5 * np.log(2) * (H > 0); H = np.clip(H, 0, None)
_, e = ell(45, 27, 35, 23, 1, -.42); eye = sm(1.12, .8, e); _, nz = ell(9, 72, 9, 20, 1, .3); nose = sm(1.25, .7, nz); H = H * (1 - .86 * eye) * (1 - .8 * nose)
H -= 13 * sm(1.1, .1, ell(94, 2, 20, 34, 1)[1]) * (H > 14); H -= 11 * sm(1.1, 0, ell(38, 86, 17, 22, 1)[1]) * (H > 12)
body = (H > 6).astype(np.float32); T = np.zeros(S2, np.float32) # зубы
for cx, l, r in ((8.5, 32, 9.6), (26, 35, 10.2), (45.5, 62, 13)): d, t = seg(ax, y, cx, 106, cx * .95, 106 + l); T = np.maximum(T, np.sqrt(np.clip((r * (1 - .62 * t ** 2.2)) ** 2 - d * d, 0, None)) * 3 + (d < r * (1 - .62 * t ** 2.2)) * 22)
H = np.maximum(H * body, T)
rg = np.random.default_rng(4); K = np.full(S2, 99., np.float32) # удар по темени: трещина с ветвями
for L_, w in (([(-22, -146), (-31, -122), (-18, -106), (-29, -84), (-15, -66), (-22, -44), (-13, -30)], 0), ([(-18, -106), (0, -96), (7, -80), (24, -72)], .5), ([(-29, -84), (-47, -76), (-54, -58)], .5), ([(-31, -122), (-52, -112)], .7)):
    for (a, b), (c_, d_) in zip(L_, L_[1:]): K = np.minimum(K, seg(x + 1.6 * noise(S2, 3, 8, 2), y, a, b, c_, d_)[0] + w)
H -= 15 * sm(3.4, .2, K) * (H > 30); H += (noise(S2, 9, 31) * 1.5 + np.minimum(0, noise(S2, 5, 17) + .9) * 5) * (H > 8); H = blur(np.clip(H, 0, None), 1.3)
skull = lit(H, blur((H > 4).astype(np.float32), .9), 'skull', .8, 5, 1.2, 1.2); hh = horn(); horns = lit(hh, blur((hh > .5).astype(np.float32), .9), 'horn', 1.1, 9)
# грязь в низинах и потёки крови
dirt = np.clip(.5 + .42 * noise(S2, 26, 40), 0, 1) * np.clip(1.25 - blur(H, 6) / 105, 0, 1); skull[..., :3] *= (1 - .72 * dirt)[..., None]; dr = np.zeros(S2, np.float32)
for cx, y0, l, w in ((-24, -118, 74, 5), (-37, -100, 40, 4), (-10, -90, 88, 3.6), (12, -84, 34, 3.4), (45, 44, 40, 3.8), (-45, 44, 58, 4.2), (-33, 48, 26, 2.8), (53, 42, 22, 2.6)): d, t = seg(x + 1.5 * np.sin(y / 9 + cx), y, cx, y0, cx, y0 + l); dr = np.maximum(dr, sm(1.15, .75, d / (w * (.72 + .5 * t ** 3))))
dr = np.maximum(dr, sm(1.5, 2.1, noise(S2, 13, 77) + 1.9 * np.exp(-((x + 22) ** 2 + (y + 106) ** 2) / 900))) * (H > 6); skull[..., :3] = skull[..., :3] * (1 - .88 * dr)[..., None] + dr[..., None] * (np.array([.30, .012, .01]) * (.35 + 1.1 * skull[..., :1]) + np.clip(skull[..., :1] - .52, 0, 1) * np.array([.9, .5, .4]))
# тёплый отсвет снизу, холодный сверху; глазницы и нос уходят в темноту
gy, gx = np.gradient(blur(H, 1.5)); up = np.clip(gy / 2.2, -1, 1); fire = np.array([1., .24, .05]); skull[..., :3] = np.clip(skull[..., :3] * (1 - .95 * np.maximum(eye, nose))[..., None] * (1 - .42 * sm(-20, 160, y))[..., None] + fire * (np.clip(-up, 0, 1) ** 1.5 * .55 * sm(-60, 120, y) * (H > 4))[..., None], 0, 1)
gy, _ = np.gradient(blur(hh, 1.5)); horns[..., :3] = np.clip(horns[..., :3] + fire * (np.clip(-gy / 2, 0, 1) ** 1.5 * .5 * (hh > 1))[..., None], 0, 1)
r = np.hypot(x, y * 1.02); sk = noise(S2, 60, 21, 5); bg = np.clip(1 - r / 330 + sk * .13, 0, 1)[..., None]; back = np.array([.05, .012, .012]) + bg ** 1.7 * np.array([.62, .07, .035]) + bg ** 5 * np.array([.55, .25, .06]); back *= (1 - .55 * sm(180, 370, r))[..., None]; o = np.dstack([back, np.ones(S2)]).astype(np.float32)
o = over(o, shadow(np.maximum(skull[..., 3], horns[..., 3]), 16, 0, 14, .95), horns, shadow(skull[..., 3], 7, 0, 5, .9), skull); c = o[..., :3]
# угли в глазницах и жар вокруг
d = np.hypot((ax - 43) / 1.25, y - 29); core = np.exp(-(d / 5.5) ** 2)[..., None]; g1 = np.exp(-(d / 14.5) ** 2)[..., None]; g2 = np.exp(-d / 34)[..., None]; c = c + core * np.array([1., .92, .6]) * 1.2 + g1 * np.array([1., .36, .04]) * .95 + g2 * np.array([.55, .08, .01]) * .55
sp = np.zeros(S2, np.float32)
for i in range(70):
    a, q = rg.uniform(0, 6.28), rg.uniform(120, 300); px, py = np.cos(a) * q, np.sin(a) * q - 20; s = rg.uniform(.8, 2.6); m = np.hypot(x - px, (y - py) / 1.5); sp += np.exp(-(m / s) ** 2) * rg.uniform(.4, 1) * (1 - np.clip(skull[..., 3] + horns[..., 3], 0, 1))
c = c + (sp[..., None] * np.array([1., .5, .14]) + blur(sp, 9)[..., None] * np.array([1., .25, .04]) * 2.2)
c = 1 - np.exp(-c * 1.35); c = np.clip(c / (1 - np.exp(-1.35)), 0, 1) ** 1.04; im = Image.fromarray((c * 255).astype(np.uint8)).resize((W, W), Image.LANCZOS)
im.save(R0 + '/../assets/icon-512.png', optimize=True); im.resize((192, 192), Image.LANCZOS).save(R0 + '/../assets/icon-192.png', optimize=True); print('готово')
