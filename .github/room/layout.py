""
import math, random
W, YB, YF, HT = 1.62, 4.2, -1.55, 2.62
LAMP = (-6.0, -1.0, -.60)
PANE = -W - .10
WIN = (2.02, 3.84, .60, 2.20)
SASH = (2.76, 1.62)
SIGN = dict(x0=-1.10, x1=.97, z0=1.90, z1=2.18)
MAIN = (0.0, 1.86, .262, 0.0)
KEYS = (.30, 1.50, 0.0, 12)
HOLE = (2.40, 1.91, .135, .115)
DOOR = (.16, .96, 2.02)
GAP = (.42, .40)
NEW = 8


def lerp(n, pts):
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if n <= b: return x + (y - x) * max(0, n - a) / (b - a)
    return pts[-1][1]


def view(name, n=7):
    ""
    if name == "room": y = lerp(n, [(12, 0.0), (24, -.16), (40, -.30), (100, -.48)]); return dict(at=(0, y, .90), to=(0, 4.2, .90), f=560, w=846, shift=-85 / 846, focus=2.0 - y, fstop=2.2)
    return VIEWS[name]


VIEWS = dict(
    screen=dict(at=(-.155, 1.130, .750), to=(.004, 1.900, .652), f=862, w=846, focus=.79, fstop=5.6),
    street=dict(at=(-1.470, 2.478, 1.973), to=(-1.710, 2.400, 1.910), f=760, w=846, focus=30.0, aperture=.020),
    streetnear=dict(at=(-1.470, 2.478, 1.973), to=(-1.710, 2.400, 1.910), f=760, w=846, focus=.262, aperture=.020),
)
BEIGE, GREY, OLIVE, INK, BLUE, BONE, RUST = (.46, .43, .35), (.27, .28, .28), (.17, .185, .125), (.075, .08, .088), (.11, .16, .21), (.60, .58, .51), (.26, .11, .065)
COLORS = (BEIGE, GREY, OLIVE, INK, BLUE, BONE, RUST)


LIGHT = dict(main=(.36, .68, 1.15), ice=(.30, .62, 1.20), cyan=(.20, .86, 1.02), green=(.30, 1.0, .48), amber=(1.10, .56, .12), white=(.72, .88, 1.05), violet=(.58, .50, 1.25), red=(1.2, .26, .16))
GLASS = dict(main=(120, 186, 255), ice=(104, 170, 255), cyan=(72, 214, 236), green=(96, 236, 140), amber=(255, 172, 66), white=(196, 220, 255), violet=(168, 150, 255), red=(255, 96, 76))
HUES = "ice cyan green ice white amber ice cyan white ice ice violet cyan ice white ice amber red ice white green ice cyan cyan".split()
def hue(id): return "main" if id == 0 else HUES[(id - 1) % len(HUES)] if id <= 24 else "ice cyan ice white ice green cyan ice amber ice white cyan ice violet ice cyan".split()[(id * 7) % 16]
def light(id): return LIGHT[hue(id)]


def S(id, kind, sc, x, y, z, yaw, col, sup=(), **k): return dict(id=id, kind=kind, sc=sc, at=(x, y, z), yaw=yaw, col=col, sup=sup, **k)


SLOTS = [
    S(1, "monitor", 1.32, -.88, 2.60, .40, -13, BEIGE, [("case", .62, .54, .40, -.88, 2.86, 0, -11)]),
    S(2, "portable", 1.46, .90, 2.62, .36, 14, OLIVE, [("crate", .68, .46, .36, .90, 2.80, 0, 12)]),
    S(3, "strip", 1.36, -.86, 2.64, .988, -9, GREY),
    S(4, "cabinet", 1.16, 1.28, 2.96, 0, 18, BLUE),
    S(5, "chassis", 1.28, -1.12, 1.98, 0, -20, INK),
    S(6, "scope", 1.58, .68, 2.74, .810, 8, GREY),
    S(7, "bubble", 1.30, 1.12, 2.02, 0, 21, BONE),
    S(8, "monitor", .96, -.24, 3.34, 1.0, 2, GREY, [("shelf", 1.20, .52, 1.0, .06, 3.52, 0, 0)]),
    S(9, "terminal", .98, .34, 3.26, 1.0, -3, BEIGE),
    S(10, "luggable", 1.34, -.60, 2.10, 0, -9, RUST),
    S(11, "luggable", 1.26, .62, 2.06, 0, 11, INK),
    S(12, "portable", 1.18, 1.25, 3.04, 1.626, 17, BONE),
    S(13, "panel", 1.08, 1.40, 2.28, .96, 44, GREY, [("bracket", .50, .30, .03, 1.45, 2.36, .93, 44)]),
    S(14, "strip", 1.28, .68, 2.78, 1.300, 7, BLUE),
    S(15, "scope", 1.22, 1.36, 2.34, 1.455, 42, OLIVE, [("bracket", .52, .34, .03, 1.42, 2.44, 1.425, 42)]),
    S(16, "strip", 1.32, -1.30, 1.98, .60, -36, GREY, [("bracket", .60, .30, .03, -1.38, 2.06, .57, -36)]),
    S(17, "strip", 1.42, -.96, 1.36, 0, -17, BEIGE),
    S(18, "monitor", 1.02, 1.22, 1.78, .0, 30, RUST),
    S(19, "strip", 1.22, .04, 1.99, .936, 1, OLIVE),
    S(20, "clamshell", 1.25, -.44, 1.40, 0, -13, INK),
    S(21, "strip", 1.20, -.60, 2.12, .400, -7, BONE),
    S(22, "terminal", 1.05, .62, 2.06, .385, 9, GREY),
    S(23, "panel", 1.00, -1.28, 1.90, 1.12, -40, INK, [("chain", .3, .02, 1.05, -1.28, 1.92, 1.53, -40)]),
    S(24, "luggable", 1.22, 1.02, 1.42, 0, 21, BLUE),
]


TALL = dict(monitor=lambda k: .058 + .30 * k + .130, strip=lambda k: .181, luggable=lambda k: .2025 * k + .147, scope=lambda k: .19 * k + .126, portable=lambda k: .225 * k + .110, terminal=lambda k: .255 * k + .205, bubble=lambda k: .40 * k + .13, portrait=lambda k: .365 * k + .155, clamshell=lambda k: .20 * k + .10)
SIZE = {"strip": 1.25, "monitor": 1.12, "luggable": 1.28, "scope": 1.35, "portable": 1.24, "terminal": 1.08, "bubble": 1.0, "portrait": 1.05, "clamshell": 1.2}
COLS = dict(
    L1=(-.98, 1.36, -21, .188), R1=(1.04, 1.42, 23, .395), L2=(-.62, 2.10, -9, .588), R2=(.63, 2.08, 9, .860), C1=(.02, 2.02, 0, 1.122), FL=(-.64, .80, -15, 0), FR=(.67, .84, 17, 0), FC=(.0, .90, 1, 0))
PLAN = {
    25: ("L1", "portable", 1.24, OLIVE), 26: ("R1", "scope", 1.35, GREY), 27: ("L2", "luggable", 1.25, RUST), 28: ("C1", "strip", 1.28, BONE), 29: ("R2", "clamshell", 1.24, INK), 30: ("L1", "luggable", 1.28, BLUE),
    31: ("R1", "luggable", 1.20, BEIGE), 32: ("L2", "strip", 1.22, GREY), 33: ("R1", "strip", 1.26, INK), 34: ("L1", "strip", 1.24, BONE), 35: ("L1", "scope", 1.20, BLUE),
    40: ("FC", "strip", 1.34, BONE), 45: ("FL", "luggable", 1.36, OLIVE), 50: ("FR", "monitor", 1.10, BEIGE), 55: ("FC", "strip", 1.26, INK), 60: ("FL", "strip", 1.24, BONE), 65: ("FR", "strip", 1.22, GREY), 70: ("FC", "strip", 1.18, OLIVE), 75: ("FL", "scope", 1.40, GREY),
    80: ("FR", "portable", 1.28, RUST), 85: ("FL", "strip", 1.22, BLUE), 90: ("FR", "strip", 1.26, BONE), 95: ("FR", "strip", 1.04, GREY, .09, -13), 100: ("FL", "strip", 1.06, RUST, -.11, 11)}
HEAP = dict(B1=(-1.34, 1.12, -30), B2=(1.42, 1.14, 33), B3=(-1.36, .58, -30), B4=(1.40, .60, 30), R3=(1.33, 1.84, 36), L3=(-1.33, 1.72, -34), B5=(-1.36, .04, -30), B6=(1.40, .06, 30), B7=(-1.34, -.46, -20), B8=(1.38, -.46, 20), B9=(-.80, -1.0, -8), B0=(.90, -1.0, 8))
HEAPS = [c for r in (("B1", "B2"), ("B1", "B2", "R3"), ("B3", "B4"), ("B3", "B4", "L3"), ("B5", "B6"), ("B7", "B8"), ("B9", "B0")) for c in r * 4]


def later():
    ""
    R = random.Random(78); z = {k: v[3] for k, v in COLS.items()}; h = {k: (.500 if k == "R3" else 1.56 if k == "L3" else 0.0) for k in HEAP}; out = []; i = 0; last = ""
    for id in range(25, 101):
        if id in PLAN:
            c, k, sc, col, dx, dyaw = (*PLAN[id], 0, 0)[:6]; x, y, yaw, _ = COLS[c]; x += dx; yaw += dyaw; out.append(S(id, k, sc, x + R.uniform(-.03, .03), y + R.uniform(-.03, .03), z[c] + .001, yaw + R.uniform(-4, 4), col, front=int(c[0] == "F"))); z[c] += TALL[k](sc) + .002; continue
        while True:
            c = HEAPS[i % len(HEAPS)]; i += 1; x, y, yaw = HEAP[c]; room = 2.42 - h[c]; ks = [k for k in ("monitor", "luggable", "scope", "portable", "terminal", "portrait", "clamshell") if k != last and (k not in ("terminal", "portrait", "clamshell") or room < .75)]; R.shuffle(ks); got = None
            for k in ks + ["strip"]:
                sc = SIZE[k] * R.uniform(.92, 1.10)
                if TALL[k](sc) <= room: got = (k, sc); break
            if got: break
            assert i < 5000, "no room left for more machines"
        k, sc = got; last = k; out.append(S(id, k, sc, x + R.uniform(-.035, .035), y + R.uniform(-.04, .04), h[c] + .001, yaw + R.uniform(-6, 6), R.choice(COLORS))); h[c] += TALL[k](sc) + .002
    return out


_later = later()
def slots(n): return (SLOTS + _later)[:n]
def group(id, n):
    ""
    if id == 0: return "main"
    if id > n - NEW or n <= NEW + 2: return f"s{id}"
    return f"g{(id - 1) * 4 // max(1, n - NEW) + 1}"
