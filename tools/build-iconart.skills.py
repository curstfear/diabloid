# Сцены умений до краёв (круг в интерфейсе обрезает углы). Выполняется внутри build-iconart.py
def stamp(c, name, cx, cy, k=1., rt=0., dim=1., col=None, ghost=1., tint=None):
    """вклеить готовый предмет с поворотом; col свечение вокруг"""
    q = ART[name]() if isinstance(name, str) else name; a = math.radians(rt); u, v = ((X - cx) * math.cos(a) + (Y - cy) * math.sin(a)) / k + 64, (-(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)) / k + 64
    f = lambda z: map_coordinates(z, [v * S - .5, u * S - .5], order=1, mode='constant'); al = f(q.a) * ghost; rgb = np.stack([f(q.c[..., i]) for i in range(3)], -1) * ghost * dim
    if tint is not None: rgb = rgb * np.array(tint)
    if col: c.glow(al, col, .8, (3, 7, 12), 0)
    c.shade(al, 2, .5, 1, .5); c.c = c.c * (1 - al[..., None]) + rgb; return al
def dart(c, tail, tip, w=2.2, col=None, k=1.):
    """болт: древко, наконечник, оперение, след"""
    a, b = np.array(tail, float), np.array(tip, float); d = b - a; ln = np.hypot(*d); d /= ln; n = np.array([-d[1], d[0]]); f = lambda *p: 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in p) + 'Z'; h = b - d * w * 4.6
    if col: t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / ln, 0, 1); q = np.abs((X - a[0]) * n[0] + (Y - a[1]) * n[1]); m = np.exp(-(q / (w * (.5 + t))) ** 2) * t ** 1.6 * (((X - a[0]) * d[0] + (Y - a[1]) * d[1]) < ln) * sm(ln, ln - w * 4.5, (X - a[0]) * d[0] + (Y - a[1]) * d[1]); emit(c, m * .7 * k, col)
    s = P(f(a + d * ln * .30 - n * w * .32, h - n * w * .32, h + n * w * .32, a + d * ln * .30 + n * w * .32)); c.lay(s, puff(s, w * .4), 'wood', 3, sh=.4, amb=.15); fl = P(f(a + d * ln * .28, a + d * (ln * .28 + w * 5) + n * w * 1.5, a + d * (ln * .28 + w * 6.4))) ; fl = np.maximum(fl, P(f(a + d * ln * .28, a + d * (ln * .28 + w * 5) - n * w * 1.5, a + d * (ln * .28 + w * 6.4)))); c.lay(fl, bev(fl, 1, .7), 'blood', 4, sh=0, amb=.2)
    p = P(f(b, h + n * w * 1.35 - d * w * .8, h + d * w * .5, h - n * w * 1.35 - d * w * .8)); return c.lay(p, dist(p) * 1.2, 'steel', 5, sh=.5, amb=.28)
def ground(c, y0, col='#3a2a20', seed=3, k=1.):
    """земля в перспективе ниже y0"""
    z = 1 / np.clip((Y - y0) / 60 + .06, .02, 9); u, v = (X - 64) * z * .9 + 64, z * 40; g = map_coordinates(noise(12, seed, 5), [(v % 126) * S, (u % 126) * S], order=1, mode='wrap'); m = sm(y0 - 1, y0 + 5, Y); c.put(hexc(col) * (np.clip(.42 + .24 * g, .05, 1.2) * sm(y0 - 10, y0 + 46, Y) * k)[..., None], m); return m
def flame(cx, y1, y0, w, seed=1, k=1.):
    """язык пламени от основания y1 до вершины y0"""
    t = np.clip((y1 - Y) / (y1 - y0), 0, 1.2); ww = w * (.35 + 1.1 * np.sqrt(np.clip(t, 0, 1)) * (1 - t).clip(0, 1) ** .8 + .25 * (1 - t).clip(0, 1)); f = np.clip(1 - np.abs(X - cx) / np.maximum(ww, .1), 0, 1) * (1 - t).clip(0, 1) ** .55 * sm(y1 + 4, y1 - 2, Y); return warp(f, w * .30, w * .75, seed) * (.95 + .22 * noise(max(5, w * .5), seed + 4, 3)) * 1.15 * k
@art('sk:battle-axe')
def _():
    c = scene('#7a1c10', 3, 70, 60, 1.2); s = swirl(60, 70, 58, 196, 356, 24, .92, 0); s2 = swirl(60, 70, 50, 200, 340, 9, .92, 0); emit(c, warp(s, 1.6, 9, 3) * .82 * (.85 + .2 * noise(6, 4, 3)), RED); emit(c, s2 * .8, STEEL); ed = swirl(60, 70, 59, 205, 356, 4, .92, 0); emit(c, ed, STEEL)
    stamp(c, 'battle-axe', 66, 66, .92, 4, 1.12, '#ff3a18'); f = np.exp(-((X - 108) ** 2 + (Y - 48) ** 2) / 60); c.add(np.array([1, .75, .5]), f * .5); sparks(c, 26, 5, '#ff7a3a', 100, 46, 4, 44, (.3, .8), 5, 60, 1.2); return fin(c)
@art('sk:quake-stomp')
def _():
    c = scene('#7a4a22', 4, 64, 40, .9); ground(c, 62, '#7a5a40', 4, 1.1); z = np.hypot((X - 62) / 1., (Y - 98) / .36); cr = []
    r = np.random.default_rng(5)
    for i in range(11): a = i / 11 * 6.283 + r.uniform(-.2, .2); l = r.uniform(46, 74); cr += bolt((62 + math.cos(a) * 14, 98 + math.sin(a) * 5), (62 + math.cos(a) * l, 98 + math.sin(a) * l * .40), i + 3, .16, 4, 1, 2.6)
    m = np.zeros((N, N), np.float32); [np.maximum(m, P(d, sw=w), out=m) for d, w in cr]; m *= sm(64, 70, Y); c.mul(1 - blur(m, 1) * .6); c.glow(m, '#ff7a1c', .9, (.9, 2.6, 6), .75); e = np.exp(-((z - 47) / 5) ** 2) * (.8 + .3 * noise(8, 5, 4)); emit(c, np.clip(e, 0, 1) * .62, STEEL)
    dust = np.clip(np.exp(-((z - 36) / 16) ** 2) * (.45 + .5 * noise(10, 8, 5)), 0, 1) * sm(108, 84, Y); c.add(hexc('#c89a68'), dust * .55); sp = np.clip(noise(3, 9, 2), 0, 3) * 0; ln = P([f'M{x} {y}V{y+l}' for x, y, l in ((22, 2, 34), (32, 10, 22), (100, 0, 38), (110, 14, 22), (92, 6, 18), (44, 0, 12))], sw=1.6); c.add(hexc('#ffd8a8'), blur(ln, .5) * .55); stamp(c, 'metal-boot', 64, 52, .76, 6, 1.1, '#ff8a30')
    for x, y, q, i in ((18, 74, 7, 1), (108, 70, 8, 2), (98, 88, 5, 3), (28, 92, 5, 4), (12, 54, 4, 5), (118, 50, 4, 6)): b = P(f'M{x-q} {y}L{x-q*.3} {y-q}L{x+q*.8} {y-q*.5}L{x+q} {y+q*.5}L{x} {y+q*.9}Z'); c.lay(b, puff(b, q * .7), 'rock', i, amb=.12, rim=(1, .45, .12))
    return fin(c)
@art('sk:earth-crack')
def _():
    c = scene('#a83208', 5, 64, 34, 1.); ground(c, 44, '#5a3c2c', 6, 1.05); L_ = [(64, 44), (58, 50), (68, 57), (56, 67), (74, 79), (50, 94), (78, 112), (62, 132)]; w = [1, 1.8, 3, 5, 8, 11.5, 15, 19]; l = [(x - q * .6, y) for (x, y), q in zip(L_, w)]; r = [(x + q * .6, y + 2) for (x, y), q in zip(L_, w)]; m = P('M' + 'L'.join(f'{x} {y}' for x, y in l + r[::-1]) + 'Z')
    br = bolt((70, 80), (112, 92), 3, .2, 4, 1, 3) + bolt((54, 92), (10, 104), 5, .2, 4, 1, 3.4) + bolt((60, 66), (24, 72), 7, .2, 4, 0, 2) + bolt((68, 58), (98, 64), 8, .2, 4, 0, 1.6) + bolt((76, 110), (116, 122), 9, .2, 4, 0, 3); q = m.copy(); [np.maximum(q, P(d, sw=z), out=q) for d, z in br]; c.shade(q, 2, 0, 0, .8); c.add(hexc('#ff5a10'), blur(q, 7) * .9); c.add(hexc('#ff5a10'), blur(q, 2.4) * .8); emit(c, np.clip(q * (.60 + .16 * noise(7, 5, 4) + .22 * blur(q, 1.6)), 0, 1), FIRE)
    f = np.maximum.reduce([flame(64, 60, 4, 17, 3), flame(48, 74, 22, 12, 5), flame(82, 80, 24, 13, 7), flame(66, 98, 40, 15, 9)]); emit(c, np.clip(f, 0, .93), FIRE); sparks(c, 26, 5, '#ff8a2a', 64, 60, 14, 60, (.3, .8), 3, -90, .9); return fin(c)
@art('sk:whirlwind')
def _():
    c = scene('#5a2418', 7, 64, 64, 1.1); n = .86 + .2 * noise(6, 5, 3)
    for r, a0, w, q, col in ((61, 20, 17, .95, RED), (60, 200, 17, .95, RED), (47, 75, 12, .92, STEEL), (47, 255, 12, .92, STEEL), (32, 120, 11, .9, STEEL), (32, 300, 11, .9, STEEL), (19, 170, 8, .9, STEEL), (19, 350, 8, .9, STEEL)): emit(c, swirl(64, 64, r, a0, a0 + 168, w, q, -12) * .95 * n, col)
    ax = ART['battle-axe'](); stamp(c, ax, 95, 38, .62, 40, 1.2, '#ff5a30'); stamp(c, ax, 33, 90, .62, 220, 1.2, '#ff5a30'); c.add(hexc('#ffe0c0'), np.exp(-(np.hypot(X - 64, Y - 64) / 7) ** 2) * .9); sparks(c, 24, 5, '#ffa060', 64, 64, 30, 62, (.3, .7), 4); return fin(c)
@art('sk:shouting')
def _():
    c = scene('#a83a10', 9, 88, 44, 1.2); bx, by = 88, 42; ang = (np.degrees(np.arctan2(Y - by, X - bx)) + 40 + 180) % 360 - 180; r = np.hypot(X - bx, Y - by); 
    for i, q in enumerate((17, 27, 38, 50)): e = np.exp(-((r - q) / (1.6 + i * .5)) ** 2) * sm(66, 38, np.abs(ang)); c.add(hexc('#ff9a3c'), e * (1 - i * .15)); c.add(hexc('#ffe6b0'), np.exp(-((r - q) / .8) ** 2) * sm(60, 30, np.abs(ang)) * .8)
    c.add(hexc('#ff7a28'), rays(bx, by, 60, 3, 10, 74, .4) * sm(70, 30, np.abs(ang)) * .7); B = np.array([(1 - t) ** 3 * np.array((14, 62)) + 3 * (1 - t) ** 2 * t * np.array((26, 118)) + 3 * (1 - t) * t * t * np.array((84, 118)) + t ** 3 * np.array((86, 44)) for t in np.linspace(0, 1, 40)]); H = np.zeros((N, N), np.float32); wd = np.interp(np.linspace(0, 1, 40), [0, .3, .7, .9, 1], [2.6, 6, 12.5, 16.5, 21]); T_ = H.copy()
    for (x, y), w, t in zip(B, wd, np.linspace(0, 1, 40)): h = np.sqrt(np.clip(w * w - (X - x) ** 2 - (Y - y) ** 2, 0, None)); T_ = np.where(h > H, t, T_); H = np.maximum(H, h)
    m = sm(.3, 1.4, H) * sm(-2, 0, (Y - 44) + (X - 86) * .12); c.lay(m, H * .8, 'bone', 4, rim=(1., .4, .1)); c.mul(1 - .35 * m * sm(.55, .15, T_)); 
    for a, b in ((0, .05), (.30, .36), (.62, .68), (.90, 1.01)): q = m * sm(a - .012, a + .012, T_) * sm(b + .012, b - .012, T_); c.lay(q, H * .85 + 1, 'gold', 6, sh=.3)
    e = E(86, 43, 21.5, 7); c.lay(e, sm(1, .8, np.hypot((X - 86) / 21.5, (Y - 43) / 7)) * -3, 'gold', 7, sh=0); e = E(86, 43, 17, 4.8); c.put(np.array([.10, .03, .01]), e); c.add(hexc('#ff7a28'), e * .7 + blur(e, 5) * .8); st = P('M34 100 C40 118 48 122 46 128', sw=1.6); return fin(c)
@art('sk:crossbow')
def _():
    c = scene('#8a5420', 11, 84, 44, 1.15); c.add(hexc('#ffb060'), rays(66, 62, 70, 4, 10, 80, .5) * .4); stamp(c, 'crossbow', 54, 74, .92, 3, 1.15, '#ffa040'); dart(c, (56, 72), (116, 12), 3.2, STEEL, 1.2); g = np.exp(-((X - 90) ** 2 + (Y - 38) ** 2) / 130); c.add(hexc('#ffd8a0'), g * .35); sparks(c, 18, 5, '#ffb060', 92, 36, 4, 36, (.3, .7), 5, -45, 1.); return fin(c)
@art('sk:arrow-cluster')
def _():
    c = scene('#5a7a22', 12, 64, 96, 1.25); c.add(hexc('#ffb858'), rays(64, 128, 60, 4, 20, 130, .45) * .45); c.add(hexc('#ffd890'), np.exp(-((X - 64) ** 2 + (Y - 124) ** 2) / 700) * .8)
    for a, l in ((-60, 66), (60, 66), (-40, 82), (40, 82), (-20, 98), (20, 98), (0, 108)): q = math.radians(a); dart(c, (64 + math.sin(q) * 12, 120 - math.cos(q) * 12), (64 + math.sin(q) * l, 120 - math.cos(q) * l), 3.6, GRN, 1.3)
    sparks(c, 24, 5, '#ffc060', 64, 128, 30, 118, (.3, .7), 4, -90, 1.1); return fin(c)
@art('sk:ice-bomb')
def _():
    c = scene('#1c5aa8', 13, 64, 66, 1.25); c.add(hexc('#7cc8ff'), rays(64, 68, 50, 4, 14, 70, .45) * .6); r = np.random.default_rng(4)
    for i in range(15): a = i / 15 * 6.283 + r.uniform(-.14, .14); l = r.uniform(46, 62); shard(c, (64 + math.cos(a) * 18, 68 + math.sin(a) * 18), (64 + math.cos(a) * l, 68 + math.sin(a) * l), r.uniform(9, 14), None, i)
    c.shade(E(64, 68, 31), 3, 0, 0, .7); e = E(64, 68, 28); c.lay(e, dome(64, 68, 28.5, 25) , 'dark', 5, rim=(.15, .5, 1.)); bd = P(['M36 68 C44 80 84 80 92 68', 'M64 40 C52 48 52 88 64 96'], sw=5.5) * e; c.lay(bd, blur(bd, .9) * 5 + dome(64, 68, 28.5, 25), 'steel', 6, rim=(.15, .5, 1.)); n = np.clip(1 - np.abs(noise(16, 14, 3)) * 8, 0, 1) * e; c.glow(n, '#5cc0ff', .8, (.8, 2.4, 6), .7); c.glow(E(60, 73, 6.4), '#6cc8ff', 1., (1.6, 5, 10), .9)
    nk = P('M56 34 H72 L74 44 H54Z'); c.lay(nk, puff(nk, 4, 5), 'bronze', 7, rim=(.15, .5, 1.)); fu = P('M64 34 C64 22 74 18 82 22', sw=2.4); c.lay(fu, blur(fu, .5) * 2.4, 'bone', 8); c.glow(E(83, 22, 2.6), '#a8e4ff', 1.1, (1.6, 4, 8), 1); c.add(hexc('#e8f8ff'), np.clip(noise(4, 21, 3) - .6, 0, 1) * e * sm(64, 44, Y) * .6); sparks(c, 26, 5, '#bfe8ff', 64, 66, 34, 62, (.3, .9)); return fin(c)
@art('sk:heavy-rain')
def _():
    c = scene('#46505e', 15, 74, 40, 1.3); ground(c, 84, '#6a4e38', 5, 1.); s = warp(np.exp(-((((X * .82 + Y * .57) % 9) - 4.5) / 1.) ** 2), .5, 9) * np.clip(noise(20, 6, 3), 0, 1); c.add(hexc('#d8b080'), s * .22)
    for x, y, q in ((34, 104, 13), (78, 112, 15), (104, 96, 10)): e = np.hypot(X - x, (Y - y) * 2.6); c.glow(np.exp(-((e - q) / 1.6) ** 2), '#ffa850', .7, (.7, 2.4), .5); c.add(hexc('#ffc070'), np.exp(-(e / q / .7) ** 2) * .6)
    D = lambda x, y, l, w: dart(c, (x + l * .57, y - l * .82), (x, y), w * 1.15, STEEL, 1.5); [D(*q) for q in ((14, 60, 48, 1.7), (56, 52, 50, 1.7), (92, 56, 52, 1.7), (116, 78, 54, 1.9), (30, 84, 66, 2.4), (66, 86, 72, 2.4), (34, 105, 84, 3.2), (104, 96, 88, 3.), (78, 112, 104, 3.8))]; sparks(c, 30, 5, '#ffb060', 66, 106, 4, 50, (.3, .8), 3, -90, 1.2); return fin(c)
@art('sk:sentry-gun')
def _():
    c = scene('#3a3aa0', 17, 84, 44, 1.2); ground(c, 92, '#3c3a4c', 5, .9); lg = P(['M50 78 L26 118', 'M56 78 L84 118', 'M53 78 L54 122'], sw=6); c.lay(lg, puff(lg, 3, 4), 'wood', 4, rim=(.3, .4, 1.)); q = P(['M26 116 L26 120', 'M84 116 L84 120', 'M54 118 L54 124', 'M37 100 L69 100'], sw=5); c.lay(q, puff(q, 2.5, 3), 'iron', 5, rim=(.3, .4, 1.)); b = P('M36 66 H72 L66 84 H42Z'); c.lay(b, puff(b, 6, 7), 'dark', 6, rim=(.3, .4, 1.)); q = P('M37 69 H71', sw=3); c.lay(q, blur(q, .6) * 3, 'gold', 7)
    stamp(c, 'crossbow', 56, 52, .88, 22, 1.15, '#6a78ff'); u = (112, 26); zap(c, bolt((92, 36), (126, 8), 4, .22, 5, 2, 2.2) + bolt((92, 36), (126, 46), 6, .22, 5, 2, 1.8) + bolt((92, 36), (104, 2), 8, .22, 5, 1, 1.4), '#7080ff', 1.); c.glow(E(94, 35, 5), '#8090ff', 1., (2, 6, 12), 1); zap(c, bolt((30, 40), (84, 84), 9, .2, 5, 1, .9), '#6070ff', .6); sparks(c, 18, 5, '#a8b8ff', 94, 36, 6, 40, (.3, .8)); return fin(c)
@art('sk:lightning-arc')
def _():
    c = scene('#3434b0', 19, 80, 72, 1.25); t = swirl(66, 48, 48, 150, 415, 17, .98, 0) ; pts = [(12, 26), (20, 58), (44, 82), (80, 78)]; tl = np.zeros((N, N), np.float32)
    for i in range(30): q = i / 29; p = [(1 - q) ** 3 * a + 3 * (1 - q) ** 2 * q * b + 3 * (1 - q) * q * q * e + q ** 3 * f for a, b, e, f in zip(*pts)]; tl = np.maximum(tl, np.exp(-((X - p[0]) ** 2 + (Y - p[1]) ** 2) / (3 + 14 * q) ** 2) * q ** 1.3)
    emit(c, np.clip(warp(tl, 3, 8, 3) * (.75 + .25 * noise(6, 8, 4)), 0, .72), VOLT); bs = []; r = np.random.default_rng(8)
    for i in range(9): a = i / 9 * 6.283 + r.uniform(-.2, .2); l = r.uniform(32, 54); bs += bolt((80 + math.cos(a) * 8, 74 + math.sin(a) * 8), (80 + math.cos(a) * l, 74 + math.sin(a) * l), i + 20, .22, 5, 1, 1.9)
    zap(c, bs, '#6a78ff', 1.); c.glow(E(80, 74, 12), '#7f8cff', 1., (2.4, 7, 14), 1); zap(c, bolt((14, 28), (74, 72), 41, .15, 6, 2, 1.3), '#7a88ff', .8); sparks(c, 30, 5, '#b8c4ff', 80, 74, 16, 60, (.3, .9)); return fin(c)
@art('sk:fireball')
def _():
    c = scene('#b83408', 3, 74, 76, 1.15); cx, cy = 80, 82; u, v = rot(-135, cx, cy); w = 27 * np.clip(1 - u / 124, 0, 1) ** .7; tail = np.clip(1.12 - np.abs(v) / np.maximum(w, .1), 0, 1) * sm(-26, 0, u) * np.clip(1.08 - u / 118, 0, 1) ** .8; f = warp(warp(tail, 6, 22, 5), 2.6, 8, 15) * (.86 + .24 * noise(9, 8, 4)); emit(c, np.clip(f * 1.05, 0, .84), FIRE)
    r = np.hypot(X - cx, Y - cy); n = warp(noise(12, 12, 4), 5, 11, 4); c.mul(1 - .75 * sm(29, 24, r)); b = np.clip(np.clip(1 - r / 29, 0, 1) ** .5 * (.74 + .14 * n) + np.exp(-((X - cx - 7) ** 2 + (Y - cy - 8) ** 2) / 170) * .42, 0, 1); emit(c, b, FIRE); emit(c, warp(swirl(cx, cy, 33, -80, 170, 8), 2.4, 9, 7) * .8, FIRE); c.add(hexc('#ff7a1c'), np.exp(-(r / 42) ** 2) * .3); sparks(c, 40, 6, '#ff8a2a', cx, cy, 24, 80, (.25, .7), 3, -135, 1.1); return fin(c)
@art('sk:frozen-ring')
def _():
    c = scene('#1a5298', 21, 64, 60, 1.15); ground(c, 34, '#3a6a98', 7, .9); c.add(hexc('#8fd4ff'), np.exp(-(np.hypot(X - 64, (Y - 74) * 1.9) / 26) ** 2) * .85); e = np.hypot(X - 64, (Y - 74) * 1.75); c.glow(np.exp(-((e - 40) / 2) ** 2), '#5cc0ff', .9, (1, 4, 8), .6); r = np.random.default_rng(6); Q = []
    for i in range(20): a = i / 20 * 6.283 + r.uniform(-.1, .1); Q.append((math.sin(a), a, i))
    for s_, a, i in sorted(Q): x, y = 64 + math.cos(a) * 41, 74 + math.sin(a) * 24; k = 1 + .35 * s_; h = r.uniform(26, 36) * k; shard(c, (x, y), (x + math.cos(a) * h * .55, y - h * (.92 - .12 * s_)), r.uniform(9, 12) * k, None, i, .92 + .12 * s_)
    c.glow(E(64, 72, 4, 3), '#bfeaff', .9, (2, 6, 12), 1); sparks(c, 40, 5, '#d0f0ff', 64, 60, 6, 60, (.3, .8)); return fin(c)
@art('sk:chain-lightning')
def _():
    c = scene('#30309c', 23, 64, 60, 1.2); A_, B_, D_ = (24, 86), (66, 34), (104, 88); sk = skull(C(), 64, 64, 1., 5, '#9fb0ff'); sk.outline()
    for (x, y), z in ((A_, .36), (D_, .38), (B_, .42)): c.glow(E(x, y, 16), '#5060ff', .8, (4, 9, 14), 0); 
    zap(c, bolt((0, 30), A_, 2, .2, 5, 1, 1.6) + bolt(A_, B_, 5, .18, 6, 2, 3) + bolt(B_, D_, 9, .18, 6, 2, 3) + bolt(D_, (128, 118), 12, .2, 5, 1, 1.8), '#6a78ff', 1.)
    for (x, y), z in ((A_, .36), (D_, .38), (B_, .44)): stamp(c, sk, x, y, z, 0, 1.05, '#7f90ff', 1, (.80, .86, 1.2))
    zap(c, bolt(A_, D_, 15, .14, 6, 2, 1.1), '#5a68ff', .6); sparks(c, 26, 5, '#b8c4ff', 64, 64, 14, 60, (.3, .8)); return fin(c)
@art('sk:burning-meteor')
def _():
    c = scene('#a02c08', 25, 60, 74, 1.2); cx, cy = 52, 70; u, v = rot(-48, cx, cy); w = 34 * np.clip(1.15 - u / 130, 0, 1) ** .6; tail = np.clip(1.15 - np.abs(v) / np.maximum(w, .1), 0, 1) * sm(-34, 0, u) * np.clip(1.1 - u / 112, 0, 1) ** .7; f = warp(warp(tail, 6, 20, 5), 2.6, 8, 25) * (.82 + .28 * noise(10, 28, 4)); emit(c, np.clip(f * 1.08, 0, .86), FIRE); r = np.hypot(X - cx, Y - cy) + noise(18, 9, 3) * 1.6; m = sm(29, 27.5, r); c.shade(m, 2, 0, 0, .5); n = noise(13, 10, 4); c.lay(m, np.sqrt(np.clip(1 - (r / 29) ** 2, 0, 1)) * 26 + n * 1.6, 'rock', 4, rim=(1.2, .45, .1)); ck = np.clip(1 - np.abs(warp(noise(15, 15, 3), 2, 6, 3)) * 6.5, 0, 1) * m; c.glow(ck, '#ff5a10', .9, (.8, 2.4, 5), .75)
    emit(c, warp(swirl(cx, cy, 33, 60, 265, 8), 2, 9, 7) * .95, FIRE); c.add(hexc('#ff8a30'), np.exp(-(np.hypot(X - 26, (Y - 124) * 1.8) / 34) ** 2) * .9); emit(c, np.clip(np.maximum.reduce([flame(14, 128, 98, 9, 3), flame(38, 130, 104, 10, 5), flame(66, 130, 110, 9, 8)]), 0, .8), FIRE); sparks(c, 36, 6, '#ff8a2a', cx, cy, 30, 78, (.3, .9), 4, -48, 1.3); return fin(c)
def figure(c, m, col, seed=4, R=4.5):
    """тёмная фигура с ярким контровым светом"""
    c.glow(m, col, .9, (2, 6, 11), 0); h = hexc(col); d = dist(m); H = blur(puff(m, R, R), .5); gy, gx = np.gradient(H, 1 / S); l = np.clip(gx * .75 - gy * .65, 0, 1.6) / 1.6; b = np.clip(-gx * .5 + gy * .3, 0, 1.5) / 1.5
    c.put(np.array([.030, .020, .018]) + h * (l ** 1.3 * 1.1)[..., None] + (h * .6 + .4) * (l ** 4 * .9)[..., None] + h * (b * .22)[..., None], m); return c.add(h * .6 + .4, m * (1 - sm(0, 1.1, d)) * (.25 + .5 * sm(40, 90, X)))
def speed(c, L_, col):
    for y, x0, x1, w in L_: t = np.clip((X - x0) / (x1 - x0), 0, 1); c.add(hexc(col), np.exp(-((Y - y) / (w * .5 + .1)) ** 2) * t * (X < x1) * .75)
@art('sk:dodging')
def _():
    c = scene('#7a5e34', 27, 80, 60, 1.25); ground(c, 100, '#5a4632', 5, .9); f = G('run', 100, 74, 62, 14)
    for dx, k in ((-42, .30), (-28, .46), (-14, .7)): emit(c, blur(np.roll(f, dx * S, 1), .7 + (1 - k) * 1.8) * k * .72 * sm(4, 40, X), STEEL)
    speed(c, ((22, 14, 66, 2), (38, 2, 52, 2.8), (56, 6, 50, 1.8), (72, 0, 40, 2.8), (90, 4, 44, 2)), '#ffdca8'); ck = P('M100 40 C80 28 52 34 24 52 C40 52 46 60 38 76 C56 68 74 70 86 80Z'); c.glow(ck, '#ffb860', .5, (2, 6), 0); c.lay(ck, puff(ck, 14, 9) + folds('M88 44 C72 42 56 46 40 54 M88 58 C76 56 64 58 52 64', 4, 3), 'dleather', 6, rim=(1, .6, .25)); figure(c, f, '#ffb860'); d = np.clip(np.exp(-(np.hypot(X - 70, (Y - 112) * 2.2) / 40) ** 2) * (.6 + .45 * noise(9, 8, 5)), 0, 1); c.add(hexc('#c8a070'), d * .6); sparks(c, 16, 5, '#ffd090', 60, 100, 6, 44, (.3, .7), 2, -120, .9); return fin(c)
@art('sk:spinning-blades')
def _():
    c = scene('#6a2a1c', 41, 64, 64, 1.25); ax = ART['battle-axe'](); n = .85 + .2 * noise(6, 5, 3)
    for r, a0, w, col in ((58, 30, 15, RED), (58, 210, 15, RED), (47, 60, 9, STEEL), (47, 240, 9, STEEL)): emit(c, swirl(64, 64, r, a0, a0 + 150, w, .96, 0) * .95 * n, col)
    for a, k in ((-62, .22), (-42, .34), (-21, .5)): stamp(c, ax, 64, 64, .86, a + 18, 1.1, None, k, (1.2, .8, .65))
    stamp(c, ax, 64, 64, .88, 18, 1.2, '#ff5a30'); sparks(c, 24, 5, '#ffa060', 64, 64, 34, 62, (.3, .7), 4); return fin(c)
@art('sk:bleeding-wound')
def _():
    c = scene('#7a0808', 43, 64, 60, 1.3); D = [('M22 34 C44 26 74 40 104 78 C76 56 48 42 22 34Z', 3), ('M36 16 C60 14 92 30 114 62 C88 38 62 24 36 16Z', 5), ('M14 58 C36 52 64 66 86 100 C62 78 38 66 14 58Z', 7)]
    for d, i in D: m = P(d); w = P(d, sw=5); c.shade(w, 1.6, 0, 0, .7); c.glow(m, '#ff1c10', 1., (2, 5, 11), 0); c.put(hexc('#4a0302'), np.clip(blur(w, .5), 0, 1) * .9); emit(c, np.clip(blur(m, .8) * 1.15, 0, .96), RED)
    R_ = ['#160001', '#5c0305', '#b80e0e', '#ff4a2c', '#ffc0a0']
    for x, y, l, w in ((44, 46, 34, 4), (62, 54, 52, 5.4), (80, 66, 32, 4.2), (72, 34, 14, 3), (92, 46, 26, 3.8), (36, 68, 26, 3.6), (54, 78, 34, 4.4), (100, 80, 22, 3.4)):
        d = P(f'M{x-w*.45} {y}L{x+w*.45} {y}C{x+w*.4} {y+l*.6} {x+w*.4} {y+l*.7} {x+w*.9} {y+l*.86}C{x+w*1.1} {y+l+w} {x-w*1.1} {y+l+w} {x-w*.9} {y+l*.86}C{x-w*.4} {y+l*.7} {x-w*.4} {y+l*.6} {x-w*.45} {y}Z'); c.shade(d, 1, .5, .8, .6); c.put(ramp(np.clip(.36 + (x - X) / w * .10 + np.exp(-((X - x - w * .2) ** 2 + (Y - y - l) ** 2) / (w * w * .5)) * .3, 0, 1), R_), d); c.add(np.array([1, .8, .75]), blur(P(f'M{x-w*.3} {y+l*.86}v{w*.7}', sw=w * .28), .2) * .9)
    sparks(c, 24, 5, '#ff3a20', 64, 60, 20, 60, (.4, 1.2)); return fin(c)
@art('sk:shield-bash')
def _():
    c = scene('#7a4420', 45, 92, 58, 1.3); c.add(hexc('#ffc070'), rays(98, 58, 44, 4, 6, 60, .4) * .9); speed(c, ((16, 4, 52, 2.4), (32, 0, 40, 3), (56, 0, 34, 2), (78, 0, 38, 3.2), (98, 6, 50, 2.4), (112, 14, 60, 1.8)), '#ffd8a0'); T = 'translate(4 2) skewY(-7) scale(.92 1.02)'
    d = 'M34 26 C50 26 66 22 78 14 C90 22 102 26 112 26 C114 62 104 96 76 118 C46 98 34 64 34 26Z'; m = P(d, T); xx = X - 72; c.glow(m, '#ff9a40', .7, (3, 7, 12), 0); c.lay(m, puff(m, 30, 20), 'steel', 4, rim=(1.3, .7, .3)); q = P('M34 26 C50 26 66 22 78 14 L76 118 C46 98 34 64 34 26Z', T); c.mul(1 - q * .35); b = P(d, T, sw=6); c.lay(b, blur(b, 1.1) * 6, 'gold', 5, rim=(1.2, .6, .2)); cr = P(['M77 20 L76 112', 'M38 54 L110 54'], T, sw=5); c.lay(cr, blur(cr, 1) * 5, 'gold', 6)
    e = P('M77 54h.1', T, sw=22); c.lay(e, puff(e, 11, 11), 'gold', 7); e = P('M77 54h.1', T, sw=11); c.lay(e, puff(e, 5.5, 5.5), 'blood', 8, gl=1.8); st = np.exp(-np.abs(X - 110) / 2.2 - np.abs(Y - 40) / 15) + np.exp(-np.abs(Y - 40) / 2.2 - np.abs(X - 110) / 13); c.add(np.array([1, .9, .7]), st * 1.3); c.glow(E(110, 40, 3), '#ffb050', 1., (2, 6, 11), .8); sparks(c, 24, 5, '#ffc070', 108, 44, 6, 40, (.3, .9), 5); return fin(c)
@art('sk:earth-spit')
def _():
    c = scene('#a83c0c', 47, 64, 60, 1.25); ground(c, 74, '#5a3a28', 5, 1.); emit(c, np.clip(np.maximum.reduce([flame(64, 112, 6, 24, 3), flame(34, 112, 34, 17, 5), flame(96, 112, 30, 17, 7)]), 0, .9), FIRE); RK = ['#080404', '#38241a', '#7a5a42', '#d8b088']
    for b, t, w, i in (((30, 104), (6, 48), 20, 1), ((98, 104), (122, 46), 20, 2), ((46, 108), (32, 24), 24, 3), ((82, 108), (98, 20), 24, 4), ((64, 112), (64, 10), 28, 5), ((40, 114), (18, 76), 18, 6), ((88, 114), (112, 78), 18, 7), ((56, 116), (48, 58), 18, 8), ((74, 116), (82, 60), 18, 9)): shard(c, b, t, w, RK, i, .95)
    m = np.zeros((N, N), np.float32); [np.maximum(m, P(d, sw=w), out=m) for q in ((8, 116, 3), (120, 118, 4), (34, 128, 5), (96, 128, 6), (62, 130, 7)) for d, w in bolt((64, 106), q[:2], q[2], .18, 4, 1, 3)]; c.glow(m, '#ff6a14', 1., (.9, 3, 7), .8); c.add(hexc('#ff6a14'), np.exp(-(np.hypot(X - 64, (Y - 112) * 2.4) / 46) ** 2) * .9)
    for x, y, q, i in ((16, 26, 5, 1), (112, 24, 5, 2), (78, 4, 4, 3), (46, 10, 4, 4)): b = P(f'M{x-q} {y}L{x-q*.3} {y-q}L{x+q*.8} {y-q*.5}L{x+q} {y+q*.5}L{x} {y+q*.9}Z'); c.lay(b, puff(b, q * .7), 'rock', i, amb=.1, rim=(1.2, .5, .1))
    sparks(c, 26, 6, '#ff8a2a', 64, 90, 20, 84, (.3, .9), 4, -90, .9); return fin(c)
@art('sk:ricochet')
def _():
    c = scene('#7a6420', 49, 70, 56, 1.25); pts = [(4, 34), (56, 104), (74, 22), (114, 84)]
    for (a, b), k in zip(zip(pts, pts[1:]), (.6, .8, 1.)):
        l = P(f'M{a[0]} {a[1]}L{b[0]} {b[1]}', sw=3.4 * k); c.glow(l, '#ffb030', .75 * k, (1, 3.4, 8), .8 * k)
    for (x, y), a in ((pts[1], 90), (pts[2], -90)): w = P(f'M{x-20} {y+(7 if a>0 else -7)}L{x+20} {y+(7 if a>0 else -7)}', f'rotate({-6 if a>0 else 8} {x} {y})', sw=9); c.lay(w, puff(w, 4, 5) + noise(5, 3, 3) * .5, 'stone', 5, rim=(1, .6, .2)); c.glow(E(x, y, 3.4), '#ffc050', 1.1, (2, 6, 11), 1); c.add(hexc('#ffd080'), rays(x, y, 26, 5, 3, 24, .4)); sparks(c, 16, 105 + a, '#ffc860', x, y, 4, 26, (.3, .8), 5, -a, 1.3)
    dart(c, (84, 38), (118, 90), 4.4, None); return fin(c)
@art('sk:jump-across')
def _():
    c = scene('#5c7a30', 51, 60, 50, 1.25); ground(c, 98, '#4a4a2c', 5, 1.); g = G('jump-across', 128, 64, 72) * sm(96, 94, Y); arc = swirl(70, 100, 74, 200, 330, 12, .96, 0); emit(c, arc * .8, GRN)
    for dx, dy, k in ((34, 20, .3), (22, 11, .45), (11, 4, .65)): emit(c, blur(np.roll(g, (dy * S, dx * S), (0, 1)), .6 + (1 - k) * 1.5) * k * .8, GRN)
    ck = P('M74 40 C56 32 34 38 12 54 C28 56 34 66 26 82 C42 74 56 76 66 86Z'); c.glow(ck, '#b4e060', .5, (2, 6), 0); c.lay(ck, puff(ck, 14, 9) + folds('M64 44 C50 42 40 48 28 56 M64 58 C52 56 44 62 38 68', 4, 3), 'green', 6, rim=(.5, .8, .3)); figure(c, g, '#b4e060', 4, 5); d = np.clip(np.exp(-(np.hypot(X - 100, (Y - 110) * 2) / 30) ** 2) * (.6 + .5 * noise(9, 8, 5)), 0, 1); c.add(hexc('#c0b080'), d * .8); sparks(c, 18, 5, '#d0f090', 98, 108, 4, 36, (.3, .8), 3, -90, 1.1); return fin(c)
@art('sk:supersonic-arrow')
def _():
    c = scene('#7a5a28', 53, 76, 52, 1.3); c.add(hexc('#ffc070'), rays(84, 44, 60, 4, 10, 90, .45) * .5); 
    for i, (x, y, r) in enumerate(((36, 92, 30), (56, 72, 23), (75, 53, 16), (91, 37, 9))): u, v = rot(-45, x, y); e = np.hypot(u * 3., v); q = np.exp(-((e - r) / (1.7 - i * .15)) ** 2) * (.55 + .45 * sm(-r, r, v * -1)); c.glow(q, '#ffb860', .8, (.8, 2.8, 6), .6)
    b = np.exp(-(rot(-45, 64, 64)[1] / 7) ** 2) * sm(-70, 40, rot(-45, 64, 64)[0]); emit(c, b * .55, STEEL); dart(c, (8, 120), (113, 15), 5.6, STEEL, 1.4); c.glow(E(110, 18, 2.4), '#ffd890', 1., (2, 6, 11), .8); sparks(c, 26, 5, '#ffd090', 104, 24, 6, 90, (.3, .8), 6, 135, .5); return fin(c)
def cloud(x, y, r, seed, k=1.): return np.clip(1 - (np.hypot(X - x, Y - y) + noise(r * .7, seed, 4) * r * .16) / r, 0, 1) ** .6 * k
@art('sk:poison-gas')
def _():
    c = scene('#2c6a18', 55, 64, 64, 1.3); PG = ['#000000', '#071605', '#1c4610', '#3f8a1e', '#84cc3a', '#d4ff80', '#ffffff']; r = np.random.default_rng(3)
    for i in range(20): a = i / 20 * 6.283 * 2.4; q = 50 - i * 1.1; x, y, R = 64 + math.cos(a) * q, 68 + math.sin(a) * q * .9, r.uniform(16, 25); f = cloud(x, y, R, i); m = sm(.04, .4, f); sh = np.clip(.36 + ((x - X) * .5 + (y - Y) * .75) / R * .34 + noise(7, i + 40, 4) * .06, .06, .9); c.put(ramp(sh, PG[1:6]), m * .85)
    c.add(hexc('#a0ff40'), np.exp(-(np.hypot(X - 64, Y - 62) / 36) ** 2) * .4); sk = skull(C(), 64, 64, 1., 5, '#c8ff50').outline(); stamp(c, sk, 64, 62, .66, 0, .95, '#90ff30', 1, (.74, 1.02, .52)); 
    for x, y, R, i in ((30, 100, 20, 60), (58, 110, 20, 61), (88, 104, 21, 62), (110, 90, 15, 63), (14, 84, 14, 64)): f = cloud(x, y, R, i); m = sm(.04, .5, f); sh = np.clip(.42 + ((x - X) * .5 + (y - Y) * .75) / R * .34 + noise(7, i + 40, 4) * .06, .06, .95); c.put(ramp(sh, PG[1:6]), m * .8)
    for x, y, q in ((24, 30, 5), (104, 34, 6), (94, 16, 3.4), (38, 14, 3.6), (112, 58, 3)): e = E(x, y, q); c.add(hexc('#a8f050'), (e - E(x + .5, y + .6, q * .8)) * .8 + e * .16); c.add(np.array([1, 1, .8]), blur(E(x - q * .4, y - q * .4, q * .2), .2))
    sparks(c, 20, 5, '#c0ff60', 64, 64, 20, 60, (.3, .9)); return fin(c)
@art('sk:ice-spear')
def _():
    c = scene('#1c58a4', 57, 74, 74, 1.3); u, v = rot(45, 64, 64); t = np.clip(1 - np.abs(v) / np.clip(26 - u * .22, 1, 40), 0, 1) * sm(-80, 10, u) * sm(60, 20, u); emit(c, np.clip(warp(t, 3, 10, 3) * (.7 + .3 * noise(8, 8, 4)), 0, .6), ICE); c.add(hexc('#8cd0ff'), rays(116, 116, 60, 4, 10, 60, .4) * .6)
    for b, q, w, i in (((14, 46), (58, 82), 11, 1), ((46, 14), (84, 56), 11, 2), ((6, 78), (40, 106), 8, 3), ((78, 6), (108, 38), 8, 4)): shard(c, b, q, w, None, i, .85)
    shard(c, (20, 20), (113, 113), 32, None, 7, 1.08); shard(c, (24, 40), (62, 74), 11, None, 8, 1.); shard(c, (42, 22), (76, 62), 11, None, 9, 1.); c.glow(E(110, 110, 2.6), '#a8e0ff', 1.1, (2, 6, 12), 1); sparks(c, 40, 5, '#d0f0ff', 90, 90, 10, 90, (.3, 1.), 2, -135, 1.5); return fin(c)
@art('sk:lightning-storm')
def _():
    c = scene('#34349c', 59, 64, 50, 1.3); ground(c, 98, '#34344e', 5, 1.); zap(c, bolt((60, 34), (66, 112), 3, .16, 6, 3, 3.4) + bolt((30, 36), (22, 106), 5, .18, 6, 2, 1.9) + bolt((94, 36), (106, 104), 7, .18, 6, 2, 2.1), '#6a78ff', 1.); c.add(hexc('#8a94ff'), np.exp(-(np.hypot(X - 66, (Y - 112) * 2.6) / 26) ** 2) * 1.); r = np.random.default_rng(7); K = ['#07070f', '#1a1a34', '#383a66', '#6a70b0', '#c0c8ff']
    for i in range(20): x, y, R = r.uniform(0, 128), r.uniform(2, 32), r.uniform(15, 24); f = cloud(x, y, R, i); sh = np.clip(.30 + ((x - X) * .4 + (y - Y) * .7) / R * .26 + np.exp(-((X - 62) ** 2 + (Y - 40) ** 2) / 500) * .45 + noise(7, i + 40, 4) * .05, .03, .95); c.put(ramp(sh, K), sm(.04, .45, f) * .9)
    zap(c, bolt((14, 20), (84, 26), 11, .2, 6, 2, 1.1), '#7a88ff', .8); c.glow(E(66, 112, 4, 2), '#a8b4ff', 1., (2, 6, 12), 1); sparks(c, 24, 5, '#c0c8ff', 66, 110, 5, 50, (.3, .8), 3, -90, 1.2); return fin(c)
@art('sk:teleport')
def _():
    c = scene('#4a2ca0', 61, 64, 60, 1.35); VI = ['#000000', '#12062e', '#3c1c90', '#7c4cf0', '#b89cff', '#ece0ff', '#ffffff']; b = np.exp(-((X - 64) / 24) ** 2) * sm(-10, 40, Y) * (.7 + .3 * noise(9, 5, 3)); emit(c, b * .62, VI); g = G('teleport', 128, 64, 60); fg = P('M64 14a10.5 11.5 0 1 1 -.1 0Z M50 40 C56 36 72 36 78 40 C83 44 84 56 83 74 L77 76 L76 58 L75 78 L73 112 H66 L64.5 82 H63.5 L62 112 H55 L53 78 L52 58 L51 76 L45 74 C44 56 45 44 50 40Z'); n = noise(3, 5, 2); fig = fg * np.clip(sm(-1.6, 1.2, n + (X - 58) * .0 + (92 - Y) * .05 + 1), 0, 1)
    for y, r, back in ((34, 44, 1), (66, 50, 1), (98, 44, 1)): e = np.hypot(X - 64, (Y - y) * 3.4); c.glow(np.exp(-((e - r) / 2.2) ** 2) * sm(y + 1, y - 1, Y), '#7a50ff', .8, (.9, 3, 7), .7)
    c.glow(fg, '#8a60ff', 1., (3, 7, 12), 0); c.put(np.array([.05, .02, .12]), fig); e = fig * (1 - sm(0, 2.4, dist(fg))); c.add(hexc('#c8b0ff'), e * 1.); c.add(hexc('#8a60ff'), fig * sm(60, 112, Y) * .8)
    for y, r in ((34, 44), (66, 50), (98, 44)): e = np.hypot(X - 64, (Y - y) * 3.4); c.glow(np.exp(-((e - r) / 2.4) ** 2) * sm(y - 1, y + 1, Y), '#8a60ff', .9, (.9, 3, 7), .95)
    sparks(c, 44, 5, '#c8b0ff', 64, 70, 14, 62, (.4, 1.2), 3, -90, 1.2); return fin(c)
@art('sk:fire-wave')
def _():
    c = scene('#a83008', 63, 74, 60, 1.25); ground(c, 100, '#5a3626', 5, 1.); D = 'M0 122 C4 84 20 48 50 30 C76 15 108 24 116 48 C120 62 110 74 98 70 C104 58 94 48 80 54 C62 62 66 96 118 122Z'; m = P(D); r = np.hypot((X - 92) / 1.05, Y - 62); a = np.arctan2(Y - 62, X - 92)
    f = blur(m, 1.2) * np.clip(.42 + .6 * np.clip(dist(m) / 15, 0, 1), 0, 1); st = .5 + .5 * np.sin(r * .62 + a * 2.2 + noise(18, 6, 3) * .9); f = warp(f * (.62 + .42 * st), 2.2, 9, 5) * (.96 + .10 * noise(7, 3, 4)); c.mul(1 - .5 * m); emit(c, np.clip(warp(blur(m, 4), 6, 12, 8) * .5, 0, 1), FIRE); emit(c, np.clip(f * 1.12, 0, .97), FIRE)
    lk = P('M8 84 C2 68 6 54 18 44 C14 56 20 60 26 56Z M26 52 C22 36 30 22 44 14 C38 26 46 30 54 26Z M58 26 C58 12 68 4 82 2 C74 10 80 18 88 19Z M94 24 C98 14 108 10 118 12 C110 18 110 26 114 34Z'); emit(c, warp(blur(lk, .8), 2, 8, 3) * .78, FIRE); c.add(hexc('#ff9a30'), np.exp(-(np.hypot(X - 70, (Y - 120) * 2.8) / 56) ** 2) * .7); sparks(c, 40, 6, '#ff9a3a', 74, 60, 34, 72, (.3, .9), 4, -30, 1.2); return fin(c)
# ---------- благословения ----------
@art('sk:fire-gem')
def _():
    c = scene('#a81408', 31, 64, 60, 1.3); f = np.maximum.reduce([flame(64, 124, 4, 30, 3), flame(34, 126, 30, 20, 5), flame(94, 126, 26, 20, 7)]); emit(c, np.clip(f, 0, .9), ['#000000', '#3a0202', '#9c0c04', '#e8340c', '#ff8a2e', '#ffd88a', '#fffbe6']); stamp(c, 'crossed-swords', 64, 66, .86, 0, 1.1, '#ff3010'); sparks(c, 26, 5, '#ff7a2a', 64, 60, 14, 60, (.3, .8), 4, -90, 1.2); return fin(c)
@art('sk:wingfoot')
def _():
    c = scene('#7a6432', 33, 60, 60, 1.25)
    for y, x0, x1, w in ((22, 6, 60, 2), (96, 2, 60, 3), (110, 14, 76, 2), (84, 0, 40, 2)): t = np.clip((X - x0) / (x1 - x0), 0, 1); c.add(hexc('#ffe0a0'), np.exp(-((Y - y) / (w * .5)) ** 2) * t * (X < x1) * .7)
    W_ = ['M66 56 C50 52 30 40 10 14 C34 24 54 28 70 38Z', 'M66 62 C48 62 26 54 8 34 C32 44 52 44 68 48Z', 'M66 70 C50 74 30 70 12 54 C34 60 52 58 68 56Z', 'M68 78 C54 84 38 82 24 72 C40 74 54 70 68 64Z']; 
    stamp(c, 'leather-boot', 78, 68, .74, -4, 1.15, '#ffc860')
    for i, d in enumerate(W_[::-1]): m = P(d, 'translate(4 4)'); c.glow(m, '#ffd070', .35, (1, 4), 0); c.lay(m, puff(m, 6, 5) + folds(d, .8, 0), 'bone', 5 + i, amb=.08, rim=(1, .7, .3))
    q = E(70, 62, 6); c.lay(q, dome(70, 62, 6.4, 5), 'gold', 9); sparks(c, 20, 5, '#ffe0a0', 54, 60, 14, 62, (.3, .8)); return fin(c)
@art('sk:stone-block')
def _():
    c = scene('#6a5a48', 35, 64, 60, 1.3); c.add(hexc('#ffc890'), rays(64, 64, 50, 4, 30, 80, .45) * .4); sh = P2('M64 12 C50 20 36 22 22 20 C20 60 30 96 64 118Z'); c.glow(sh, '#e0a060', .6, (3, 8, 13), 0); c.lay(sh, puff(sh, 9, 8) + noise(12, 4, 4) * .7, 'stone', 4, amb=.08, rim=(.9, .5, .2)); ck = P(['M22 48 L44 54 L48 40 L64 46', 'M64 118 L58 96 L70 84 L62 72', 'M106 58 L88 62 L82 78'], sw=1.8); c.lay(ck, -blur(ck, .5) * 3, 'stone', 5, sh=0, amb=-.2); inn = P2('M64 27 C54 32 46 34 36 33 C36 62 44 86 64 102Z', sw=2.6); c.lay(inn, blur(inn, .6) * 3, 'bronze', 6); r = P('M52 48 L64 38 L76 48 M64 38 L64 86 M52 66 L64 76 L76 66', sw=5); c.lay(r, -blur(r, .6) * 4, 'stone', 7, sh=0); c.glow(P('M52 48 L64 38 L76 48 M64 38 L64 86 M52 66 L64 76 L76 66', sw=2.8), '#ff9a3c', .9, (1, 3.4, 8), .9)
    for x, y, q, i in ((12, 92, 6, 1), (114, 88, 7, 2), (104, 108, 5, 3), (24, 110, 5, 4), (14, 34, 4, 5)): b = P(f'M{x-q} {y}L{x-q*.3} {y-q}L{x+q*.8} {y-q*.5}L{x+q} {y+q*.5}L{x} {y+q*.9}Z'); c.lay(b, puff(b, q * .7), 'stone', i, amb=.05, rim=(1, .5, .2))
    return fin(c)
@art('sk:droplets')
def _():
    c = scene('#8a0a0a', 37, 64, 66, 1.3); sp = np.clip(warp(noise(16, 5, 4), 5, 9, 3) - .35, 0, 1) * np.exp(-(np.hypot(X - 64, Y - 70) / 52) ** 2); emit(c, np.clip(sp * .7, 0, .55), RED)
    for x, y, k in ((30, 60, .62), (100, 54, .56), (64, 78, 1.12)):
        d = P('M0 -42 C6 -22 26 -4 26 14 C26 30 14 40 0 40 C-14 40 -26 30 -26 14 C-26 -4 -6 -22 0 -42Z', f'translate({x} {y}) scale({k})'); c.glow(d, '#ff2010', .7, (2, 6, 11), 0); q = np.hypot((X - x) / (26 * k), (Y - y - 13 * k) / (27 * k)); v = np.clip(.40 - .30 * q + np.exp(-((X - x - 8 * k) ** 2 + (Y - y - 24 * k) ** 2) / (150 * k * k)) * .45, .04, 1); c.put(ramp(v, ['#160001', '#5c0305', '#b80e0e', '#ff4a2c', '#ffc0a0']), d); e = d * (1 - sm(0, 3.4 * k, dist(d))); c.mul(1 - e * .55); c.add(np.array([1, .92, .88]), blur(P('M-15 8 C-14 -2 -8 -10 -4 -18 C-4 -8 -9 0 -10 12 C-11 18 -16 16 -15 8Z', f'translate({x} {y}) scale({k})'), .5) * .9); c.add(hexc('#ff7a50'), blur(P('M20 20 C16 32 8 36 0 37', f'translate({x} {y}) scale({k})', sw=2), .5) * .6)
    sparks(c, 22, 5, '#ff4a30', 64, 66, 24, 60, (.4, 1.2)); return fin(c)
