""
import html, json, math, random, sys, time
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import dots, layout, paint; from svg import Doc, webp, f
PR = json.loads(next(p for p in (H / "data.json", H.parent / "data.json", H.parents[1] / "data.json") if p.exists()).read_text(encoding="utf-8")); TX = json.loads((H / "texts.json").read_text(encoding="utf-8")); PL = H / "plates"; W, HH = 846, 600; GRAIN = (H / "tex/grain.txt").read_text(); ROOM = "room/" if (H / "update.py").exists() else ""; TIME = {}
ALL = "https://github.com/search?q=author%3ARumoredGod+is%3Apr+is%3Amerged+-user%3ARumoredGod&type=pullrequests"
nice = lambda r: " ".join(paint.split(r)) if r.lower() == "ohmyzsh" else r.lower()
names = lambda n: ", ".join(dict.fromkeys(nice(p["repo"]) for p in prs(n)[::-1][:12]))
def prs(n): return [PR[i % len(PR)] for i in range(n)]
def say(s, n, **k): return s.replace("{n}", str(n)).replace("{i}", str(k.get("i", n))).replace("{names}", names(n)).replace("{k}", str(k["k"] if "k" in k else lit(n) if "{k}" in s else ""))


def check(n):
    ""
    bad = []
    for where, pages in (("room", [p["lines"] for p in TX["room"]] + [TX["room_after_dark"], TX["room_still"]]), ("screen", [TX["screen"]["lines"]]), ("window", [TX["window"]["lines"]])):
        rows, cols = TX["limits"][where]
        for l in pages:
            if len(l) > rows: bad.append(f"{where}: lines {len(l)}, limit {rows}: {l}")
            for s in l:
                t = say(s, n)
                if len(t) > cols: bad.append(f"{where}: {len(t)} characters, limit {cols}: {t}")
                if set(t) - set(dots.F): bad.append(f"{where}: not in the font: {sorted(set(t) - set(dots.F))} in '{t}'")
    if bad: sys.exit("texts.json:\n  " + "\n  ".join(bad))


def pick(kind, n):
    ""
    have = sorted(int(p.name.split("-")[-1]) for p in PL.glob(f"{kind}-*") if (p / "meta.json").exists()); k = max([h for h in have if h <= n] or have[:1]); return PL / f"{kind}-{k:03d}", k
def img(d, name): p = next(q for q in (d / f"{name}.webp", d / f"{name}.png") if q.exists()); return Image.open(p).convert("RGB")
def pas(d, name, mode): p = next(q for q in (d / f"{name}.webp", d / f"{name}.png") if q.exists()); return Image.open(p).convert(mode)
def pr_of(slot, k, n): return PR[(slot - 1 + max(0, n - k)) % len(PR)]


def room_layers(n):
    ""
    d, k = pick("room", n); M = json.loads((d / "meta.json").read_text()); uv, sid = pas(d, "uv", "RGBA"), pas(d, "sid", "RGB").getchannel("R"); L = {}
    for l in M["layers"]:
        im = img(d, l); c = Image.new("RGB", im.size); drawn = False
        for s in M["screens"]:
            if s["group"] != l: continue
            xs, ys = [p[0] * im.width for p in s["grid"]], [p[1] * im.height for p in s["grid"]]; box = (int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 3, int(max(ys)) + 3); tw = int((xs[8] - xs[0] + xs[-1] - xs[-9]) / 2 * 1.6); th = int((ys[-9] - ys[0] + ys[-1] - ys[8]) / 2 * 1.6)
            if tw < 12 or th < 8 or s["vis"] < .02 or tw > 2000: continue
            name = None if s["id"] == 0 else pr_of(s["id"], k, n)["repo"]; paint.lay(c, uv, box, paint.face(tw, th, name, paint.hue(s["id"]), s["id"], seen=paint.seen(uv, sid, box, s["id"]) if name else None), sid, s["id"]); drawn = True
        L[l] = ImageChops.screen(im, paint.glow(c, im.width / 846)) if drawn else im
    return L, M, k


def project(p, n):
    ""
    V = layout.view("room", n); x, y, z = (p[i] - V["at"][i] for i in range(3)); return 423 + V["f"] * x / y, HH / 2 + V["shift"] * W - V["f"] * z / y
def ray(xw, zw, q):
    ""
    L = layout.LAMP; s = (layout.PANE - L[0]) / (xw - L[0]); a = (layout.PANE, L[1] + (layout.YB - L[1]) * s, L[2] + (zw - L[2]) * s); b = (xw, layout.YB, zw); return [a[i] + (b[i] - a[i]) * q for i in range(3)]
def hull(pt):
    pt = sorted(set(pt)); cr = lambda o, a_, b_: (a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0]); r = []
    for seq in (pt, pt[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and cr(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        r += h[:-1]
    return "M" + "L".join(f"{f(x, 1)} {f(y, 1)}" for x, y in r) + "Z"


def walker(doc, n, t0, t1, ox, oy):
    ""
    S = layout.SIGN; N_ = 17; g = doc.id("wk"); doc.defs.append('<filter id="wb" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9 4"/></filter>'); tt = [t0 + (t1 - t0) * i / N_ for i in range(N_)]; out = ""
    for h, op in ((.40, .55), (.24, .90)):
        P = [hull([(round(x + ox, 1), round(y + oy, 1)) for sx in (-1, 1) for z in (S["z0"] - .10, S["z1"] + .10) for q in (-.02, .5, 1.0) for x, y in [project(ray(S["x1"] + .5 - (S["x1"] - S["x0"] + 1.0) * i / (N_ - 1) + sx * h, z, q), n)]]) for i in range(N_)]
        out += f'<path fill="#000" opacity="{op}" d="{P[0]}"><animate attributeName="d" dur="{f(doc.T)}s" repeatCount="indefinite" calcMode="discrete" values="{";".join([P[0]] + P + [P[-1]])}" keyTimes="{";".join(f(t / doc.T, 5) for t in [0] + tt + [t1])}"/></path>'
    doc.keys(g, "visibility", [(0, "hidden"), (t0, "visible"), (t1, "hidden")]); return f'<g id="{g}" filter="url(#wb)">{out}</g>'


def motes(doc, n, lamp, count=34, ox=0, oy=0):
    ""
    R = random.Random(5); S = layout.SIGN; out = ""; g = lamp.convert("L").filter(ImageFilter.GaussianBlur(4)); q_ = g.width / W; lit = lambda p: 0 < p[0] < W and 0 < p[1] < HH and g.getpixel((int(p[0] * q_), int(p[1] * q_))) > 15
    for i in range(count * 3):
        if out.count("<circle") >= count: break
        xw, zw, q = R.uniform(S["x0"], S["x1"]), R.uniform(S["z0"], S["z1"]), R.uniform(.06, .92); a = project(ray(xw, zw, q), n); b = project(ray(xw + R.uniform(-.10, .10), zw + R.uniform(-.09, .03), min(.97, q + R.uniform(-.05, .09))), n); r = R.choice((.7, .8, .9, 1.1, 1.4, 1.9))
        if not (lit(a) and lit(b)): continue
        k = f"d{i}"; T = R.choice((9, 11, 13, 16)); op = R.uniform(.45, .95) if r < 1.2 else R.uniform(.22, .4); ph = R.uniform(0, T); dx, dy = b[0] - a[0], b[1] - a[1]; m = R.uniform(-4, 4)
        doc.css.append(f"@keyframes {k}{{0%{{opacity:0;transform:none}}18%{{opacity:{f(op)}}}50%{{transform:translate({f(dx * .5 + m)}px,{f(dy * .5 - 2)}px)}}80%{{opacity:{f(op)}}}to{{opacity:0;transform:translate({f(dx)}px,{f(dy)}px)}}}}#{k}{{animation:{k} {T}s steps({int(T * 2.2)}) -{f(ph)}s infinite}}"); out += f'<circle id="{k}" cx="{f(a[0] + ox, 1)}" cy="{f(a[1] + oy, 1)}" r="{r}"/>'
    doc.add(f'<g class="s" fill="#ffc98a">{out}</g>')


SX = .80
def size(lines, sx, sy):
    ""
    return min(.87 * sx / (max(len(l) for l in lines) * 8 * SX), .80 * sy / (len(lines) * 13.2 - 3), sx * {1: .0155, 2: .0135}.get(len(lines), .0118))


def keystrokes(n):
    ""
    R = random.Random(5); t, out = .8, []
    for j, s in enumerate(TX["room"][0]["lines"]):
        for i, c in enumerate(say(s, n, i=0)): out.append((t, j, i, c)); t += .075 * R.choice((1, 1, 1, 1.6, .8, 1.8)) * (.6 if c == " " else 1)
        t += .22
    return out, t


def room(n, box=None):
    ""
    L, M, k = room_layers(n); x0, y0, x1, y1 = box or (0, 0, W, HH); bw, bh = x1 - x0, y1 - y0; sc = L["amb"].width / W; crop = lambda im: im.crop((round(x0 * sc), round(y0 * sc), round(x1 * sc), round(y1 * sc)))
    g = next(s for s in M["screens"] if s["id"] == 0)["grid"]; sx, sy = (g[8][0] - g[0][0]) * W, (g[-9][1] - g[0][1]) * HH; at = lambda lines, d: f"1 0 0 1 {f(g[0][0] * W - x0 + sx * .07)} {f(g[0][1] * HH - y0 + (sy - (len(lines) * 13.2 - 3) * d) / 2)}"
    order = sorted([l for l in L if l[0] in "gs"], key=lambda l: (l[0] != "g", int(l[1:]))); many = {l: sum(s["group"] == l for s in M["screens"]) for l in order}; step = min(.46, 3.0 / max(1, len(order) - 1)); typing, lead = keystrokes(n); on = {l: lead + step * i for i, l in enumerate(order)}; boot = max(on.values()); last = order[-1]
    tick, c = [], 0
    for i, l in enumerate(order): m = many[l]; j = min(m, 6); nx = on[order[i + 1]] if i + 1 < len(order) else on[l] + step; tick += [(on[l] + (nx - on[l]) * q / j, max(1, round((c + m * (q + 1) / j) * n / k))) for q in range(j)]; c += m

    pages, t = [], .25
    for p in TX["room"]:
        ln = p["lines"]; typed = sum(len(s) for s in ln if "{i}" not in s) * .065 + sum(p.get("pauses", [.2] * 9)[:max(0, len(ln) - 1)]); ready = max(t + typed, boot + .4 if any("{i}" in s for s in ln) else 0); pages.append((p, t, ready + p.get("hold", 3))); t = pages[-1][2] + .5
    FAIL = t + .6; T = round(FAIL + 3.4, 2); TIME["room"] = dict(boot=boot, dark=FAIL, T=T); doc = Doc(bw, bh, T, say(TX["alt"]["room"], n), 3); pic = lambda name, q: doc.image(webp(crop(L[name]), q))
    doc.add(f'<image href="{webp(crop(L["amb"]), 84)}" width="{f(bw)}" height="{f(bh)}" preserveAspectRatio="none"/>'); lamp = doc.id("lamp"); doc.add(f'<g class="s"><g id="{lamp}">{doc.layer(pic("lamp", 84), [(0, 1), (FAIL + .25, .35), (FAIL + .42, .85), (FAIL + .60, .15), (FAIL + 1.0, .6), (FAIL + 1.15, 1)], cls="")}</g></g>'); doc.css.append(f"@keyframes {lamp}{{0%,to{{transform:translate(-.9px,.3px)}}25%{{transform:translate(0,-.2px)}}50%{{transform:translate(1px,.2px)}}75%{{transform:translate(.1px,-.3px)}}}}#{lamp}{{animation:{lamp} 7.2s steps(9) infinite}}")
    body = ""
    for p, a, b in pages:
        ln = p["lines"]; full = [say(s, n) for s in ln]; d = size(full, sx, sy); inner = ""; at_line = lambda j: f'translate(0 {f(j * 13.2 * d)}) scale({f(d * SX, 3)} {f(d, 3)})'
        for j, o in enumerate(ln):
            mine = [q for q in typing if q[1] == j]; end = lead if "{i}" in o else b - .3; wide = len(mine) * 8 * d * SX; e = doc.id("h"); doc.keys(e, "opacity", [(0, 0), (mine[0][0], .4), (mine[len(mine) // 2][0], .7), (mine[-1][0], 1), (end, 0)]); inner += f'<ellipse id="{e}" cx="{f(wide / 2)}" cy="{f(j * 13.2 * d + 5.5 * d)}" rx="{f(wide / 2 + 16 * d)}" ry="{f(15 * d)}" fill="url(#hg)"/><g fill="#e6f2ff" transform="{at_line(j)}">'
            for tc, _, i, c in mine:
                if c != " ": e = doc.id("k"); doc.keys(e, "visibility", [(0, "hidden"), (tc, "visible"), (end, "hidden")]); inner += f'<use id="{e}" href="{doc.glyph(c)}" x="{i * dots.CW}"/>'
            inner += "</g>"
        put = lambda x, j: f"translate({f(x * dots.CW * d * SX)}px,{f(j * 13.2 * d)}px)"; tail = next((j for j, o in enumerate(ln) if "{i}" in o), len(ln) - 1); e = doc.id("c"); doc.keys(e, "transform", [(0, put(0, 0))] + [(tc + .01, put(i + 1, j)) for tc, j, i, c in typing] + [(tq, put(len(say(ln[tail], n, i=v)), tail)) for tq, v in tick if "{i}" in ln[tail]] + [(b - .3, put(0, 0))]); doc.css.append("@keyframes cb{50%{opacity:0}}#cb{animation:cb .9s step-end infinite}"); inner += f'<g id="{e}"><rect id="cb" width="{f(7 * d * SX)}" height="{f(10 * d)}" fill="#e6f2ff"/></g>'
        for j, o in enumerate(ln):
            if "{i}" not in o: continue
            y = j * 13.2 * d
            for q, (tq, v) in enumerate(tick): e = doc.id("n"); txt = say(o, n, i=v); w = len(txt) * 8 * d * SX; nx = tick[q + 1][0] if q + 1 < len(tick) else b - .3; doc.keys(e, "visibility", ([(0, "visible")] if tq == 0 else [(0, "hidden"), (tq, "visible")]) + [(nx, "hidden")]); inner += f'<g id="{e}" fill="#e6f2ff"><ellipse cx="{f(w / 2)}" cy="{f(y + 5.5 * d)}" rx="{f(w / 2 + 16 * d)}" ry="{f(15 * d)}" fill="url(#hg)"/><g transform="translate(0 {f(y)}) scale({f(d * SX, 3)} {f(d, 3)})">{doc.line(txt)}</g></g>'
        body += f'<g transform="matrix({at(full, d)})">{inner}</g>'
    if TX["room_after_dark"]: ln = [say(s, n) for s in TX["room_after_dark"]]; d = size(ln, sx, sy); body += f'<g transform="matrix({at(ln, d)})">{doc.page(ln, FAIL + 1.35, T - .2, "", d, sx=SX, pace=.10)}</g>'
    if "hg" not in doc.used: doc.page(["."], 0, None, "", 1, still=True)
    doc.add(doc.layer(pic("main", 86) + body, [(0, 1), (boot + 4.5, .82), (boot + 4.58, 1), (FAIL, .5), (FAIL + .07, .8), (FAIL + .14, 0), (FAIL + 1.0, .55), (FAIL + 1.1, 1), (FAIL + 1.9, .86), (FAIL + 1.98, 1)]))
    R = random.Random(9); free = [boot + 2.4 + .62 * i for i in range(int((FAIL - boot - 3.2) / .62))]; R.shuffle(free)
    for i, l in enumerate(order):
        t = on[l]; pts = [(0, 1)] if t == 0 else [(0, 0), (t, .30), (t + .05, .55), (t + .10, .8), (t + .16, 1)]
        if l == last: pts += [(t + .42, .72), (t + .50, 1)]
        for q in sorted(free[i * 2:i * 2 + 2]): pts += [(q, .52), (q + .07, .86), (q + .13, 1)]
        d = .02 * (i % 5); pts += [(FAIL + d, .45), (FAIL + .08 + d, .7), (FAIL + .16 + d, 0)]; doc.add(doc.layer(pic(l, 82), pts))
        if l == last: im = crop(L[l]).filter(ImageFilter.GaussianBlur(3)); u = webp(im, 40, (im.width // 3, im.height // 3)); doc.add(doc.layer(doc.image(u), [(0, 0), (t + .16, .9), (t + .24, .6), (t + .34, .35), (t + .42, 0)]))
    doc.grain(GRAIN, .13); st = None
    for l in L: st = ImageChops.screen(st, L[l]) if st else L[l]
    ln = [say(s, n) for s in TX["room_still"]]; d = size(ln, sx, sy); sd = Doc(bw, bh, 1, doc.label); sd.add(f'<image href="{webp(crop(st), 84)}" width="{f(bw)}" height="{f(bh)}" preserveAspectRatio="none"/><g class="s" transform="matrix({at(ln, d)})">{sd.page(ln, 0, None, "", d, sx=SX, still=True)}</g>'); return doc.out(), sd.out(True)


def warp(g):
    ""
    def cr(p0, p1, p2, p3, t): return .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
    P = [[(g[j * 9 + i][0] * W, g[j * 9 + i][1] * HH) for i in range(9)] for j in range(7)]; q = lambda j, i, c: P[max(0, min(6, j))][max(0, min(8, i))][c]
    def at(u, v): x, y = u * 8, v * 6; i, j = int(min(7, max(0, x))), int(min(5, max(0, y))); return tuple(cr(*[cr(*[q(j + b, i + a, c) for a in (-1, 0, 1, 2)], x - i) for b in (-1, 0, 1, 2)], y - j) for c in (0, 1))
    return at


def typed(doc, at, lines, u0, v0, cw, lh, t0, t1, pace=.1, pauses=(), col="#e4f1ff", halo="#5b9dff", glow=.5, still=False):
    ""
    t, R, back, out, cur = t0, doc.R, "", "", []; ch = lh * dots.CH / 13.2
    if "hg" not in doc.used: doc.used.add("hg"); doc.defs.append(f'<radialGradient id="hg"><stop offset="0" stop-color="{halo}" stop-opacity="{glow}"/><stop offset=".5" stop-color="{halo}" stop-opacity="{f(glow * .42)}"/><stop offset="1" stop-color="{halo}" stop-opacity="0"/></radialGradient>')
    def M(u, v): a, b, c = at(u, v), at(u + cw, v), at(u, v + ch); return f"{f((b[0] - a[0]) / 8, 4)} {f((b[1] - a[1]) / 8, 4)} {f((c[0] - a[0]) / 13, 4)} {f((c[1] - a[1]) / 13, 4)} {f(a[0])} {f(a[1])}"
    for j, l in enumerate(lines):
        v = v0 + j * lh; a, b = at(u0 + len(l) * cw * .5, v + lh * .42), at(u0 + len(l) * cw, v + lh * .42); e = f'<ellipse cx="{f(a[0])}" cy="{f(a[1])}" rx="{f(b[0] - a[0] + 74)}" ry="76" fill="url(#hg)"/>'; t_ = t
        for i, c in enumerate(l):
            if c != " ":
                k = "" if still else doc.id("c"); out += f'<use href="{doc.glyph(c)}" transform="matrix({M(u0 + i * cw, v)})"' + ("" if still else f' id="{k}"') + "/>"
                if not still: doc.css.append(f"#{k}{{visibility:hidden;animation:{k} {f(doc.T)}s step-end infinite}}@keyframes {k}{{{f(t / doc.T * 100, 3)}%{{visibility:visible}}{f(t1 / doc.T * 100, 3)}%{{visibility:hidden}}}}")
            t += pace * R.choice((1, 1, 1, 1.8, 2, 1)) * (.6 if c == " " else 1); cur.append((t, u0 + (i + 1) * cw, v))
        back += e if still else doc.layer(e, [(0, 0), (t_ + (t - t_) * .25, .4), (t_ + (t - t_) * .6, .75), (t, 1), (t1, 0)], cls=""); t += pauses[j] if j < len(pauses) and j < len(lines) - 1 else 0
    doc.end = t
    if still: return f'<g class="s">{back}<g fill="{col}">{out}</g></g>'
    k = doc.id("cu"); doc.css.append(f"@keyframes {k}{{0%{{transform:matrix({M(u0, v0).replace(' ', ',')})}}" + "".join(f"{f(a / doc.T * 100, 3)}%{{transform:matrix({M(u, v).replace(' ', ',')})}}" for a, u, v in cur) + f"{f(t1 / doc.T * 100, 3)}%{{transform:matrix({M(u0, v0).replace(' ', ',')})}}}}#{k}{{animation:{k} {f(doc.T)}s step-end infinite}}@keyframes cu{{50%{{opacity:0}}}}.cu{{animation:cu 1.06s step-end infinite}}"); return f'<g class="s">{back}<g fill="{col}">{out}<g id="{k}"><rect class="cu" width="7" height="10"/></g></g></g>'


def field(d, k=1.0):
    ""
    s = next(q for q in json.loads((d / "meta.json").read_text())["screens"] if q["id"] == 0); uv, sid = pas(d, "uv", "RGBA"), pas(d, "sid", "RGB").getchannel("R"); w, h = 1180, 885; px = []; im = Image.new("RGB", (w // 4, h // 4))
    for y in range(h // 4):
        for x in range(w // 4): u, v = x / (w // 4) - .5, y / (h // 4) - .5; z = max(0, .46 - .78 * (u * u * .9 + v * v * 1.1)) * k; px.append(tuple(int(min(255, c * z * m)) for c, m in zip(layout.GLASS["main"], (.50, .74, 1.10))))
    im.putdata(px); im = im.resize((w, h), Image.BICUBIC); ln = Image.new("L", (1, h)); ln.putdata([255 if y % 5 < 3 else 176 if y % 5 == 3 else 196 for y in range(h)]); im = ImageChops.multiply(im, Image.merge("RGB", (ln.resize((w, h)),) * 3)); c = Image.new("RGB", uv.size); paint.lay(c, uv, (0, 0, *uv.size), im, sid, 0); return c, s, uv


def screen():
    ""
    d, X = PL / "screen", TX["screen"]; lines = X["lines"]; base, main = img(d, "base"), img(d, "main"); c, s, uv = field(d); at = warp(s["grid"]); nl = len(lines); cw, lh = min(.0455, .865 / max(map(len, lines))), .172; u0, v0 = max(.068, (1 - cw * max(map(len, lines))) / 2 * .85), (1 - nl * lh) / 2 + .01; pace = .10
    probe = Doc(W, HH, 60, "", 4); typed(probe, at, lines, u0, v0, cw, lh, .8, 60, pace, X.get("pauses", ())); a = probe.end + X.get("hold", 1.7); b = a + 1.7; T = round(b + .7, 2); TIME["screen"] = dict(off=a, on=b, T=T); doc = Doc(W, HH, T, TX["alt"]["screen"], 4); doc.add(f'<image href="{webp(base, 82)}" width="{W}" height="{HH}"/>')
    bloom = ImageEnhance.Brightness(c.filter(ImageFilter.GaussianBlur(26))).enhance(.35); cx, cy = at(.5, .5); org = f"transform-origin:{f(cx)}px {f(cy)}px"
    doc.add(doc.layer(doc.image(webp(ImageChops.screen(main, bloom), 80)), [(0, 1), (2.7, .93), (2.78, 1), (a, .55), (a + .08, .25), (a + .16, .10), (a + .45, .04), (a + .9, 0), (b + .10, .30), (b + .18, .8), (b + .26, 1)]))

    gh = img(PL / "ghost", "all").convert("RGBA"); gh.putalpha(uv.getchannel("A")); doc.defs.append(f'<g id="gx">{doc.image(webp(gh, 86))}</g>')
    def torn(cuts):
        o = ""
        for y0, y1, dx in cuts: q = doc.id("ct"); doc.defs.append(f'<clipPath id="{q}"><rect x="-40" y="{f(y0 * HH)}" width="{W + 80}" height="{f((y1 - y0) * HH)}"/></clipPath>'); o += f'<g clip-path="url(#{q})"><use href="#gx" x="{dx}"/></g>'
        return o
    doc.add(doc.layer(torn([(0, .27, 7), (.27, .40, -19), (.40, .58, 4), (.58, .66, 23), (.66, 1, -6)]), [(0, 0), (a + .60, 1), (a + .82, 0)], cls="")); doc.add(doc.layer(torn([(0, .36, -5), (.36, .47, 14), (.47, 1, -3)]), [(0, 0), (a + .90, .6), (a + 1.0, 0)], cls=""))
    body = typed(doc, at, lines, u0, v0, cw, lh, .8, a + .2, pace, X.get("pauses", ())); e = doc.id("tv"); doc.css.append(f"#{e}{{{org}}}"); doc.keys(e, "transform", [(0, "none"), (a, "scaleY(.60)"), (a + .06, "scaleY(.16)"), (a + .12, "scaleY(0)"), (b + .10, "scale(1,.05)"), (b + .16, "scale(1,.5)"), (b + .22, "scale(1,1.03)"), (b + .30, "none")]); doc.add(f'<g id="{e}"><g class="s">{doc.image(webp(c, 82))}</g>{body}</g>')
    ln, w = doc.id("ln"), abs(at(.97, .5)[0] - at(.03, .5)[0]); doc.defs.append('<radialGradient id="ln"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#cfe4ff" stop-opacity=".85"/><stop offset="1" stop-color="#5b9dff" stop-opacity="0"/></radialGradient>'); doc.css.append(f"#{ln}{{{org}}}"); doc.keys(ln, "transform", [(0, "scale(0)"), (a + .06, "scale(1,1)"), (a + .14, "scale(.62,.8)"), (a + .20, "scale(.22,.8)"), (a + .26, "scale(.05,1)"), (a + .4, "scale(.03,.7)"), (a + .5, "scale(0)"), (b, "scale(.3,.6)"), (b + .05, "scale(1,1)"), (b + .16, "scale(0)")]); doc.add(f'<g class="s"><ellipse id="{ln}" cx="{f(cx)}" cy="{f(cy)}" rx="{f(w / 2)}" ry="9" fill="url(#ln)"/></g>')
    doc.grain(GRAIN, .13); sd = Doc(W, HH, 1, doc.label); sd.add(f'<image href="{webp(ImageChops.screen(ImageChops.screen(base, ImageChops.screen(main, bloom)), c), 84)}" width="{W}" height="{HH}"/>' + typed(sd, at, lines, u0, v0, cw, lh, 0, 1, still=True)); return doc.out(), sd.out(True)


def windows(M, n):
    ""
    R = random.Random(41); cx, cy = 440, 290; L = []
    for w in M["windows"]:
        q = [(x * W, y * HH) for x, y in w["q"]]; x, y = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4; a = abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4)) / 2)
        if a < 3 or w["vis"] < .2 or ((x - cx) / 380) ** 2 + ((y - cy) / 330) ** 2 > .92: continue
        L.append(dict(q=q, x=x, y=y, a=a, m=(w["m"][0] * W, w["m"][1] * HH), k=R.random() - min(1, a / 260) * .55))
    L.sort(key=lambda w: w["k"]); return L[:n], len(L)
def street_meta(): return json.loads((PL / "street/meta.json").read_text())["screens"]
def lit(n): return min(n, windows(street_meta(), 0)[1])


def window(n):
    ""
    M = street_meta(); win, _ = windows(M, n); X = TX["window"]; lines = [say(s, n) for s in X["lines"]]; R = random.Random(8); a, b = 2.3, 3.7; st = 7; rack = [(a + (b - a) * i / st, i / st) for i in range(st + 1)]; typing = sum(map(len, lines)) * .11 + sum(X.get("pauses", [])); T = round(max(20, 6.0 + typing + 9), 2); TIME["window"] = dict(T=T); doc = Doc(W, HH, T, say(TX["alt"]["window"], n), 6); ring = "M" + "L".join(f"{f(x * W, 1)} {f(y * HH, 1)}" for x, y in M["ring"]) + "Z"
    COL = ("#ffd9a0", "#ffcf8a", "#cfe4ff", "#ffe2b8", "#a9d4ff", "#ffc27a", "#bfe9e2"); mid = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); L_ = lambda p, q: f"M{f(p[0], 1)} {f(p[1], 1)}L{f(q[0], 1)} {f(q[1], 1)}"; sharp = blur = ""
    doc.defs += [f'<clipPath id="ring"><path d="{ring}"/></clipPath>', f'<filter id="rb" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="26"/></filter><mask id="ringm"><path d="{ring}" fill="#fff" stroke="#000" stroke-width="44" filter="url(#rb)"/></mask>'] + [f'<radialGradient id="w{i}"><stop offset="0" stop-color="{c}" stop-opacity=".75"/><stop offset=".25" stop-color="{c}" stop-opacity=".30"/><stop offset=".6" stop-color="{c}" stop-opacity=".08"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for i, c in enumerate(COL)]
    for i, w in enumerate(win):
        j = i % len(COL); c = COL[j]; q = w["q"]; g = 10 + math.sqrt(w["a"]) * 2.3; mx, my = w["m"]; e = doc.id("w"); br = R.uniform(.62, 1); bar = max(.5, math.sqrt(w["a"]) * .055)
        sharp += f'<g id="{e}" opacity="{f(br)}"><circle cx="{f(w["x"], 1)}" cy="{f(w["y"], 1)}" r="{f(g, 1)}" fill="url(#w{j})"/><polygon points="{" ".join(f"{f(x, 1)},{f(y, 1)}" for x, y in q)}" fill="{c}" opacity=".92"/><path d="{L_(mid(q[0], q[1], .5), mid(q[3], q[2], .5))}{L_(mid(q[0], q[3], .30), mid(q[1], q[2], .30))}" stroke="#2a1a0e" stroke-width="{f(bar)}" fill="none"/>' + (f'<ellipse cx="{f(mx, 1)}" cy="{f(my, 1)}" rx="{f(3 + g * .22, 1)}" ry="{f(g * 1.7, 1)}" fill="url(#w{j})" opacity=".42"/>' if my < HH + 60 else "") + "</g>"
        bx, by, hr = w["x"] + R.uniform(-3, 3), w["y"], 27.4 + R.uniform(-1, 1); blur += '<path d="M' + "L".join(f"{f(bx + hr * math.cos(math.radians(-86 + 360 / 7 * q_)), 1)} {f(by + hr * math.sin(math.radians(-86 + 360 / 7 * q_)), 1)}" for q_ in range(7)) + f'Z" fill="{c}" stroke="{c}" stroke-width="1.8" stroke-linejoin="round" stroke-opacity=".45" opacity="{f(min(.50, .20 + w["a"] / 900))}"/>'; z = R.uniform(5, T - 3)
        if i % 3 == 0: doc.keys(e, "opacity", [(0, f(br)), (z, .2), (z + .09, f(br))])
    far, near = img(PL / "street", "all"), img(PL / "street-near", "all"); k_ = far.width / W; hole = Image.new("L", far.size, 96); ImageDraw.Draw(hole).polygon([(x * W * k_, y * HH * k_) for x, y in M["ring"]], fill=255); far = ImageChops.multiply(far, Image.merge("RGB", (hole.filter(ImageFilter.GaussianBlur(34 * k_)),) * 3))
    doc.add(f'<image href="{webp(far, 84)}" width="{W}" height="{HH}"/><g mask="url(#ringm)" class="s">{sharp}</g>'); doc.css.append(".i{isolation:isolate}"); doc.add(doc.layer(f'<image href="{webp(near, 84)}" width="{W}" height="{HH}"/><g clip-path="url(#ring)" class="s">{blur}</g>', [(0, 1)] + [(t, f(1 - k * k * (3 - 2 * k))) for t, k in rack] + [(T, 0)], loop=False, cls="i"))
    drops = lambda i, w_, h_, cnt, lo, hi, ln, sw: f'<pattern id="{i}" width="{w_}" height="{h_}" patternUnits="userSpaceOnUse" patternTransform="rotate(6)">' + "".join(f'<path d="M{R.randint(2, w_ - 3)} {R.randint(0, h_ - ln[1])}v{R.randint(*ln)}" stroke="#fff0dc" stroke-width="{f(R.uniform(*sw))}" stroke-linecap="round" stroke-opacity="{f(R.uniform(lo, hi))}"/>' for _ in range(cnt)) + "</pattern>"
    doc.defs += [drops("rn", 173, 211, 30, .30, .75, (16, 38), (.7, 1.3)), drops("rf", 311, 397, 9, .22, .5, (70, 130), (1.6, 2.8))]; masks = "".join(f'<circle cx="{f(x * W, 0)}" cy="{f(y * HH, 0)}" r="{f(1700 / z ** .85, 0)}" fill="url(#lm)"/>' for x, y, z in M["lamps"][:4]); doc.defs.append(f'<radialGradient id="lm"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".35" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><mask id="rm"><rect width="{W}" height="{HH}" fill="#fff" opacity=".42"/>{masks}</mask>')
    r1, r2, r3 = doc.id("r"), doc.id("r"), doc.id("r"); fall = lambda i, dx, dy, t, n_: doc.css.append(f"@keyframes {i}{{to{{transform:translate({dx}px,{dy}px)}}}}#{i}{{animation:{i} {t}s steps({n_}) infinite}}"); fall(r1, -22.06, 209.84, .5, 6); fall(r2, -22.06, 209.84, .75, 9); fall(r3, -41.5, 394.83, .42, 5)
    rings = ""
    for i in range(26):
        y = R.uniform(.44, .97); x = R.uniform(.60 - .22 * (y - .4), .79 + .06 * (y - .4)); z = (y - .33) * 15; e = doc.id("q"); t_ = R.choice((1.2, 1.5, 1.8, 2.1)); doc.css.append(f"@keyframes {e}{{0%{{transform:scale(.1);opacity:.95}}45%{{transform:scale(1);opacity:0}}to{{transform:scale(1);opacity:0}}}}#{e}{{transform-origin:{f(x * W)}px {f(y * HH)}px;animation:{e} {t_}s steps({int(t_ * 12)}) -{f(R.uniform(0, t_))}s infinite}}"); rings += f'<ellipse id="{e}" cx="{f(x * W, 1)}" cy="{f(y * HH, 1)}" rx="{f(1.6 + z * .95, 1)}" ry="{f(.6 + z * .40, 1)}"/>'
    doc.add(doc.layer(f'<g clip-path="url(#ring)" class="s"><g fill="none" stroke="#ffe9cc" stroke-width="1.1">{rings}</g><g mask="url(#rm)"><rect id="{r1}" x="-40" y="-230" width="950" height="860" fill="url(#rn)"/><g transform="scale(.6)" opacity=".8"><rect id="{r2}" x="-40" y="-230" width="1500" height="1260" fill="url(#rn)"/></g><g opacity=".55"><rect id="{r3}" x="-60" y="-420" width="1000" height="1080" fill="url(#rf)"/></g></g></g>', [(0, 0), (a + .8, .4), (b - .2, .8), (b, 1), (T, 1)], loop=False, cls=""))
    dot = min(2.2, 560 / (max(map(len, lines)) * 8 * .92)); y = HH - 30 - (len(lines) * 13.2 - 3) * dot; put = lambda dc, **k: f'<g class="s" transform="translate(40 {f(y)})">' + dc.page(lines, 5.4, None, "", dot, loop=False, pace=.09, holds=dict(enumerate(X.get("pauses", []))), glow=.30, **k) + "</g>"
    doc.add(put(doc)); doc.grain(GRAIN, .13); sd = Doc(W, HH, 1, doc.label); sd.defs = [d for d in doc.defs if 'id="ring' in d or 'id="w' in d]; sd.add(f'<image href="{webp(far, 84)}" width="{W}" height="{HH}"/><g mask="url(#ringm)" class="s">{sharp}</g>' + put(sd, still=True)); return doc.out(), sd.out(True)


def readme(n):
    esc = lambda s: html.escape(s, True); last = prs(n)[::-1][:12]; pic = lambda k, alt, ph=False: "<picture>" + f'<source media="(prefers-reduced-motion: reduce)" srcset="{ROOM}still/{k}.svg">' + (f'<source media="(max-width: 600px)" srcset="{ROOM}{k}-phone.svg">' if ph else "") + f'<img src="{ROOM}{k}.svg" width="100%" alt="{esc(alt)}"></picture>'; ask = lambda q, b: f"<details>\n<summary><samp>{esc(q)}</samp></summary>\n<br>\n{b}\n</details>\n"
    links = " · ".join(f'<a href="{p["url"]}">{nice(p["repo"]).replace(" ", "&nbsp;").replace("-", "&#8209;")}</a>' for p in last); rows = "<br>\n".join(f'<samp><a href="{p["url"]}">{nice(p["repo"])}</a></samp> {esc(p["title"])}' for p in last); more = f'<a href="{esc(ALL)}">{esc(say(TX["all"], n))}</a>'
    return f"""<p align="center"><a href="{esc(ALL)}">{pic("room", say(TX["alt"]["room"], n), True)}</a></p>

<p align="center"><samp>{esc(say(TX["under"], n))}<br>{links}{" · " + more if n > 12 else ""}</samp></p>

{ask(TX["ask_screen"], f'<p>{pic("screen", TX["alt"]["screen"])}</p>' + chr(10) + f'<p>{rows}<br>' + chr(10) + f'<samp>{more}</samp></p>')}
{ask(TX["ask_window"], f'<p>{pic("window", say(TX["alt"]["window"], n))}</p>')}"""


def build(n, out, what=("room", "room-phone", "screen", "window")):
    check(n); pics = out / ROOM; (pics / "still").mkdir(parents=True, exist_ok=True); make = {"room": lambda: room(n), "room-phone": lambda: room(n, (188, 0, 658, 600)), "screen": screen, "window": lambda: window(n)}
    for k in what: a, b = make[k](); (pics / f"{k}.svg").write_text(a, encoding="utf-8", newline="\n"); (pics / f"still/{k}.svg").write_text(b, encoding="utf-8", newline="\n"); print(f"{k}.svg {len(a) // 1024} KB, still {len(b) // 1024} KB")
    (out / "README.md").write_text(readme(n), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    t = time.time(); A = [a for a in sys.argv[1:] if not a.startswith("--")]; only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), None); N = int(A[0]) if A and A[0].isdigit() else len(PR); out = Path(A[-1]) if A and not A[-1].isdigit() else H.parent
    build(N, out, *([only] if only else [])); print(f"merged {N}, room state {pick('room', N)[1]}, {time.time() - t:.0f} s")
