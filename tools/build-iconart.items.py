# Предметы, камни, сферы, склянки, знаки меню. Выполняется внутри build-iconart.py
ART = {}
def art(*n): return lambda f: [ART.__setitem__(k, f) for k in n] and f
@art('battle-axe')
def _():
    c = C(); T = 'rotate(42 64 64)'; u, v = rot(42)
    shaft = P('M61 14 L67 14 L68 122 L60 122Z', T); H = np.sqrt(np.clip(1 - (u / 4.2) ** 2, 0, 1)) * 4 + noise(3, 5, 3) * .15; c.lay(shaft, H, 'wood', 3)
    wrap = P('M59 78 L69 78 L69 114 L59 114Z', T); c.lay(wrap, np.sqrt(np.clip(1 - (u / 5.2) ** 2, 0, 1)) * 5 + np.abs(((v * .9 + u * .45) / 4.2) % 1 - .5) * -2.2, 'dleather', 4)
    c.lay(P('M58 112 L70 112 L71 118 L64 126 L57 118Z', T), puff(P('M58 112 L70 112 L71 118 L64 126 L57 118Z', T), 5), 'bronze')
    b = 'M68 27 C78 24 86 14 92 4 C108 18 113 42 104 66 C94 58 82 52 68 52Z'; b2 = 'M60 30 C50 28 42 22 37 13 C26 26 24 44 31 60 C40 53 48 50 60 50Z'; m = np.maximum(P(b, T), P(b2, T))
    c.lay(m, bev(m, 5, .55) + noise(26, 7, 3) * .5, 'iron', 6)
    e = np.maximum(P('M92 4 C108 18 113 42 104 66 C100 62.5 97 60 94 58.5 C100 42 97 26 86.5 12Z', T), P('M37 13 C26 26 24 44 31 60 L37 55.5 C32 44 33 29 41 18.5Z', T)); d = dist(e); c.lay(e, d * .55, 'steel', 8, sh=0, wear=1.6, amb=.12)
    gr = np.maximum(P('M72 34 C80 32 85 27 88 22 C93 33 93 44 90 51 C84 47 79 45 72 45Z M78 39.5 a3.4 3.4 0 1 0 6.8 0 a3.4 3.4 0 1 0 -6.8 0', T, sw=1.2), P('M56 36 C49 35 45 31 42 28 C38 37 39 45 41 50 C46 46 50 45 56 45Z', T, sw=1.2)); c.lay(gr, blur(gr, .5) * 1.6, 'gold', 9, sh=.8)
    k = P('M57 22 L71 22 L73 40 L71 58 L57 58 L55 40Z', T); c.lay(k, puff(k, 7, 6), 'dark', 10); c.lay(P(['M56 27 L72 27', 'M56 53 L72 53'], T, sw=3), np.sqrt(np.clip(1 - (u / 8.6) ** 2, 0, 1)) * 5, 'gold', 11)
    c.lay(P('M60 22 L64 8 L68 22Z', T), bev(P('M60 22 L64 8 L68 22Z', T), 4, .9), 'steel', 12); X0 = 64 - 0; p = P('M58 40 L64 33 L70 40 L64 47Z', T); c.gem(p, '#d8241a', [], glow=1); c.add(hexc('#ff6a40'), blur(P('M61 38 L64 35 L65 37Z', T), .4) * 1.4); c.glow(p * .0, '#ff3018'); blood = np.clip(noise(6, 31, 4) - .35 + sm(12, 0, d) * e * .7, 0, 1) * e * sm(40, 70, X); c.put(hexc('#6a0a06'), np.clip(blood * 1.5, 0, .75)); return c.outline()
@art('visored-helm')
def _():
    c = C(); bk = P2('M64 100 L64 122 C50 122 38 118 30 110 L36 92Z'); c.lay(bk, puff(bk, 14, 6), 'dark', 2)
    dm = P2('M64 8 C42 8 28 24 27 48 L26 74 C27 90 32 98 38 104 L64 112Z'); H = np.sqrt(np.clip(1 - ((X - 64) / 42) ** 2 - np.clip((50 - Y) / 46, 0, 1) ** 2, 0, 1)) * 34; c.lay(dm, H + noise(12, 3) * .25, 'iron', 3)
    fc = P2('M64 48 L30 44 C28 60 29 78 34 92 C42 104 54 112 64 122Z'); H2 = np.sqrt(np.clip(1 - ((X - 64) / 44) ** 2, 0, 1)) * 34 + np.clip(9 - np.abs(X - 64), 0, 9) * .9 + sm(122, 60, Y) * 6; c.lay(fc, H2 + bev(fc, 2.4, .5), 'steel', 5)
    sl = P2('M60 57 L33 53 L34 61 L60 66Z'); c.put(np.array([.012, .008, .01]), blur(sl, .3)); c.add(hexc('#ff4a14'), blur(P2('M53 60.5 L45 59 L45 61.4 L53 63Z'), .7) * .95); c.add(hexc('#ff4a14'), blur(P2('M53 60.5 L45 59 L45 61.4 L53 63Z'), 3) * .5)
    br = P2(['M54 76 L52 96', 'M47 74 L45.5 92', 'M40.5 72 L40 86'], sw=2.6); c.put(np.array([.012, .009, .01]), blur(br, .25)); hl = P2(['M55.9 77 L53.9 96', 'M48.9 75 L47.4 92', 'M42.4 73 L41.9 86'], sw=.7); c.add(hexc('#fff0d0'), hl * .4)
    rm = P2('M64 45 L28 41', sw=6); c.lay(rm, np.maximum(0, blur(rm, .8) * 3.4) + np.sqrt(np.clip(1 - ((X - 64) / 44) ** 2, 0, 1)) * 30, 'gold', 6); cr = P2('M64 7 L60.5 9 L59.5 46 L61 66 L64 72Z'); c.lay(cr, puff(cr, 4.4, 4), 'gold', 7)
    ed = P2('M34 92 C42 104 54 112 64 122', sw=3); c.lay(ed, blur(ed, .7) * 3, 'gold', 8); c.rivets([(x, y) for a, y in ((9, 45.2), (20, 43.8), (31, 42.3)) for x in (64 - a, 64 + a)], 1.7, 'steel'); scr = P(['M36 30 L50 20', 'M74 18 L88 34', 'M40 84 L56 104', 'M80 74 L88 88'], sw=.5); c.mul(1 - scr * .5)
    return c.outline()
@art('breastplate')
def _():
    c = C(); inn = P('M44 20 C52 30 76 30 84 20 L84 34 L44 34Z'); c.lay(inn, puff(inn, 8), 'dleather', 2)
    fa = P2('M64 86 L40 84 C36 96 33 106 31 116 L48 121 L64 114Z'); c.lay(fa, np.sqrt(np.clip(1 - ((X - 64) / 44) ** 2, 0, 1)) * 20 + ((Y - 86 + np.abs(X - 64) * .12) % 10) * -.55, 'iron', 3); 
    for y in (96, 106): q = P2(f'M64 {y} L36 {y-1.6}', sw=1.2); c.lay(q * fa, blur(q, .5) * 2, 'gold', 4)
    b = P2('M64 32 C56 32 50 26 47 17 L36 20 C34 30 33 38 28 46 C30 62 34 76 41 88 L64 92Z'); H = np.sqrt(np.clip(1 - ((X - 64) / 40) ** 2, 0, 1)) * 22; H += dome(46, 50, 25, 7, 23) + dome(82, 50, 25, 7, 23) + np.clip(3 - np.abs(X - 64), 0, 3) * 1.1 - folds(['M64 71 C54 73 46 70 38 64'], 3, 2.2, two=True) - folds(['M64 81 C54 82 48 80 41 76'], 2.4, 1.8, two=True); c.lay(b, H + bev(b, 2.4, .6), 'steel', 5)
    tr = P2(['M64 33 C55 33 49 27 46 17', 'M34 21 C33 32 32 39 28 46'], sw=4); c.lay(tr, blur(tr, .9) * 4, 'gold', 6); bl = P2('M64 90 L39 86', sw=7, cap='butt'); c.lay(bl, blur(bl, .8) * 4 + np.sqrt(np.clip(1 - ((X - 64) / 40) ** 2, 0, 1)) * 14, 'dleather', 7); bk = P('M56 83 H72 V97 H56Z M61 87.5 H67 V92.5 H61Z'); bk = P('M56.5 85 H71.5 V96 H56.5Z', sw=3.2); c.lay(bk, blur(bk, .6) * 3.5, 'gold', 8)
    en = P2(['M64 38 L64 62', 'M64 42 C57 44 53 49 54 56 C55 60 60 59 60 55', 'M64 62 C60 66 55 66 50 63'], sw=1.5); c.lay(en, blur(en, .45) * 1.8, 'gold', 9, sh=.7); g = P('M64 41 L69 48 L64 56 L59 48Z'); c.gem(g, '#c21d14', [([(64, 41), (69, 48), (64, 48)], .7), ([(64, 41), (59, 48), (64, 48)], .95), ([(64, 56), (69, 48), (64, 48)], .25), ([(64, 56), (59, 48), (64, 48)], .45)]); c.add(hexc('#ff3a20'), blur(g, 3) * .4)
    pa = P2('M48 14 C32 8 14 16 8 36 C7 48 9 56 13 62 L31 52 C33 38 38 28 48 14Z'); H = dome(28, 38, 27, 19, 32) + dome(100, 38, 27, 19, 32); c.lay(pa, H + bev(pa, 2.5, .6) - (((Y + np.abs(X - 64) * .5 - 6) % 13) / 13) * 3.4, 'iron', 10); pe = P2(['M48 14 C32 8 14 16 8 36 C7 48 9 56 13 62'], sw=3.4); c.lay(pe, blur(pe, .8) * 3.6, 'gold', 11); c.rivets([(40, 24), (88, 24), (34, 48), (94, 48), (20, 25), (108, 25)], 2, 'gold')
    return c.outline()
def cut(shape):
    """огранка: внешний контур, площадка"""
    if shape == 'oct': o = [(64 + 50 * math.cos(a), 64 + 54 * math.sin(a)) for a in (math.radians(22.5 + 45 * i) for i in range(8))]; k = .56
    elif shape == 'sq': o = [(30, 14), (98, 14), (114, 30), (114, 98), (98, 114), (30, 114), (14, 98), (14, 30)]; k = .6
    elif shape == 'hex': o = [(64 + 54 * math.sin(a), 64 - 56 * math.cos(a)) for a in (math.radians(60 * i) for i in range(6))]; k = .56
    elif shape == 'drop': o = [(64, 6), (84, 30), (102, 58), (106, 80), (94, 104), (64, 120), (34, 104), (22, 80), (26, 58), (44, 30)]; k = .58
    elif shape == 'dia': o = [(64, 5), (92, 30), (114, 64), (92, 98), (64, 123), (36, 98), (14, 64), (36, 30)]; k = .56
    elif shape == 'shield': o = [(30, 12), (64, 8), (98, 12), (114, 40), (106, 76), (64, 121), (22, 76), (14, 40)]; k = .58
    else: o = [(64 + 55 * math.cos(a), 64 + 55 * math.sin(a)) for a in (math.radians(15 + 30 * i) for i in range(12))]; k = .58
    cy = {'drop': 72, 'shield': 56}.get(shape, 64); return o, k, cy
def gemstone(col, icon, shape, gs=58, seed=1):
    def f():
        c = C(); o, k, cy = cut(shape); n = len(o); q = [(64 + (x - 64) * k, cy + (y - cy) * k) for x, y in o]; m = P('M' + 'L'.join(f'{x} {y}' for x, y in o) + 'Z'); r = np.random.default_rng(seed); fs = []; hc = hexc(col); sat = hc / hc.max(); 
        for i in range(n):
            j = (i + 1) % n; mx = ((o[i][0] + o[j][0]) / 2 - 64, (o[i][1] + o[j][1]) / 2 - cy); l = math.hypot(*mx); d = (mx[0] * L[0] + mx[1] * L[1]) / l; b = .46 + .40 * d + r.uniform(-.06, .06); mid = ((o[i][0] + o[j][0]) / 2, (o[i][1] + o[j][1]) / 2); fs += [([o[i], mid, q[i]], b + .10), ([mid, o[j], q[j]], b - .08), ([mid, q[j], q[i]], b + .02)]
        fs.append((q, .30)); deep = np.clip(sat ** 1.45, 0, 1) * .66; c.gem(m, deep, fs, seed)
        t = P('M' + 'L'.join(f'{x} {y}' for x, y in q) + 'Z'); g = np.exp(-((X - 72) ** 2 + (Y - cy - 14) ** 2) / 700); c.add(deep, t * g * .75); c.add(sat, t * np.clip(noise(12, seed, 4), 0, 2) * .10); c.mul(1 - t * (.30 + .32 * sm(cy + 10, cy - 34, Y)))
        ed = P(['M' + 'L'.join(f'{x} {y}' for x, y in q) + 'Z'] + [f'M{a[0]} {a[1]}L{b[0]} {b[1]}' for a, b in zip(o, q)], sw=.9); c.add(np.clip(sat * .5 + .5, 0, 1), ed * (.25 + .6 * sm(100, 30, X * .6 + Y * .7)) ); eo = P('M' + 'L'.join(f'{x} {y}' for x, y in o) + 'Z', sw=2.2); c.add(np.clip(sat * .5 + .5, 0, 1), eo * m * (.12 + .85 * sm(95, 40, X * .55 + Y * .75))); c.mul(1 - eo * m * .6 * sm(75, 110, X * .55 + Y * .75))
        s = G(icon, gs, 64, cy); c.shade(s, .8, .8, 1.2, .75); c.glow(s, sat, .85, (1, 3.4, 8), .95)
        for x, y, z in ((o[-2 if n == 12 else 0][0] * .5 + 20, cy - 34, 7), (92, cy + 32, 4)): st = np.exp(-np.abs(X - x) * 9 / z - np.abs(Y - y) / z * 1.1) + np.exp(-np.abs(Y - y) * 9 / z - np.abs(X - x) / z * 1.1); c.add(np.array([1, 1, 1.]), st * m * .9)
        return c.outline(1.3)
    return f
for i, (k, v, ic, sh, gs) in enumerate((('multi', '#c9d334', 'thrown-daggers', 'dia', 56), ('power', '#e0402a', 'biceps', 'sq', 62), ('area', '#e09a3a', 'expand', 'round', 50), ('haste', '#3fc48a', 'stopwatch', 'oct', 58), ('fire', '#ff6a1a', 'flame', 'drop', 58), ('cold', '#58b8ff', 'snowflake-2', 'hex', 60), ('light', '#8088ff', 'lightning-helix', 'dia', 56), ('leech', '#d01c22', 'droplets', 'drop', 56), ('echo', '#a868e8', 'echo-ripples', 'round', 56), ('cull', '#b4a890', 'guillotine', 'shield', 54), ('corpse', '#6ecb40', 'mine-explosion', 'hex', 60), ('pen', '#e08a3c', 'armor-punch', 'shield', 56), ('conc', '#f04a90', 'concentric-crescents', 'round', 56), ('prec', '#f0dc60', 'eye-target', 'sq', 62), ('long', '#48b4e0', 'hourglass', 'oct', 56), ('trig', '#50d088', 'target-shot', 'dia', 56), ('curse', '#a040e0', 'cursed-star', 'hex', 60))): ART['gem:' + k] = gemstone(v, ic, sh, gs, i + 3)
def flask(liq, bright, deep):
    def f():
        c = C(); m = P('M52 30 L52 48 C34 54 22 68 22 86 C22 108 40 122 64 122 C88 122 106 108 106 86 C106 68 94 54 76 48 L76 30Z'); r = np.hypot((X - 64) / 42, (Y - 85) / 37)
        c.put(np.array([.10, .10, .10]) + .12 * (1 - r)[..., None].clip(0, 1), m * .72); lv = 68 + np.sin(X * .16) * .8; inn = P('M55 30 L55 50 C38 56 26 70 26 86 C26 106 42 118 64 118 C86 118 102 106 102 86 C102 70 90 56 73 50 L73 30Z'); lq = inn * sm(lv - .5, lv + .5, Y)
        v = np.clip(.62 - r * .55 + np.exp(-((X - 74) ** 2 + (Y - 100) ** 2) / 420) * .55 + warp(noise(16, 4, 4), 5, 14, 3) * .10 + np.exp(-(Y - lv) / 3.) * .12, 0, 1); c.put(ramp(v, deep), lq); top = E(64, 68, 37, 5.5) * inn; c.put(ramp(np.clip(.55 + (64 - X) / 90 - (Y - 68) / 40, 0, 1), deep), top * .95); c.add(hexc(bright), P('M28 70 C36 75 92 75 100 70', sw=.8) * .7)
        for x, y, q in ((50, 92, 3), (58, 104, 2), (78, 88, 2.4), (70, 78, 1.6), (44, 80, 1.6), (84, 101, 1.7)): c.add(hexc(bright), (E(x, y, q) - E(x + .4, y + .5, q * .74)) * .7)
        c.mul(1 - .75 * m * sm(.80, 1.06, r) * sm(48, 60, Y)); c.add(np.array([1., .97, .9]), blur(P('M31 78 C33 68 40 60 48 57 C42 64 38 72 37 84 C36 92 30 90 31 78Z'), .7) * .85); c.add(np.array([1., .9, .8]), blur(P('M97 98 C92 108 82 114 74 115.5', sw=1.8), .5) * .5); c.add(np.array([1, 1, 1.]), blur(P('M56 34 L56 46', sw=2.2), .4) * .6)
        ln = P(['M22 86 C22 68 34 54 52 48', 'M106 86 C106 108 88 122 64 122 C40 122 22 108 22 86'], sw=1.4); c.add(np.array([.8, .75, .7]), ln * .35)
        cb = P('M22 92 C30 104 48 111 64 111 C80 111 98 104 106 92 L103 102 C94 114 80 120.5 64 121 C48 120.5 34 114 25 102Z'); c.lay(cb, blur(cb, 1) * 4, 'bronze', 5); cg = P(['M64 111 L64 90', 'M41 106 L36 88', 'M87 106 L92 88'], sw=3.4); c.lay(cg, blur(cg, .8) * 3.4, 'bronze', 6); c.rivets([(64, 89), (36, 87), (92, 87)], 3, 'gold')
        co = P('M54 10 L74 10 L75.5 28 L52.5 28Z'); c.lay(co, np.sqrt(np.clip(1 - ((X - 64) / 12.5) ** 2, 0, 1)) * 11, 'wood', 7); nk = P('M49 27 H79 V36 H49Z'); c.lay(P('M50 31.5 H78', sw=8), np.sqrt(np.clip(1 - ((X - 64) / 18.5) ** 2, 0, 1)) * 14 + blur(P('M50 31.5 H78', sw=6), .9) * 4, 'gold', 8); nk = P('M52 47 C58 50 70 50 76 47', sw=4); c.lay(nk, blur(nk, .8) * 3 + np.sqrt(np.clip(1 - ((X - 64) / 17) ** 2, 0, 1)) * 8, 'bronze', 9); w = P(['M55 14 L73 20', 'M73 14 L55 20'], sw=1.8); c.lay(w, blur(w, .5) * 2.4, 'dleather', 10)
        c.add(hexc(bright), blur(lq, 6) * (1 - c.a) * .5); return c.outline()
    return f
ART['flask-hp'] = flask('hp', '#ff6a48', ['#1a0002', '#5c0306', '#ad0f10', '#ee3a24', '#ffb48c']); ART['flask-mp'] = flask('mp', '#6ab0ff', ['#010618', '#05205c', '#0e4db8', '#3a92f0', '#b4e4ff'])
@art('crossbow')
def _():
    c = C(); T = 'rotate(42 64 64)'; u, v = rot(42); cyl = lambda w, h: np.sqrt(np.clip(1 - (u / w) ** 2, 0, 1)) * h
    st = P(['M12 50 L64 82 L116 50'], T, sw=1.5); c.lay(st, blur(st, .4) * 1.5, 'bone', 2, sh=.4)
    sk = P('M58 16 L70 16 L71 74 L69 92 C75 104 78 112 77 124 L55 124 C54 112 55 104 59 92 L57 74Z', T); c.lay(sk, cyl(12, 9) + bev(sk, 2, .6), 'wood', 3); gr = P('M62 20 L66 20 L66 78 L62 78Z', T); c.lay(gr, gr * 0 - blur(gr, .4) * 2, 'dark', 4, sh=0)
    lm = P2('M64 24 C46 22 24 30 9 52 L14 55 C28 40 46 35 64 36Z', '') ; T2 = T; lm = P(['M64 22 C46 20 23 29 8 52 L14 56 C28 41 46 36 64 37Z', 'M64 22 C82 20 105 29 120 52 L114 56 C100 41 82 36 64 37Z'], T); c.lay(lm, puff(lm, 6, 5), 'iron', 5)
    tp = P(['M8 52 L14 56 L19 50 L13 45Z', 'M120 52 L114 56 L109 50 L115 45Z', 'M42 24 L46 38 L40 41 L35 27Z', 'M86 24 L82 38 L88 41 L93 27Z'], T); c.lay(tp, puff(tp, 3, 3), 'gold', 6); bl = P('M54 20 L74 20 L76 40 L52 40Z', T); c.lay(bl, puff(bl, 5, 5), 'dark', 7); q = P(['M54 23 L74 23', 'M52 38 L76 38'], T, sw=2.6); c.lay(q, blur(q, .6) * 3, 'gold', 8)
    nt = P('M56 72 L72 72 L72 84 L56 84Z', T); c.lay(nt, puff(nt, 4, 4), 'steel', 9); b = P('M62.6 4 L65.4 4 L65.6 80 L62.4 80Z', T); c.lay(b, cyl(1.8, 2.4), 'wood', 10, amb=.15); hd = P('M64 -8 L70 10 L64 7 L58 10Z', T); c.lay(hd, dist(hd) * 1.3, 'steel', 11, amb=.12); fl = P(['M64 64 L69 70 L69 80 L64 78Z', 'M64 64 L59 70 L59 80 L64 78Z'], T); c.lay(fl, bev(fl, 1, .8), 'blood', 12)
    bt = P('M55 116 L77 116 L78 125 L54 125Z', T); c.lay(bt, puff(bt, 4, 4), 'gold', 13); wr = P('M57 92 L71 92 L74 104 L55.5 104Z', T); c.lay(wr, cyl(11, 9) - np.abs(((v + u * .35) / 4) % 1 - .5) * 2, 'dleather', 14); return c.outline()
@art('wizard-staff')
def _():
    c = C(); T = 'rotate(40 64 64)'; u, v = rot(40); sh = P('M61 40 C59 60 66 74 62 92 C60 104 63 116 62 126 L67 126 C67 112 69 100 68 88 C71 72 66 58 68 40Z', T); c.lay(sh, puff(sh, 4, 4) + np.sin(v * .55 + u) * .35, 'wood', 3); wr = P('M59 66 L71 66 L70 86 L60 86Z', T); c.lay(wr, np.sqrt(np.clip(1 - ((u - .6) / 6) ** 2, 0, 1)) * 5 - np.abs(((v + u * .5) / 4) % 1 - .5) * 2, 'dleather', 4)
    ox, oy = 64 + 38 * math.sin(math.radians(40)), 64 - 38 * math.cos(math.radians(40)); bk = P('M64 46 C50 38 46 24 52 8 C54 20 57 30 66 38Z', T); c.glow(E(ox, oy, 13), '#3f7cff', .5, (4, 9, 15), 0)
    o = E(ox, oy, 14.5); r = np.hypot(X - ox, Y - oy) / 14.5; n = warp(noise(8, 5, 4), 4, 8, 3); c.put(ramp(np.clip(.78 - r * .62 + n * .16 + np.exp(-((X - ox - 4) ** 2 + (Y - oy - 5) ** 2) / 40) * .4, 0, 1), ['#030824', '#143a9c', '#3f7cff', '#9fd4ff', '#ffffff']), o); c.add(np.array([1, 1, 1.]), blur(E(ox - 5, oy - 6, 3.2, 2.4), .5) * .9)
    cl = P(['M58 50 C44 40 38 20 50 2 C48 18 52 30 62 40Z', 'M70 50 C84 40 90 20 78 2 C80 18 76 30 66 40Z'], T); c.lay(cl, puff(cl, 5, 4.5), 'bronze', 6, rim=(.25, .45, 1.)); k = P('M56 42 L72 42 L74 54 L64 60 L54 54Z', T); c.lay(k, puff(k, 6, 6), 'gold', 7); g = P('M64 45 L68 50 L64 56 L60 50Z', T); c.gem(g, '#3f7cff', [], 2); c.add(hexc('#a8ccff'), g * .4)
    sp = P(['M60 52 L50 60', 'M68 52 L78 60'], T, sw=2.6); c.lay(sp, blur(sp, .6) * 3, 'gold', 8); e = P('M59 118 L70 118 L64.5 131Z', T); c.lay(e, puff(e, 4, 4), 'bronze', 9); rn = P(['M63 92 l3 3 l-3 3 M66 101 l-3 3 l3 3'], T, sw=1); c.glow(rn, '#4f8cff', .9, (.6, 2), 1); return c.outline()
def hand(c, T, sty, seed=1, dim=1.):
    """перчатка тыльной стороной, пальцами вверх"""
    mt = sty == 'steel'; F = [((45, 62), (36, 24), 10.5), ((57, 58), (53, 13), 11), ((69, 58), (70, 14), 11), ((81, 63), (87, 27), 10)]; base = {'steel': 'iron', 'leather': 'leather', 'dark': 'dleather'}[sty]
    th = 'M92 90 C102 82 108 70 112 56'; 
    for i, d in enumerate([(th, 12.5)] + [(f'M{a[0]} {a[1]}L{b[0]} {b[1]}', w) for a, b, w in F]):
        m = P(d[0], T, sw=d[1]); H = puff(m, d[1] / 2, d[1] * .42); c.lay(m, H, 'dark' if mt else base, seed + i, sh=.85)
        if mt:
            if i == 0: seg_ = [((93, 88), (102, 78)), ((104, 75), (109, 64)), ((110, 61), (113, 53))]
            else: a, b, w = F[i - 1]; f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); seg_ = [(f(.12), f(.42)), (f(.52), f(.74)), (f(.84), f(1.05))]
            for j, (p, q) in enumerate(seg_): s = P(f'M{p[0]} {p[1]}L{q[0]} {q[1]}', T, sw=d[1] * (.93 - j * .05), cap='butt' if j < 2 else 'round'); c.lay(s, puff(s, d[1] / 2, d[1] * .46), 'steel', seed + i * 7 + j, sh=.8)
        else: q = P(d[0], T, sw=d[1]); 
    pl = P('M38 62 C46 55 80 54 88 63 L93 88 C90 98 80 102 64 102 C48 102 40 98 38 90Z', T); c.lay(pl, puff(pl, 13, 8), 'steel' if mt else base, seed + 40)
    if mt:
        kn = P(['M45 63 L45.1 63', 'M57 59 L57.1 59', 'M69 59 L69.1 59', 'M81 64 L81.1 64'], T, sw=7.6); c.lay(kn, puff(kn, 3.8, 3.8), 'gold', seed + 41); q = P(['M42 76 C54 71 76 71 89 78', 'M43 88 C54 83 78 83 90 90'], T, sw=1.3); c.lay(q, -blur(q, .4) * 2, 'dark', 5, sh=0); e = P('M64 72 L71 81 L64 91 L57 81Z', T, sw=1.6); c.lay(e, blur(e, .5) * 2, 'gold', seed + 42)
    else:
        q = P(['M50 66 L53 90', 'M63 63 L63 92', 'M76 65 L73 90'], T, sw=2.6); c.mul(1 - blur(q, .5) * .45); c.stitch('M50 66 L53 90 M63 63 L63 92 M76 65 L73 90', T); s = P('M37 84 L92 82 L93 91 L38 93Z', T); c.lay(s, puff(s, 3, 3), 'dleather' if base == 'leather' else 'leather', seed + 43); b = P('M58 81.5 H71 V93.5 H58Z', T, sw=2.4); c.lay(b, blur(b, .5) * 3, 'gold', seed + 44)
    cf = P('M40 96 L88 96 C92 106 98 116 101 124 C80 131 48 131 27 124 C31 116 37 106 40 96Z', T); c.lay(cf, puff(cf, 16, 11), 'iron' if mt else base, seed + 45)
    for d, w in (('M39 97 C52 102 76 102 89 97', 4.2), ('M28 122 C48 129 80 129 100 122', 4.6)): q = P(d, T, sw=w); c.lay(q, blur(q, .8) * 3.8, 'gold' if mt else 'bronze', seed + 46)
    if not mt: c.stitch('M34 113 C52 119 76 119 94 113', T)
    else: q = P(['M64 104 L64 122', 'M50 103 L45 120', 'M78 103 L83 120'], T, sw=1.6); c.lay(q, blur(q, .5) * 2, 'gold', seed + 47)
    return c
@art('gauntlet')
def _(): return hand(C(), 'rotate(14 64 64) translate(4 6) scale(.95 .92)', 'steel', 3).outline()
@art('gloves')
def _(): c = hand(C(), 'translate(128 0) scale(-1 1) rotate(14 64 64) translate(36 -2) scale(.74 .74)', 'dark', 3); c.mul(.72); return hand(c, 'rotate(12 64 64) translate(30 21) scale(.78 .77)', 'leather', 20).outline()
def boot(c, T, sty, seed=1):
    mt = sty == 'steel'; B = 'M40 6 L82 6 C80 26 78 44 80 60 C84 74 98 82 112 90 C122 96 124 106 122 114 L42 114 C36 108 36 96 38 84 C42 60 42 36 40 6Z'; m = P(B, T); so = P('M36 108 L123 108 L123 119 L78 119 L74 114 L62 114 L60 122 L37 122Z', T)
    if sty == 'cloth':
        m = P('M36 40 L80 38 C78 54 80 66 90 74 C100 82 112 80 116 66 C114 58 106 60 107 67 C102 62 106 52 115 54 C128 58 126 82 116 94 C108 106 90 112 70 112 L38 112 C32 100 34 70 36 40Z', T); c.lay(m, puff(m, 18, 13) + folds('M42 60 C54 66 66 66 78 58 M40 74 C56 82 72 80 84 72 M42 90 C56 96 66 94 78 86', 3, 2, T), 'violet', seed)
        s = P('M36 107 C60 112 92 110 112 98', T, sw=6); c.lay(s, blur(s, 1) * 5, 'dleather', seed + 1); q = P('M35 42 L81 40', T, sw=10); c.lay(q, blur(q, 1.4) * 7, 'gold', seed + 2); q = P(['M44 84 C54 74 66 78 66 88 C66 96 54 96 55 88', 'M70 84 C80 82 92 86 100 82'], T, sw=2); c.lay(q, blur(q, .5) * 2.4, 'gold', seed + 3); g = P('M58 35 L64 41 L58 47 L52 41Z', T); c.gem(g, '#38a0ff', [], 2); c.add(hexc('#8fd0ff'), blur(g, .6) * .6); return c
    c.lay(so, puff(so, 4, 4), 'dark' if mt else 'dleather', seed); c.lay(m, puff(m, 20, 15) + (0 if mt else folds('M44 62 C56 70 68 68 78 62 M42 74 C56 82 70 78 82 72 M92 86 C90 94 92 100 94 106', 3, 2.4, T)), 'iron' if mt else 'leather', seed + 1)
    if mt:
        for i, d in enumerate(('M100 84 C116 90 124 100 122 113 L104 113 C106 102 104 92 100 84Z', 'M86 74 C96 82 106 88 110 113 L92 113 C94 98 90 84 80 76Z', 'M76 66 C90 78 98 94 97 113 L78 113 C80 98 76 84 66 74Z', 'M38 74 C52 82 70 78 80 66 C86 82 86 100 84 113 L40 113 C35 100 36 88 38 74Z')): q = P(d, T); c.lay(q, puff(q, 10, 8), 'steel', seed + 3 + i, sh=.85); e = P(d, T, sw=1.2) * q; c.add(hexc('#fff0d0'), e * .10)
        sh = P('M42 10 C52 16 72 16 81 10 C78 32 78 46 81 62 C70 72 52 74 41 68 C43 48 44 30 42 10Z', T); c.lay(sh, puff(sh, 16, 13) + folds('M66 14 C64 34 64 50 66 70', 3, 3, T), 'steel', seed + 8); q = P(['M39 10 C52 16 70 16 84 10', 'M40 69 C54 75 70 72 82 62'], T, sw=4.6); c.lay(q, blur(q, .8) * 4, 'gold', seed + 9); kn = P('M50 -2 L82 -4 C88 10 84 22 72 28 C58 24 50 14 50 -2Z', T); c.lay(kn, puff(kn, 12, 10), 'iron', seed + 10); q = P('M52 1 C52 14 60 23 72 27 C83 21 86 10 81 0', T, sw=2.6); c.lay(q, blur(q, .6) * 3, 'gold', seed + 11); c.rivets([], 2) if 0 else None
    else:
        q = P('M36 4 C50 10 72 10 86 4 L88 24 C72 32 50 32 34 24Z', T); c.lay(q, puff(q, 8, 7), 'dleather', seed + 3); c.stitch('M37 21 C52 28 70 28 85 21', T); 
        for d in ('M40 44 C54 50 68 50 80 44', 'M38 84 C56 90 74 84 90 76'): q = P(d, T, sw=7); c.lay(q, blur(q, .9) * 5, 'dleather', seed + 4); 
        for x, y in ((62, 48.5), (62, 87)): q = P(f'M{x-5} {y-5.5}h10v11h-10z', T, sw=2.4); c.lay(q, blur(q, .5) * 3, 'gold', seed + 5)
        c.stitch('M96 88 C94 96 95 102 97 107 M46 92 C44 98 44 102 45 106', T); q = P('M39 107 L122 107', T, sw=2); c.mul(1 - blur(q, .6) * .5)
    return c
@art('metal-boot')
def _(): return boot(C(), 'translate(-9 9) scale(.98 .93)', 'steel', 3).outline()
@art('leather-boot')
def _(): return boot(C(), 'translate(-9 3) scale(.98 1)', 'leather', 5).outline()
@art('boots')
def _(): c = boot(C(), 'translate(18 -20) scale(.84)', 'cloth', 5); c.mul(.62); return boot(c, 'translate(-12 8) scale(.94)', 'cloth', 15).outline()
@art('hood')
def _():
    c = C(); m = P2('M64 5 C46 14 28 36 24 62 C22 80 14 98 8 110 C26 118 46 122 64 122Z'); c.lay(m, puff(m, 30, 22) + folds(['M56 12 C40 30 30 52 30 76 C28 92 22 104 18 112', 'M34 78 C34 94 32 106 30 116', 'M44 100 C44 108 42 114 42 120'], 4, 3.4, two=True), 'green', 3)
    op = P2('M64 26 C48 32 38 48 37 66 C38 84 48 96 64 104Z'); q = P2('M64 24 C47 30 36 47 35 66 C36 86 47 98 64 106', sw=6); c.lay(q, blur(q, 1.2) * 6, 'leather', 5); c.stitch('M64 21.5 C45 28 33 46 32.5 66 C34 88 46 100 64 108.5', two=True); c.put(np.array([.012, .010, .012]), blur(op, .5)); c.add(hexc('#5a4a38'), blur(P2('M64 74 C56 74 52 80 53 88 C56 95 60 98 64 99Z'), 2) * .30)
    mk = P2('M64 80 C54 76 46 74 38 70 C40 86 49 97 64 104Z'); c.lay(mk, puff(mk, 20, 9) + folds(['M64 88 C54 86 46 82 40 77', 'M64 96 C58 95 52 92 47 88'], 3, 1.6, two=True), 'dark', 6, sh=0, det=.5, amb=-.08); ey = P2('M59 61 C54 57 49 57 46 59 C49 63 54 64 59 61Z'); c.glow(ey, '#d8c040', .8, (.8, 3), .7)
    cl = E(64, 109, 7.5); c.lay(cl, dome(64, 109, 8, 5), 'gold', 8); g = E(64, 109, 4); c.gem(g, '#3da04a', [], 2); c.add(np.array([.8, 1, .8]), blur(E(62.6, 107.4, 1.3), .3)); return c.outline()
@art('leather-armor')
def _():
    c = C(); inn = P('M44 14 C52 24 76 24 84 14 L84 30 L44 30Z'); c.lay(inn, puff(inn, 8), 'dleather', 2); b = P2('M64 28 C54 26 48 18 45 10 L28 16 C28 28 26 38 18 48 C26 60 30 74 30 88 L32 104 L64 110Z'); c.lay(b, puff(b, 22, 14) + dome(46, 48, 22, 4, 18) + dome(82, 48, 22, 4, 18) - folds(['M62 66 C50 68 40 64 33 58', 'M36 84 C44 88 52 88 58 86'], 4, 2, two=True), 'leather', 3)
    pn = P2('M34 62 C44 70 54 70 60 68 L60 100 L34 96Z'); c.lay(pn, puff(pn, 6, 4), 'dleather', 4); c.stitch('M37 65.5 C45 71.5 53 72 57.5 71 L57.5 96.5 L37 93.5Z', two=True); sk = P2(['M62 108 L46 106 L44 124 L60 125Z', 'M44 106 L32 103 L27 119 L41 123Z']); c.lay(sk, puff(sk, 5, 5), 'leather', 5); c.stitch('M47 121 L58 122.3 M30.5 116.5 L40 119.6', two=True)
    bl = P2('M64 104 L31 100', sw=9, cap='butt'); c.lay(bl, blur(bl, 1) * 6, 'dleather', 6); bk = P('M56.5 98 H71.5 V110 H56.5Z', sw=3.2); c.lay(bk, blur(bk, .6) * 3.6, 'gold', 7); tr = P2(['M64 28 C54 26 48 18 45 10', 'M28 15 C28 28 26 38 18 48'], sw=4.6); c.lay(tr, blur(tr, 1) * 4.6, 'dleather', 8); lc = P(['M64 30 L64 66'], sw=5); c.put(np.array([.02, .012, .01]), blur(lc, .4)); l2 = P([f'M{58} {y} L70 {y+6}' for y in (32, 40, 48, 56)] + [f'M{70} {y} L58 {y+6}' for y in (32, 40, 48, 56)], sw=1.8); c.lay(l2, blur(l2, .5) * 2.6, 'bone', 9)
    pa = P2('M46 10 C34 4 18 10 11 26 C8 36 9 44 12 50 L30 46 C31 32 36 22 46 10Z'); c.lay(pa, dome(27, 32, 24, 16, 30) + dome(101, 32, 24, 16, 30) - (((Y + np.abs(X - 64) * .35) % 12) / 12) * 2.6, 'leather', 10); st = [(20, 22), (27, 17), (15, 33), (24, 30), (32, 26), (14, 43), (23, 41)]; c.rivets(st + [(128 - x, y) for x, y in st], 1.9, 'steel'); return c.outline()
@art('robe')
def _():
    c = C(); bk = P2('M64 6 C52 6 46 14 46 26 L64 34Z'); c.lay(bk, puff(bk, 10), 'violet', 2, sh=0); c.put(np.array([.02, .012, .03]), blur(P2('M64 14 C56 14 52 20 52 28 L64 38Z'), .8))
    sl = P2('M42 28 C28 38 14 62 5 88 L10 104 L32 106 C38 90 42 74 46 60Z'); c.lay(sl, puff(sl, 14, 11) + folds(['M38 44 C28 62 20 82 18 100', 'M42 56 C34 72 28 88 27 102'], 3.4, 3, two=True), 'violet', 3); sc = P2('M5 88 L10 104 L32 106', sw=4.4); c.lay(sc, blur(sc, .9) * 4, 'gold', 4)
    b = P2('M64 34 L46 24 C38 28 38 40 40 54 C40 76 32 100 26 120 C40 126 54 127 64 127Z'); c.lay(b, puff(b, 20, 14) + folds(['M44 60 C44 84 38 106 34 122', 'M50 70 C50 90 48 110 46 126', 'M56 74 C57 92 56 112 56 127', 'M46 34 C46 42 48 48 52 54'], 3.6, 3.4, two=True), 'violet', 5)
    v = P('M57 60 L71 60 L77 127 L51 127Z'); c.lay(v, puff(v, 8, 5) + folds('M61 72 L58 126 M67 72 L70 126', 3, 1.6), 'navy', 6); q = P2(['M57.5 60 L51 127', 'M64 36 L45 24', 'M26 120 C40 126 54 127 64 127'], sw=3.6); c.lay(q, blur(q, .8) * 3.6, 'gold', 7); l = P2('M46 25 C50 38 56 50 64 58 C62 48 58 36 54 28Z'); l = P2('M46 23 C48 38 55 50 64 60', sw=6.5); c.lay(l, blur(l, 1.1) * 5, 'gold', 8)
    bl = P2('M64 66 L41 62', sw=7, cap='butt'); c.lay(bl, blur(bl, 1) * 5, 'dleather', 9); d = E(64, 66, 7.5); c.lay(d, dome(64, 66, 8, 6), 'gold', 10); g = E(64, 66, 4.4); c.gem(g, '#38a0ff', [], 3); c.glow(g * 0 + E(63, 65, 1.6), '#6fc0ff', .9, (.8, 3), .8); rn = P(['M64 80 L60 86 L64 92 L68 86Z', 'M64 98 L59 105 L64 112 L69 105Z'], sw=1.3); c.glow(rn, '#58a8ff', .8, (.7, 2.2), .8); return c.outline()
def crown_(c, T='', seed=1, gems=True, mat='gold'):
    bk = P('M22 60 C34 48 94 48 106 60 L104 68 L24 68Z', T); c.lay(bk, puff(bk, 6, 4), 'bronze', seed, sh=.3); c.mul(1) ; w = P('M14 34 L34 60 L42 24 L54 56 L64 10 L74 56 L86 24 L94 60 L114 34 L106 92 C90 102 38 102 22 92Z', T); c.lay(w, puff(w, 4, 3.4), mat, seed + 2)
    for d, z in (('M21 76 C40 86 88 86 107 76', 3.4), ('M23 92 C40 101 88 101 105 92', 5)): q = P(d, T, sw=z); c.lay(q, blur(q, .8) * 4, mat, seed + 4)
    pr = [(14, 33), (42, 22), (64, 9), (86, 22), (114, 33)]
    for i, (x, y) in enumerate(pr): q = P(f'M{x} {y}h.1', T, sw=8.5 if i != 2 else 11); c.lay(q, puff(q, 5, 4.6), 'bone' if i % 2 else mat, seed + 5)
    if gems:
        for x, y, r, col in ((64, 73, 8, '#d01818'), (42, 76, 4.6, '#3a86ff'), (86, 76, 4.6, '#3a86ff'), (27, 74, 3, '#d01818'), (101, 74, 3, '#d01818')):
            b = P(f'M{x} {y-r*1.35}L{x+r*1.15} {y}L{x} {y+r*1.35}L{x-r*1.15} {y}Z', T); s = P(f'M{x} {y-r*1.35}L{x+r*1.15} {y}L{x} {y+r*1.35}L{x-r*1.15} {y}Z', T, sw=3); c.lay(s, blur(s, .6) * 3, 'gold', 9); c.gem(b, col, [([(x, y - r * 1.35), (x + r * 1.15, y), (x, y)], .62), ([(x, y - r * 1.35), (x - r * 1.15, y), (x, y)], .95), ([(x, y + r * 1.35), (x + r * 1.15, y), (x, y)], .28), ([(x, y + r * 1.35), (x - r * 1.15, y), (x, y)], .48)]) if not T else c.gem(b, col, [], 2)
    return c
@art('crown')
def _(): return crown_(C(), 'translate(-3 8) scale(1.05 1)', 3).outline() if 0 else crown_(C(), '', 3).outline()
@art('ring')
def _():
    c = C(); R = lambda cx, cy, a, b: np.hypot((X - cx) / a, (Y - cy) / b); q = np.clip(1 - np.abs(R(64, 82, 40, 33) - 1) * 36 / 9.5, 0, 1); bk = sm(0, .12, q) * sm(80, 74, Y); m = sm(0, .12, q); w = 7 + 4.5 * sm(60, 116, Y); d = np.abs(np.hypot(X - 64, (Y - 82) * 1.18) - 39); m = sm(w + .4, w - .4, d); H = np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) * 7 + np.cos(np.arctan2(Y - 82, X - 64) * 26) * .5 * sm(w * .5, 0, d); c.lay(m, H, 'gold', 3)
    e = sm(1.1, .5, np.abs(d - w * .62)); c.mul(1 - e * .5); ho = P2('M64 66 L44 60 C46 50 50 46 52 42 L64 40Z'); c.lay(ho, puff(ho, 8, 7), 'gold', 4); o = [(64, 4), (84, 12), (92, 31), (82, 50), (64, 57), (46, 50), (36, 31), (44, 12)]; k = [(64 + (x - 64) * .56, 30 + (y - 30) * .56) for x, y in o]; g = P('M' + 'L'.join(f'{x} {y}' for x, y in o) + 'Z'); s = P('M' + 'L'.join(f'{x} {y}' for x, y in o) + 'Z', sw=5); c.lay(s, blur(s, .9) * 4.6, 'gold', 5); fs = []
    for i in range(8): j = (i + 1) % 8; mx = ((o[i][0] + o[j][0]) / 2 - 64, (o[i][1] + o[j][1]) / 2 - 30); l = math.hypot(*mx); fs.append(([o[i], o[j], k[j], k[i]], .5 + .42 * (mx[0] * L[0] + mx[1] * L[1]) / l))
    c.gem(g, '#e01a20', fs + [(k, .46)], 2); t = P('M' + 'L'.join(f'{x} {y}' for x, y in k) + 'Z'); c.add(hexc('#ff3a28'), t * np.exp(-((X - 69) ** 2 + (Y - 37) ** 2) / 110) * .8); ln = P(['M' + 'L'.join(f'{x} {y}' for x, y in k) + 'Z'] + [f'M{a[0]} {a[1]}L{b[0]} {b[1]}' for a, b in zip(o, k)], sw=.8); c.add(hexc('#ffb0a0'), ln * .6); c.add(np.array([1, 1, 1.]), blur(P('M50 20 L58 13 L62 14 L53 24Z'), .5) * .8)
    for x, y, a in ((46, 12, 45), (82, 12, -45), (44, 50, -45), (84, 50, 45)): q = P(f'M{x-3.5} {y}L{x+3.5} {y}', f'rotate({a} {x} {y})', sw=5.5); c.lay(q, puff(q, 2.7, 3), 'gold', 6)
    return c.outline()
@art('gem-pendant')
def _():
    c = C(); 
    for i in range(9):
        t = i / 8.6
        for s in (-1, 1): x, y = 64 + s * (50 * (1 - t) ** .75 + 3), 4 + 42 * t ** 1.25; a = math.degrees(math.atan2(9, -s * (6.4 - t * 2))); q = P(f'M{x-2.6} {y}a2.6 {3.6 if i%2 else 2.2} 0 1 0 5.2 0a2.6 {3.6 if i%2 else 2.2} 0 1 0 -5.2 0', f'rotate({a+90} {x} {y})', sw=2); c.lay(q, blur(q, .4) * 2.4, 'gold', 3 + i, sh=.5)
    q = P('M58 44a6 6 0 1 0 12 0a6 6 0 1 0 -12 0', sw=3.4); c.lay(q, blur(q, .6) * 3.6, 'gold', 5); o = [(64, 50), (86, 60), (94, 82), (84, 104), (64, 122), (44, 104), (34, 82), (42, 60)]; pt = lambda k, cy=83: [(64 + (x - 64) * k, cy + (y - cy) * k) for x, y in o]; D = lambda p: 'M' + 'L'.join(f'{x} {y}' for x, y in p) + 'Z'; b = P(D(o), sw=9); b = np.maximum(b, P(D(o))); c.lay(b, puff(b, 6, 5), 'bronze', 6); b = P(D(pt(.9)), sw=3); c.lay(b, blur(b, .7) * 4, 'gold', 7)
    k0, k = pt(.84), pt(.46); g = P(D(k0)); fs = []
    for i in range(8): j = (i + 1) % 8; mx = ((o[i][0] + o[j][0]) / 2 - 64, (o[i][1] + o[j][1]) / 2 - 83); l = math.hypot(*mx); fs.append(([k0[i], k0[j], k[j], k[i]], .5 + .42 * (mx[0] * L[0] + mx[1] * L[1]) / l))
    c.gem(g, '#f0901c', fs + [(k, .5)], 2); t = P(D(k)); c.add(hexc('#ffb030'), g * np.exp(-((X - 70) ** 2 + (Y - 95) ** 2) / 200) * .7); ln = P([D(k)] + [f'M{a[0]} {a[1]}L{z[0]} {z[1]}' for a, z in zip(k0, k)], sw=.8); c.add(hexc('#ffe0a0'), ln * .6); c.add(np.array([1, 1, 1.]), blur(P('M48 70 L56 63 L61 64 L51 75Z'), .5) * .8); c.rivets([(x, y) for x, y in pt(1.07)], 2.8, 'gold'); return c.outline()
@art('crossed-swords')
def _():
    c = C()
    for s, sd in ((-1, 3), (1, 12)):
        T = ('' if s > 0 else MIR + ' ') + 'rotate(45 64 64)'; u, v = rot(45 * s); 
        bl = P('M57 84 L57.5 6 L64 -14 L70.5 6 L71 84Z', T); c.lay(bl, dist(bl) * .8 - np.clip(2 - np.abs(u), 0, 2) * .9, 'steel', sd, amb=.06); gd = P('M42 80 C48 84 80 84 86 80 L88 89 C78 93 50 93 40 89Z', T); c.lay(gd, puff(gd, 4, 5), 'gold', sd + 1); gp = P('M60 90 H68 V112 H60Z', T); c.lay(gp, np.sqrt(np.clip(1 - (u / 4.4) ** 2, 0, 1)) * 4.4 - np.abs(((v + u * .4) / 4) % 1 - .5) * 1.8, 'dleather', sd + 2); po = P('M64 116h.1', T, sw=12); c.lay(po, puff(po, 6, 6), 'gold', sd + 3)
    return c.outline()
@art('chest')
def _():
    c = C(); b = P('M12 60 H116 V114 H12Z'); c.lay(b, bev(b, 3, .8) - np.abs(((Y - 60) / 13.5) % 1 - .5 > .44) * 1.2, 'wood', 3); l = P('M12 60 C12 28 24 16 40 16 H88 C104 16 116 28 116 60Z'); c.lay(l, np.sqrt(np.clip(1 - ((Y - 62) / 48) ** 2, 0, 1)) * 34 - (np.abs(((Y - 16) / 11) % 1 - .5) > .44) * 1.2, 'wood', 5)
    for x in (24, 104): q = P(f'M{x-6} 114 V56 C{x-6} 34 {x-4} 22 {x} 16 H{x+8 if x<64 else x-8} C{x+6} 24 {x+6} 34 {x+6} 56 V114Z'); c.lay(q, puff(q, 3, 3) + np.where(Y < 60, np.sqrt(np.clip(1 - ((Y - 62) / 48) ** 2, 0, 1)) * 34, 34), 'iron', 6)
    q = P(['M12 60 H116', 'M12 111 H116'], sw=6.5); c.lay(q, blur(q, .8) * 5, 'iron', 7); lk = P('M50 48 H78 V74 L64 84 L50 74Z'); c.lay(lk, puff(lk, 5, 6), 'gold', 8); c.put(np.array([.02, .01, .01]), P('M64 57a4 4 0 0 1 2 7.4L67.5 74H60.5L62 64.4A4 4 0 0 1 64 57Z')); c.rivets([(x, y) for x in (24, 104) for y in (28, 46, 74, 92)], 2.3, 'steel'); return c.outline()
@art('rune-stone')
def _():
    c = C(); m = P('M34 14 L78 6 L108 30 L116 82 L88 118 L38 120 L12 86 L16 38Z'); c.lay(m, puff(m, 16, 12) + noise(9, 4, 4) * .5, 'stone', 3); q = P('M46 44 L64 30 L82 48 L64 64 L46 80 L64 98 L84 80 M64 30 L64 98', sw=6); c.lay(q, -blur(q, .7) * 5, 'stone', 4, sh=0); c.glow(P('M46 44 L64 30 L82 48 L64 64 L46 80 L64 98 L84 80 M64 30 L64 98', sw=3), '#ff6a1c', 1., (1, 3.4, 7), .9); return c.outline()
# ---------- сферы ремесла ----------
@art('orb:spark')
def _():
    c = C(); 
    for r, k in ((44, .5),): c.glow(E(64, 58, 30), '#5a78ff', .55, (8, 14), 0)
    o = E(64, 58, 33); q = np.hypot(X - 64, Y - 58) / 33; n = warp(noise(12, 5, 5), 7, 12, 2); c.put(ramp(np.clip(.60 - q * .44 + n * .16 + np.exp(-((X - 74) ** 2 + (Y - 72) ** 2) / 260) * .25, 0, 1), ['#04061e', '#1b2a86', '#4a6cf0', '#a9c4ff', '#ffffff']), o)
    st = np.clip(np.exp(-np.abs(X - 64) / 1.5 - np.abs(Y - 58) / 14) + np.exp(-np.abs(Y - 58) / 1.5 - np.abs(X - 64) / 14) + np.exp(-(np.hypot(X - 64, Y - 58) / 5) ** 2), 0, 1.4); u, v = rot(45, 64, 58); st += .6 * (np.exp(-np.abs(u) / 1. - np.abs(v) / 6) + np.exp(-np.abs(v) / 1. - np.abs(u) / 6)); c.add(hexc('#dce6ff'), st * 1.1); zap(c, bolt((64, 58), (42, 40), 3, .2, 4, 0, .8) + bolt((64, 58), (90, 70), 5, .2, 4, 0, .8) + bolt((64, 58), (56, 86), 8, .2, 4, 0, .8), '#7f98ff', .7); c.mul(1 - .55 * o * sm(.72, 1.02, q)); c.add(np.array([1, 1, 1.]), blur(P('M40 48 C42 38 50 31 58 30 C50 35 45 42 43 50Z'), .6) * .9)
    cl = P2(['M64 118 C48 116 32 100 27 80 C24 66 27 50 35 40 C31 54 34 70 42 80 C50 90 58 94 64 94Z']); c.lay(cl, puff(cl, 6, 5.5), 'gold', 4, rim=(.2, .3, .9)); cc = P('M58 120 L60 88 C60 80 64 70 64 66 C64 70 68 80 68 88 L70 120Z'); c.lay(cc, puff(cc, 5, 5), 'gold', 5, rim=(.2, .3, .9)); b = P('M44 112 C54 118 74 118 84 112 L88 122 C74 127 54 127 40 122Z'); c.lay(b, puff(b, 5, 5), 'bronze', 6); tp = P2('M64 22 C52 22 46 26 40 32 C46 22 54 14 64 8Z'); c.lay(tp, puff(tp, 5, 5), 'gold', 7); return c.outline()
@art('orb:chaos')
def _():
    c = C(); c.glow(E(64, 70, 26), '#ff6a1c', .5, (8, 14), 0); col = ['#1a0404', '#7c1c06', '#f0761c', '#ffe6a0']
    for b, t, w, s in (((52, 90), (20, 40), 18, 1), ((78, 90), (112, 46), 18, 2), ((44, 98), (8, 76), 15, 3), ((84, 98), (121, 82), 15, 4), ((58, 90), (44, 12), 21, 5), ((74, 90), (90, 16), 20, 6), ((65, 98), (67, 2), 25, 7), ((52, 104), (34, 54), 16, 8), ((78, 104), (98, 60), 15, 9)): shard(c, b, t, w, col, s)
    q = P(['M66 30 L60 44 L70 54 L62 70 L68 84', 'M46 40 L52 56 L48 70', 'M88 40 L82 58 L86 72'], sw=1.5); c.glow(q, '#ff9a2c', .9, (.8, 2.6, 6), 1); r = P('M22 100 C30 88 46 92 54 86 C62 92 72 92 80 88 C92 90 102 92 108 102 C104 116 90 122 64 123 C40 122 26 114 22 100Z'); c.lay(r, puff(r, 12, 9) + noise(7, 5, 4) * .9, 'rock', 9, rim=(.9, .35, .08)); cr = np.clip(1 - np.abs(noise(11, 14, 3)) * 9, 0, 1) * r * sm(.2, .9, blur(r, 2)); c.glow(cr, '#ff6a1c', .6, (.6, 2), .4); return c.outline()
@art('orb:crown')
def _():
    c = C(); c.glow(E(64, 48, 26), '#ffd060', .45, (8, 14), 0); col = ['#3a1c04', '#b07a18', '#ffe07a', '#fffdf0']
    for b, t, w, s in (((48, 72), (24, 30), 13, 1), ((80, 72), (104, 30), 13, 2), ((54, 74), (42, 14), 15, 3), ((74, 74), (86, 14), 15, 4), ((64, 78), (64, 0), 20, 5)): shard(c, b, t, w, col, s, 1.05)
    bk = P('M16 74 C34 62 94 62 112 74 L110 82 L18 82Z'); w = P('M10 66 L26 82 L36 60 L48 82 L64 56 L80 82 L92 60 L102 82 L118 66 L110 106 C90 118 38 118 18 106Z'); c.lay(w, puff(w, 4, 4), 'gold', 5); q = P(['M18 104 C40 116 88 116 110 104', 'M16 90 C40 101 88 101 112 90'], sw=4); c.lay(q, blur(q, .7) * 4, 'gold', 6)
    for x, y, r in ((64, 90, 7), (40, 90, 4.4), (88, 90, 4.4)): g = P(f'M{x} {y-r*1.3}L{x+r} {y}L{x} {y+r*1.3}L{x-r} {y}Z'); s = P(f'M{x} {y-r*1.3}L{x+r} {y}L{x} {y+r*1.3}L{x-r} {y}Z', sw=2.6); c.lay(s, blur(s, .5) * 3, 'gold', 7); c.gem(g, '#ffffff', [([(x, y - r * 1.3), (x - r, y), (x, y)], .95), ([(x, y - r * 1.3), (x + r, y), (x, y)], .7), ([(x, y + r * 1.3), (x + r, y), (x, y)], .3), ([(x, y + r * 1.3), (x - r, y), (x, y)], .5)]); c.add(hexc('#ffe9a8'), blur(g, 2) * .4)
    for x, y, z in ((10, 66, 4), (118, 66, 4), (36, 60, 3.4), (92, 60, 3.4)): c.rivets([(x, y)], z, 'gold')
    return c.outline()
@art('orb:tear')
def _():
    c = C(); c.glow(E(64, 70, 26), '#8cc4ff', .55, (8, 14), 0); D = 'M64 8 C70 34 98 56 98 82 C98 102 83 116 64 116 C45 116 30 102 30 82 C30 56 58 34 64 8Z'; m = P(D); q = np.hypot((X - 64) / 34, (Y - 82) / 36); n = warp(noise(16, 6, 4), 8, 16, 3)
    v = np.clip(.62 - q * .34 + n * .13 + np.exp(-((X - 76) ** 2 + (Y - 98) ** 2) / 260) * .38, 0, 1); c.put(ramp(v, ['#081226', '#2c5c9a', '#86bce8', '#dff2ff', '#ffffff']), m); c.mul(1 - .6 * m * (1 - sm(0, 5, dist(m)))); c.add(np.array([1, 1, 1.]), blur(P('M46 82 C46 66 54 56 59 44 C60 56 54 66 53 80 C52 90 47 90 46 82Z'), .7) * .95); c.glow(E(70, 88, 3), '#cfe8ff', .8, (2, 6), .9); st = np.exp(-np.abs(X - 70) / 1.1 - np.abs(Y - 88) / 9) + np.exp(-np.abs(Y - 88) / 1.1 - np.abs(X - 70) / 9); c.add(np.array([.9, .96, 1.]), st)
    rm = (.35, .5, .8); fr = P2('M64 126 C40 126 20 108 20 84 C20 70 26 60 34 50 C30 62 29 72 31 84 C34 100 48 112 64 112Z'); c.lay(fr, puff(fr, 6, 6), 'steel', 4, rim=rm, tint=np.array([.72, .74, .82])); v_ = P2(['M22 90 C12 84 12 72 18 66 C16 74 20 78 26 78', 'M44 114 C38 104 40 96 46 92 C44 100 50 104 56 106'], sw=3.4); c.lay(v_, blur(v_, .8) * 4, 'steel', 5, rim=rm, tint=np.array([.8, .82, .9])); cp = P2('M64 2 C58 6 54 14 54 22 C58 20 61 18 64 18Z'); c.lay(cp, puff(cp, 4, 5), 'steel', 6, rim=rm, tint=np.array([.8, .82, .9])); c.rivets([(64, 119)], 5, 'steel'); return c.outline()
# ---------- характеристики: медальоны ----------
def medal(field, f, seed=1):
    def g():
        c = C(); r = np.hypot(X - 64, Y - 64); a = np.arctan2(Y - 64, X - 64); d = E(64, 64, 61); c.lay(d, np.clip(61 - r, 0, 4) * 1.1, 'bronze', seed); q = sm(47.6, 46.4, r); c.put(ramp(np.clip(.50 - r / 130 + noise(20, seed, 5) * .06 + (64 - X - Y + 64) / 520, 0, 1), field), q); c.mul(1 - q * .7 * sm(34, 47, r) * (.4 + .6 * sm(90, 20, X * .5 + Y * .6)))
        for R, w in ((58, 2.8), (48, 2.6)): k = sm(w + .5, w - .5, np.abs(r - R)); c.lay(k, np.sqrt(np.clip(1 - ((r - R) / w) ** 2, 0, 1)) * w, 'gold', seed + 1)
        c.rivets([(64 + 53 * math.cos(i * math.pi / 8), 64 + 53 * math.sin(i * math.pi / 8)) for i in range(16)], 2.1, 'gold'); f(c); return c.outline()
    return g
def relief(c, m, R=6, mat='gold', seed=5): return c.lay(m, puff(m, R, R * .95), mat, seed, amb=.05)
def _int(c):
    b = P2('M64 92 C52 82 38 82 24 87 L24 52 C38 47 52 48 64 58Z'); relief(c, b, 4, 'gold', 5); pg = P2('M61 85 C52 78 40 77 29 81 L29 56 C40 53 52 54 61 61Z'); c.lay(pg, puff(pg, 6, 2), 'paper', 6, sh=0); l = P2(['M34 62 C42 60 50 61 56 65', 'M34 68 C42 66 50 67 56 71', 'M34 74 C42 72 50 73 56 77'], sw=1.2); c.mul(1 - l * .6); e = P('M42 38 C50 26 78 26 86 38 C78 50 50 50 42 38Z'); relief(c, e, 4, 'gold', 7); c.put(np.array([.02, .05, .12]), P('M47 38 C54 30 74 30 81 38 C74 46 54 46 47 38Z')); c.glow(E(64, 38, 4.6), '#5aa8ff', .9, (1, 3.4, 8), .9)
def _vit(c): s = P2('M64 24 C54 30 44 32 33 31 C33 62 42 86 64 102Z'); c.lay(s, puff(s, 6, 6), 'iron', 5); q = P2('M64 24 C54 30 44 32 33 31 C33 62 42 86 64 102', sw=3.6); c.lay(q, blur(q, .8) * 4, 'gold', 6); h = P2('M64 88 C52 76 43 66 43 54 C43 42 58 40 64 51Z'); c.lay(h, puff(h, 10, 9), (['#200202', '#660a08', '#b41c14', '#f05a3a', '#ffd0b0'], 0, .9, 26, .06, .4), 7); c.glow(h * .0 + E(56, 53, 1.6), '#ffb0a0', .3, (1, 2), .8)
ART['attr:str'] = medal(['#120202', '#3a0a07', '#7a1a12', '#b04030'], lambda c: relief(c, G('mailed-fist', 74, 64, 64), 5), 2); ART['attr:dex'] = medal(['#040a03', '#14260f', '#345a22', '#6a9040'], lambda c: relief(c, G('feathered-wing', 74, 65, 65), 5), 3)
ART['attr:int'] = medal(['#03060f', '#0c1c40', '#214a8c', '#4a80c0'], _int, 4); ART['attr:vit'] = medal(['#0c0704', '#2e1c0e', '#5e3c1c', '#8e6434'], _vit, 5)
@art('menu-hero')
def _():
    from scipy.ndimage import label
    c = C(); g = G('spartan-helmet', 124, 66, 64); lb, n = label(g > .4); parts = sorted(((lb == i) for i in range(1, n + 1)), key=lambda m: -m.sum()); bd = blur(P('M52 40 H96 V118 H52Z') * 0 + np.clip(blur(g, 2.4) * 2.4, 0, 1), .3); c.lay(bd, puff(bd, 5, 3), 'dark', 2)
    for i, m in enumerate(parts):
        if m.sum() < 30 * S * S: k = m
        cx, cy = X[m].mean(), Y[m].mean(); f = np.clip(blur(m * 1., .25) * g * 1.2, 0, 1) * (blur(m * 1., .4) > .1); top = i == 0; c.lay(f, puff(f, 9, 8) + dome(76, 74, 46, 12) * (not top), 'blood' if top else 'bronze', 3 + i, amb=.06)
    return c.outline()
# ---------- дороги ----------
def skull(c, cx=64, cy=64, k=1., seed=3, eye='#ff5a14', mat='bone'):
    T = f'translate({cx} {cy}) scale({k}) translate(-64 -64)'; J = lambda d, **q: np.maximum(P(d, T, **q), P(d, T + ' ' + MIR, **q)); jw = J('M64 88 L44 86 L44 104 C48 114 56 118 64 118Z'); c.lay(jw, puff(jw, 12, 9), mat, seed)
    m = J('M64 8 C38 8 22 24 21 48 C20 60 24 66 28 72 C28 80 32 86 42 88 L46 98 L64 100Z'); xx, yy = (X - cx) / k + 64, (Y - cy) / k + 64; dm = np.sqrt(np.clip(1 - ((xx - 64) / 46) ** 2 - ((yy - 50) / 48) ** 2, 0, 1)) * 34 * k; c.lay(m, dm + puff(m, 7, 5) + folds('M26 46 C34 38 48 40 58 50', 5 * k, 0, T) + blur(J('M24 45 C34 36 50 40 60 52', sw=6), 2 * k) * 6 * k + blur(J('M27 72 C34 78 40 78 46 74', sw=6), 2 * k) * 5 * k, mat, seed + 1)
    s = J('M58 58 C52 48 36 46 31 54 C28 64 34 76 44 76 C54 76 60 68 58 58Z'); n = J('M64 66 C60 70 57 78 57 82 C60 85 62 83 64 80Z'); d = np.maximum(s, n); c.mul(1 - blur(d, 2 * k) * .5); c.put(np.array([.03, .012, .008]), blur(d, .5)); t = P([f'M{x} {94 if abs(x-64)<12 else 92} L{x} 106' for x in (46, 52, 58, 64, 70, 76, 82)] + ['M44 99.5 C52 102 76 102 84 99.5'], T, sw=1.7); c.mul(1 - blur(t, .3) * .8); cr = P('M74 14 L70 24 L76 30 L72 38 M76 30 L84 33', T, sw=1.1); c.mul(1 - cr * .7)
    if eye: e = J('M46 63h.1', sw=7); c.glow(e, eye, .8, (1, 3.4, 7), .8)
    return c
@art('burning-skull')
def _():
    c = C(); f = np.clip(1.25 - np.hypot((X - 64) / 54, (Y - 82) / 66), 0, 1) * 1.5; tng = P(['M20 92 C6 70 14 46 26 28 C26 42 34 44 38 40 C38 22 50 10 58 0 C56 14 70 20 74 26 C78 20 80 14 80 8 C92 20 92 34 94 42 C98 40 102 34 102 28 C116 48 122 70 108 92 C96 118 32 118 20 92Z']); q = blur(tng, 2) * (.42 + .5 * sm(0, 80, Y)); q = warp(q, 3.2, 15, 6) * (.98 + .13 * noise(11, 7, 3)); emit(c, np.clip(q * 1.05, 0, .92), FIRE); c.a = np.clip(c.a, 0, 1); skull(c, 64, 78, .80, 3, '#ff7a1c'); k = sm(110, 40, Y) * .0
    fr = warp(P(['M26 118 C18 100 26 88 30 80 C34 92 42 90 40 104Z', 'M102 118 C110 100 102 88 98 80 C94 92 86 90 88 104Z', 'M44 124 C40 114 46 108 50 102 C54 110 60 112 58 122Z', 'M84 124 C88 114 82 108 78 102 C74 110 68 112 70 122Z']), 3, 8, 3); emit(c, blur(fr, 1.2) * .82, FIRE); return c.outline(.8)
@art('crowned-skull')
def _(): c = skull(C(), 64, 80, .82, 4, '#e01810'); return crown_(c, 'translate(12 -1) scale(.81 .6)', 6, False).rivets([(64, 44)], 5.2, 'blood', gl=1.6).rivets([(46, 45), (82, 45)], 3.2, 'blood', gl=1.6).outline()
@art('stairs')
def _():
    c = C(); a = P('M10 124 V56 C10 24 34 5 64 5 C94 5 118 24 118 56 V124Z'); c.lay(a, puff(a, 8, 7) + noise(8, 4, 4) * .4, 'stone', 3); inn = P('M28 124 V58 C28 36 44 22 64 22 C84 22 100 36 100 58 V124Z'); 
    for i in range(9): an = math.radians(180 + 22.5 * i); q = P(f'M{64+36*math.cos(an)} {58+36*math.sin(an)}L{64+56*math.cos(an)} {58+55*math.sin(an)}', sw=1.5); c.mul(1 - q * .85)
    c.mul(1 - P(['M10 78 H28', 'M100 78 H118', 'M10 100 H28', 'M100 100 H118'], sw=1.5) * .85); c.shade(inn, 1.5, 0, 0, .8); c.put(np.array([.03, .015, .012]), inn); g = np.exp(-((X - 64) ** 2 / 500 + (Y - 52) ** 2 / 560)); c.add(hexc('#ff9a3c'), inn * g * 1.0); c.add(hexc('#fff0c0'), inn * np.exp(-((X - 64) ** 2 / 110 + (Y - 48) ** 2 / 200)) * .9)
    for i in range(6): 
        y = 66 + i * 9.6 + i * i * .1; w = 13 + i * 5.0; w2 = w + 2.6; h = 4 + i * .75; t = P(f'M{64-w} {y}H{64+w}L{64+w2} {y+h}H{64-w2}Z') * inn; r_ = P(f'M{64-w2} {y+h}H{64+w2}V{y+12+i}H{64-w2}Z') * inn; k = 1 - i * .10; c.put(hexc('#e0a468') * (k * (.85 + .15 * np.exp(-((X - 64) / 22) ** 2)))[..., None] * (1 + noise(5, i, 3) * .10)[..., None], t); c.put(hexc('#3a2218') * (k * (1 + noise(5, i + 9, 3) * .15))[..., None], r_); c.add(hexc('#ffe0a0'), P(f'M{64-w2} {y+h}H{64+w2}', sw=.7) * inn * .45)
    e = P('M28 124 V58 C28 36 44 22 64 22 C84 22 100 36 100 58 V124', sw=2.4); c.lay(e, blur(e, .6) * 3, 'bronze', 6, sh=.3); ks = P('M55 2 H73 L70 27 H58Z'); c.lay(ks, puff(ks, 4, 5), 'gold', 7); return c.outline()
# ---------- знаки меню ----------
@art('menu-bag', 'knapsack')
def _():
    c = C(); hd = P('M48 22 C48 4 80 4 80 22', sw=6); c.lay(hd, blur(hd, 1) * 5, 'dleather', 2); sd = P2(['M24 66 C10 66 8 76 9 92 C10 104 16 108 26 106Z']); c.lay(sd, puff(sd, 8, 7), 'dleather', 3); b = P2('M64 18 L36 18 C24 26 20 44 20 64 L18 104 C18 116 26 121 38 121 L64 122Z'); c.lay(b, puff(b, 20, 16) + folds(['M26 76 C30 90 30 104 28 116'], 4, 3, two=True), 'leather', 4)
    pk = P2('M64 84 L36 84 L34 112 C40 117 52 117 64 117Z'); c.lay(pk, puff(pk, 8, 7), 'leather', 5); c.stitch('M64 113.5 C52 113.5 42 113 37.5 110 L39 87', two=True); fl = P2('M64 16 L36 16 C24 24 20 40 19 58 C28 74 46 82 64 84Z'); c.lay(fl, puff(fl, 16, 14), 'dleather', 6); c.stitch('M23 57 C31 70 47 77.5 64 79.5', two=True)
    for x in (44, 84): q = P(f'M{x} 18 V98', sw=8, cap='butt'); c.lay(q, blur(q, .9) * 5, 'leather', 7); bk = P(f'M{x-6} 82H{x+6}V95H{x-6}Z', sw=2.8); c.lay(bk, blur(bk, .5) * 3.4, 'gold', 8); c.rivets([(x, 88.5)], 1.6, 'gold')
    rl = P('M22 14 H106', sw=15); c.lay(rl, np.sqrt(np.clip(1 - ((Y - 14) / 7.7) ** 2, 0, 1)) * 8 + np.sin(X * .5) * .3, 'green', 9); q = P(['M44 7 V21', 'M84 7 V21'], sw=5, cap='butt'); c.lay(q, np.sqrt(np.clip(1 - ((Y - 14) / 8) ** 2, 0, 1)) * 9, 'dleather', 10); em = E(64, 60, 8.5); c.lay(em, dome(64, 60, 9, 6), 'gold', 11); q = P('M64 54 L68 60 L64 66 L60 60Z'); c.mul(1 - q * .75); return c.outline()
@art('menu-skills', 'spell-book')
def _():
    c = C(); T = 'rotate(-7 64 64)'; pg = P('M30 20 L108 14 L114 108 L36 118Z', T); c.lay(pg, bev(pg, 2) + np.sin((X * .1 + Y) * 3.2) * .3, 'paper', 2); bk = P('M22 14 L98 10 C102 10 103 12 103 15 L104 104 C104 108 102 110 98 110 L24 114Z', T); c.lay(bk, puff(bk, 5, 5) + noise(8, 5, 3) * .3, 'blood', 3, tint=np.array([.75, .7, .75])); sp = P('M16 18 C14 14 18 12 26 13 L28 114 C20 116 16 114 16 108Z', T); c.lay(sp, puff(sp, 6, 6), 'dleather', 4)
    q = P(['M17 32 L28 31', 'M17 54 L28 53', 'M17 76 L28 75', 'M17 98 L28 97'], T, sw=4); c.lay(q, blur(q, .7) * 4, 'gold', 5); fr = P('M35 20 L95 17 L96 102 L36 106Z', T, sw=1.6); c.lay(fr, blur(fr, .5) * 2.4, 'gold', 6)
    co = P(['M86 10 L99 9.6 C103 10 104 12 104 15 L104 28 C96 28 88 20 86 10Z', 'M104 90 L104 104 C104 108 102 110 98 110.5 L85 111 C88 100 96 92 104 90Z', 'M29 13.5 L44 13 C42 22 36 28 29 29Z', 'M29 99 C38 100 44 106 45 113 L29 113.6Z'], T); c.lay(co, puff(co, 3.4, 4), 'gold', 7); rg = P('M43 61a22 22 0 1 0 44 0a22 22 0 1 0 -44 0', T, sw=3.6); c.lay(rg, blur(rg, .7) * 3.6, 'gold', 8)
    st = 'M65 41 L70.5 55 L85 61 L70.5 67 L65 81 L59.5 67 L45 61 L59.5 55Z'; s = P(st, T); c.lay(s, dist(s) * .9, 'gold', 9); g = P('M65 53a8 8 0 1 0 .1 0Z', T); c.gem(g, '#ff7a1c', [], 3); c.glow(P('M65 57a4 4 0 1 0 .1 0Z', T), '#ff8a2a', .8, (1, 3.4, 7), .8); cl = P('M98 56 L116 55 L116 67 L98 68Z', T); c.lay(cl, puff(cl, 4, 5), 'gold', 10); return c.outline()
@art('menu-tree', 'family-tree')
def _():
    c = C(); d = E(64, 64, 60); r = np.hypot(X - 64, Y - 64); H = np.clip(60 - r, 0, 4) * .9; c.lay(d, H, 'dark', 2); f = E(64, 64, 52); c.put(ramp(np.clip(.32 - r / 200 + noise(22, 6, 5) * .07, 0, 1), ['#04050a', '#0b1020', '#1c2440', '#3a4468']), f); q = sm(1.4, .6, np.abs(r - 55.5) - 2.4); c.lay(q, np.sqrt(np.clip(1 - ((r - 55.5) / 3.6) ** 2, 0, 1)) * 4, 'gold', 3)
    tr = P(['M58 114 C62 98 58 88 60 74 L68 74 C70 88 66 98 72 114Z']); br = P(['M64 78 C62 66 50 62 40 50', 'M64 78 C66 64 80 60 90 48', 'M64 80 L64 34', 'M50 60 C44 60 36 64 28 66', 'M79 59 C86 60 92 64 100 66', 'M64 54 C60 46 54 42 50 34', 'M64 54 C68 46 74 42 78 34'], sw=4.4); rt = P(['M60 108 C54 112 46 112 40 111', 'M69 108 C76 112 82 112 88 111'], sw=3.6); m = np.maximum(np.maximum(tr, br), rt); c.lay(m, puff(m, 4, 3.6), 'gold', 4)
    for x, y, z in ((40, 48, 5), (90, 46, 5), (64, 28, 6.4), (26, 67, 4.2), (102, 67, 4.2), (49, 31, 4.2), (79, 31, 4.2)): e = E(x, y, z + 1.6); c.lay(e, dome(x, y, z + 2, 3), 'bronze', 5); c.glow(E(x, y, z * .62), '#ffa83a', .85, (.8, 2.6, 5), .9)
    return c.outline()
@art('menu-set', 'cog')
def _():
    c = C(); a = np.arctan2(Y - 64, X - 64); r = np.hypot(X - 64, Y - 64); t = sm(-.25, .25, np.cos(a * 8)); R = 45 + 14 * t; m = sm(.5, -.5, r - R) * sm(-.5, .5, r - 17); H = np.minimum(np.minimum(dist(m), 4) * 1., 4) - blur(sm(1, 0, np.abs(r - 31) - 7), .7) * 2.4; c.lay(m, H, 'bronze', 3); q = sm(.6, 0, np.abs(r - 21) - 2.4); c.lay(q, np.sqrt(np.clip(1 - ((r - 21) / 3.2) ** 2, 0, 1)) * 3.6, 'gold', 4); q = sm(.6, 0, np.abs(r - 41) - 1.2); c.lay(q, np.sqrt(np.clip(1 - ((r - 41) / 1.9) ** 2, 0, 1)) * 2, 'gold', 5)
    c.rivets([(64 + 31 * math.cos(k * math.pi / 4 + .39), 64 + 31 * math.sin(k * math.pi / 4 + .39)) for k in range(8)], 2.9, 'gold'); return c.outline()
