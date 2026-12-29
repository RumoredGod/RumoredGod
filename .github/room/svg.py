""
import base64, html, io, random
from PIL import Image
import dots


def webp(im, q=60, size=None):
    if size: im = im.resize(size, Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


f = lambda v, d=2: f"{v:.{d}f}".rstrip("0").rstrip(".") or "0"


class Doc:
    ""
    def __init__(s, w, h, T, label, seed=1, bg="#020306"): s.w, s.h, s.T, s.label, s.R, s.bg = w, h, T, label, random.Random(seed), bg; s.css = [".s{mix-blend-mode:screen}.o{mix-blend-mode:overlay}"]; s.defs, s.body, s.n, s.used = [], [], 0, set()
    def id(s, p="e"): s.n += 1; return f"{p}{s.n}"
    def add(s, x): s.body.append(x); return s
    def keys(s, el, prop, pts, loop=True, ease="step-end", extra=""):
        ""
        T = s.T; pts = sorted(pts, key=lambda p: p[0]); pts = pts if pts[0][0] <= 0 else [(0, pts[-1][1] if loop else pts[0][1])] + pts; k = "".join(f"{f(min(100, t / T * 100), 3)}%{{{prop}:{v}}}" for t, v in pts)
        s.css.append(f"@keyframes {el}{{{k}}}#{el}{{animation:{el} {f(T)}s {ease} {'infinite' if loop else 'both'}{extra}}}")
    def image(s, uri, x=0, y=0, w=None, h=None, cls="", id=""): return f'<image{f" id={chr(34)}{id}{chr(34)}" if id else ""}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} href="{uri}" x="{f(x)}" y="{f(y)}" width="{f(w or s.w)}" height="{f(h or s.h)}" preserveAspectRatio="none"/>'
    def layer(s, inner, pts=None, loop=True, cls="s", op=None):
        i = s.id("l")
        if pts: s.keys(i, "opacity", pts, loop)
        return f'<g id="{i}" class="{cls}"{f" opacity={chr(34)}{f(op)}{chr(34)}" if op is not None else ""}>{inner}</g>'

    def glyph(s, c):
        if c not in s.used: s.used.add(c); s.defs.append(f'<path id="G{ord(c)}" d="' + "".join(f"M{x} {f(y + .10)}h{f(n + .1)}v.76h-{f(n + .1)}z" for x, y, n in dots.runs(c)) + '"/>')
        return f"#G{ord(c)}"
    def line(s, text): return "".join(f'<use href="{s.glyph(c)}" x="{i * dots.CW}"/>' for i, c in enumerate(text) if c != " ")
    def page(s, lines, t0, t1, M, dot, sx=.92, lead=13.2, pace=.085, pause=.35, col="#e6f2ff", halo="#5b9dff", glow=.55, loop=True, still=False, cursor=True, holds=None, jitter=True, erase=0.0):
        ""
        T, t, out, back, cur = s.T, t0, "", "", []; dx = dot * sx
        if "hg" not in s.used: s.used.add("hg"); s.defs.append(f'<radialGradient id="hg"><stop offset="0" stop-color="{halo}" stop-opacity="{glow}"/><stop offset=".5" stop-color="{halo}" stop-opacity="{f(glow * .42)}"/><stop offset="1" stop-color="{halo}" stop-opacity="0"/></radialGradient>')
        for j, l in enumerate(lines):
            if not l: t += .12; continue
            w = len(l) * dots.CW * dx; y = j * lead * dot; times = [(0, 0)] if t > 0 else []
            for i, c in enumerate(l): times.append((t, i + 1)); cur.append((t, (i + 1) * dots.CW, j * lead)); t += pace * (s.R.choice((1, 1, 1, 1.7, .8, 2.1)) if jitter else 1) * (.5 if c == " " else 1)
            if erase and t1 is not None and not still: times += [(t1 - erase + erase * q / 6, round(len(l) * (1 - q / 6))) for q in range(1, 7)]
            body = f'<g transform="translate(0 {f(y)}) scale({f(dx, 3)} {f(dot, 3)})">{s.line(l)}</g>'; el = f'<ellipse cx="{f(w * .5)}" cy="{f(y + 5.5 * dot)}" rx="{f(w * .5 + 16 * dot)}" ry="{f(15 * dot)}" fill="url(#hg)"/>'
            if still: out += body; back += el; continue
            k = s.id("k"); g = s.id("h"); vals = ";".join(f(i * dots.CW * dx + (.5 * dx if i else 0)) for _, i in times); kt = ";".join(f(min(.99999, q / T), 5) for q, _ in times)
            s.defs.append(f'<clipPath id="{k}"><rect x="-1" y="{f(y - 2 * dot)}" height="{f(15 * dot)}" width="0"><animate attributeName="width" dur="{f(T)}s" calcMode="discrete" values="{vals}" keyTimes="{kt}" {"repeatCount=" + chr(34) + "indefinite" + chr(34) if loop else "fill=" + chr(34) + "freeze" + chr(34)}/></rect></clipPath>'); out += f'<g clip-path="url(#{k})">{body}</g>'
            on = [q for q in times if not (erase and t1 is not None and q[0] > t1 - erase)]; s.keys(g, "opacity", [(0, 0), (on[-1][0] - (on[-1][0] - on[min(1, len(on) - 1)][0]) * .5, .6), (on[-1][0], 1)] + ([(t1 - erase * .6, .4), (t1 - erase * .2, 0)] if erase and t1 is not None else []), loop); back += f'<g id="{g}">{el}</g>'; t += (holds or {}).get(j, pause)
        if still: return f'<g fill="{col}"' + (f' transform="matrix({M})"' if M else "") + f'>{back}{out}</g>'
        if cursor and cur:
            kt = ";".join(f(min(.99999, q / T), 5) for q, _, _ in ([(0, 0, 0)] if cur[0][0] > 0 else []) + cur); X = ";".join(f(x) for _, x, _ in ([(0, 0, 0)] if cur[0][0] > 0 else []) + cur); Y = ";".join(f(y) for _, _, y in ([(0, 0, 0)] if cur[0][0] > 0 else []) + cur); rp = 'repeatCount="indefinite"' if loop else 'fill="freeze"'
            out += f'<g transform="scale({f(dx, 3)} {f(dot, 3)})"><rect class="cu" y="0" width="7" height="10"><animate attributeName="x" dur="{f(T)}s" calcMode="discrete" values="{X}" keyTimes="{kt}" {rp}/><animate attributeName="y" dur="{f(T)}s" calcMode="discrete" values="{Y}" keyTimes="{kt}" {rp}/></rect></g>'
            if "cu" not in s.used: s.used.add("cu"); s.css.append("@keyframes cu{50%{opacity:0}}.cu{animation:cu 1.06s step-end infinite}")
        p = s.id("p"); s.keys(p, "visibility", [(0, "hidden" if t0 > 0 else "visible")] + ([(max(0, t0 - .25), "visible")] if t0 > 0 else []) + ([(t1, "hidden")] if t1 is not None and t1 < T else []), loop); s.end = t
        g = f'<g id="{p}" fill="{col}">{back}{out}</g>'; return f'<g transform="matrix({M})">{g}</g>' if M else g

    def grain(s, uri, op=.15, step=.11, w=220, h=160):
        i = s.id("gr"); pts = [(0, 0), (-73, -41), (-19, -102), (-141, -17), (-52, -133), (-113, -84), (-31, -60)]; s.defs.append(f'<pattern id="gp" width="{w}" height="{h}" patternUnits="userSpaceOnUse"><image href="{uri}" width="{w}" height="{h}"/></pattern>')
        s.css.append(f"@keyframes {i}{{" + "".join(f"{f(k / len(pts) * 100, 3)}%{{transform:translate({x}px,{y}px)}}" for k, (x, y) in enumerate(pts)) + f"}}#{i}{{animation:{i} {f(step * len(pts))}s step-end infinite}}"); s.add(f'<rect id="{i}" width="{s.w + 220}" height="{s.h + 160}" fill="url(#gp)" opacity="{op}"/>')
    def out(s, still=False): 
        css = "".join(s.css) if not still else ".s{mix-blend-mode:screen}.o{mix-blend-mode:overlay}"
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(s.w)}" height="{f(s.h)}" viewBox="0 0 {f(s.w)} {f(s.h)}" role="img" aria-label="{html.escape(s.label, True)}"><style>{css}</style><defs>{"".join(s.defs)}</defs><rect width="{f(s.w)}" height="{f(s.h)}" fill="{s.bg}"/>{"".join(s.body)}</svg>\n'
