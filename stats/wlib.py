import math, random
from html import escape

FONT = "Inter,Segoe UI,Arial,sans-serif"
BG1, BG2 = "#1E202C", "#292438"
C_MAIN, C_LIGHT, C_PALE, C_DARK, C_ACC = "#A58ABB", "#C0B1D1", "#E2D8EB", "#693B93", "#763CAC"
PANEL1, PANEL2, PANEL_STROKE = "#2C2A3B", "#232131", "#4A3E5A"


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def T(x, y, s, size, fill, weight=400, anchor="start", ls=None, extra=""):
    l = f' letter-spacing="{ls}"' if ls else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text x="{f(x)}" y="{f(y)}" fill="{fill}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}"{a}{l}{extra}>{escape(str(s), quote=False)}</text>')


# ------------------------------------------------------------------ animation helpers
def reveal(L, delay, dur=1.2, total=None):
    """stroke-draw-in animation without flicker: holds the hidden state until `delay`."""
    total = total or (delay + dur)
    k = delay / total
    return (f'<animate attributeName="stroke-dashoffset" values="{f(L)};{f(L)};0" keyTimes="0;{k:.3f};1" '
            f'dur="{f(total)}s" calcMode="linear" fill="freeze"/>')


def fade_in(delay, dur=0.8):
    total = delay + dur
    return (f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{delay/total:.3f};1" '
            f'dur="{f(total)}s" fill="freeze"/>')


def pulse(d, L, dur, begin=0, color="#F1E9FA", w=2.6, seg=9):
    return (f'<path d="{d}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none" '
            f'stroke-dasharray="{seg} {f(L+40)}" stroke-dashoffset="{seg}">'
            f'<animate attributeName="stroke-dashoffset" from="{seg}" to="{f(-(L+40))}" dur="{f(dur)}s" '
            f'begin="{f(begin)}s" repeatCount="indefinite"/></path>')


def poly_len(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def poly_d(pts):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)


def circuit_link(pts, color=C_MAIN, w=2, dur=3.5, begin=0, ends=("ring", "dot")):
    """A static trace with terminals + a flowing data pulse."""
    d = poly_d(pts)
    L = poly_len(pts)
    s = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>']
    for (x, y), k in zip((pts[0], pts[-1]), ends):
        if k == "ring":
            s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="4.4" fill="{BG1}" stroke="{C_PALE}" stroke-width="1.7"/>')
        elif k == "dot":
            s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="3.3" fill="{C_LIGHT}"/>')
    s.append(pulse(d, L, dur, begin))
    return "".join(s)


# ------------------------------------------------------------------ circuit crest (top-right)
class Crest:
    def __init__(self, seed, bounds):
        self.rnd = random.Random(seed)
        self.b = bounds
        self.art, self.pulses = [], []

    def inside(self, x, y):
        x0, y0, x1, y1 = self.b
        return x0 <= x <= x1 and y0 <= y <= y1

    def trim(self, pts):
        if not self.inside(*pts[0]):
            return None
        res = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(L))
            for k in range(1, n + 1):
                t = k / n
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                if not self.inside(x, y):
                    if k > 1:
                        tt = (k - 1) / n
                        res.append((x0 + (x1 - x0) * tt, y0 + (y1 - y0) * tt))
                    return res, False
            res.append((x1, y1))
        return res, True

    def term(self, x, y, kind, ang=0):
        if kind == "dot":
            return f'<circle cx="{f(x)}" cy="{f(y)}" r="3" fill="{C_LIGHT}"/>'
        if kind == "ring":
            return f'<circle cx="{f(x)}" cy="{f(y)}" r="4" fill="{BG1}" stroke="{C_PALE}" stroke-width="1.6"/>'
        if kind == "pad":
            return (f'<rect x="-2.4" y="-5.5" width="4.8" height="11" fill="{C_PALE}" '
                    f'transform="translate({f(x)} {f(y)}) rotate({f(ang)})"/>')
        if kind == "tiny":
            return f'<circle cx="{f(x)}" cy="{f(y)}" r="1.8" fill="{C_MAIN}"/>'
        return ""

    def chip(self, cx, cy, size, rot, n, pitch, reach, spread, sides="tblr", density=1.0):
        r = self.rnd
        hs = size / 2
        pin = 5
        tr = []
        omap = {"top": (lambda u, v: (v, -u)), "bottom": (lambda u, v: (v, u)),
                "left": (lambda u, v: (-u, v)), "right": (lambda u, v: (u, v))}
        a = math.radians(rot)

        def world(lx, ly):
            return (cx + lx * math.cos(a) - ly * math.sin(a), cy + lx * math.sin(a) + ly * math.cos(a))

        for key, side in zip("tblr", ["top", "bottom", "left", "right"]):
            if key not in sides:
                continue
            for i in range(n):
                if r.random() > density:
                    continue
                v0 = (i - (n - 1) / 2) * pitch
                u0 = hs + pin
                rank = abs(i - (n - 1) / 2)
                sg = 1 if v0 > 0 else (-1 if v0 < 0 else r.choice([-1, 1]))
                f1 = r.uniform(7, 18) + (n / 2 - rank) * r.uniform(1, 4)
                s = sg * (spread * (0.5 + rank * r.uniform(.7, 1.3)) + r.uniform(0, 6))
                f2 = r.uniform(.25, 1) * reach
                uv = [(u0, v0), (u0 + f1, v0), (u0 + f1 + abs(s), v0 + s), (u0 + f1 + abs(s) + f2, v0 + s)]
                if r.random() < .5:
                    s2 = -sg * r.uniform(7, 20)
                    uu, vv = uv[-1]
                    uv += [(uu + abs(s2), vv + s2), (uu + abs(s2) + r.uniform(8, .5 * reach), vv + s2)]
                world_pts = [world(*omap[side](u, v)) for u, v in uv]
                res = self.trim(world_pts)
                if not res or len(res[0]) < 2:
                    continue
                pts, complete = res
                w = r.choice([1.3, 1.6, 1.9, 2.2])
                col = r.choices([C_MAIN, C_LIGHT, C_PALE, C_DARK], [4, 3, 1, 1.4])[0]
                if col == C_DARK:
                    w = 2.4
                d = poly_d(pts)
                tr.append(f'<path d="{d}" stroke="{col}" stroke-width="{w}"/>')
                (xa, ya), (xb, yb) = pts[-2], pts[-1]
                if complete:
                    k = r.choices(["dot", "ring", "pad", "tiny", None], [4, 4, 2, 2, 1])[0]
                    if k:
                        tr.append(self.term(xb, yb, k, math.degrees(math.atan2(yb - ya, xb - xa)) + 90))
                L = poly_len(pts)
                if L > 90 and r.random() < .55:
                    self.pulses.append((d, L))
        self.art.append(f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">{"".join(tr)}</g>')
        g = [f'<g transform="translate({f(cx)} {f(cy)}) rotate({f(rot)})">',
             f'<rect x="{f(-hs-6)}" y="{f(-hs-6)}" width="{f(size+12)}" height="{f(size+12)}" rx="4" fill="{C_DARK}" opacity=".25"/>']
        npin = max(4, int(size / 7))
        pp = (size - 8) / npin
        for k in range(npin):
            p = -hs + 4 + pp * (k + .5)
            g.append(f'<rect x="{f(p-1.5)}" y="{f(-hs-pin)}" width="3" height="{pin+1}" fill="{C_LIGHT}"/>'
                     f'<rect x="{f(p-1.5)}" y="{f(hs-1)}" width="3" height="{pin+1}" fill="{C_LIGHT}"/>'
                     f'<rect x="{f(-hs-pin)}" y="{f(p-1.5)}" width="{pin+1}" height="3" fill="{C_LIGHT}"/>'
                     f'<rect x="{f(hs-1)}" y="{f(p-1.5)}" width="{pin+1}" height="3" fill="{C_LIGHT}"/>')
        g.append(f'<rect x="{f(-hs)}" y="{f(-hs)}" width="{f(size)}" height="{f(size)}" rx="3" fill="{BG1}" stroke="{C_PALE}" stroke-width="2.4"/>')
        ins = size * .22
        g.append(f'<rect x="{f(-hs+ins)}" y="{f(-hs+ins)}" width="{f(size-2*ins)}" height="{f(size-2*ins)}" rx="2" fill="{BG2}" stroke="{C_MAIN}" stroke-width="1.4"/>')
        c2 = size * .12
        g.append(f'<path d="M{f(-c2)} 0H{f(c2)}M0 {f(-c2)}V{f(c2)}" stroke="{C_DARK}" stroke-width="1.8" stroke-linecap="round"/></g>')
        self.art.append("".join(g))

    @staticmethod
    def hexp(cx, cy, r):
        return "M" + "L".join(f"{f(cx+r*math.cos(math.radians(60*k)))} {f(cy+r*math.sin(math.radians(60*k)))}" for k in range(6)) + "Z"

    def hexes(self, cx, cy, r):
        self.art.append(
            f'<path d="{self.hexp(cx,cy,r)}" fill="none" stroke="{C_PALE}" stroke-width="1.9"/>'
            f'<path d="{self.hexp(cx,cy,r*.55)}" fill="none" stroke="{C_MAIN}" stroke-width="1.3"/>'
            f'<path d="{self.hexp(cx+r*1.8,cy+r*.1,r*.75)}" fill="{C_DARK}" stroke="{C_LIGHT}" stroke-width="1.5"/>'
            f'<path d="{self.hexp(cx+r*3.3,cy-r*.5,r*.6)}" fill="none" stroke="{C_MAIN}" stroke-width="1.5"/>')

    def dots(self, x, y, n=3, gap=6):
        self.art.append("".join(f'<circle cx="{x+k*gap}" cy="{y}" r="1.6" fill="{C_MAIN}"/>' for k in range(n)))

    def render(self, max_pulses=7):
        r = random.Random(11)
        ps = []
        for d, L in self.pulses[:max_pulses]:
            dur = r.uniform(3.8, 7)
            ps.append(pulse(d, L, dur, -r.uniform(0, dur), w=2.4))
        return f'<g opacity=".85">{"".join(self.art)}{"".join(ps)}</g>'


def crest(seed, variant=0):
    """Top-right circuit ornament shared by every widget (echoes the banner)."""
    c = Crest(seed, (452, 8, 952, 104))
    if variant == 0:
        c.chip(858, 52, 30, 0, 4, 6, 130, 9, sides="lbt", density=.95)
        c.chip(640, 36, 22, 0, 3, 5.5, 70, 7, sides="lb", density=.9)
        c.hexes(742, 78, 9)
    elif variant == 1:
        c.chip(852, 56, 32, 45, 4, 6, 120, 9, sides="tlbr", density=.95)
        c.chip(600, 40, 22, 0, 3, 5.5, 70, 7, sides="rb", density=.9)
        c.hexes(700, 80, 9)
    else:
        c.chip(862, 48, 28, 0, 4, 6, 140, 9, sides="lb", density=1)
        c.chip(700, 62, 24, 45, 3, 5.5, 80, 7, sides="tlr", density=.9)
        c.hexes(560, 30, 8)
    c.dots(470, 20, 4)
    c.dots(900, 96, 3)
    return c.render()


# ------------------------------------------------------------------ frame
def frame(title, desc, name, sub, body, seed=1, variant=0, defs_extra="", crest_on=True):
    grid = "".join(f'<circle cx="{x}" cy="{y}" r=".9"/>' for x in range(15, 960, 30) for y in range(15, 600, 30))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="600" viewBox="0 0 960 600" role="img" aria-labelledby="title desc">
<title id="title">{escape(str(title))}</title><desc id="desc">{escape(str(desc))}</desc>
<defs>
<linearGradient id="bg" x2="1" y2="1"><stop stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<linearGradient id="bd" x2="1" y2="1"><stop stop-color="#6A5A82"/><stop offset=".5" stop-color="#4B3F5E"/><stop offset="1" stop-color="#7E5BA6"/></linearGradient>
<linearGradient id="panel" x2="0" y2="1"><stop stop-color="{PANEL1}"/><stop offset="1" stop-color="{PANEL2}"/></linearGradient>
<linearGradient id="shine" x2="1"><stop stop-color="#C8AFE0" stop-opacity="0"/><stop offset=".5" stop-color="#C8AFE0" stop-opacity=".55"/><stop offset="1" stop-color="#C8AFE0" stop-opacity="0"/></linearGradient>
<radialGradient id="glow" cx="800" cy="40" r="360" gradientUnits="userSpaceOnUse"><stop stop-color="#763CAC" stop-opacity=".30"/><stop offset="1" stop-color="#763CAC" stop-opacity="0"/></radialGradient>
{defs_extra}
</defs>
<rect width="960" height="600" rx="24" fill="url(#bg)"/>
<g fill="{C_MAIN}" opacity=".09">{grid}</g>
<rect width="960" height="600" rx="24" fill="url(#glow)"/>
{crest(seed, variant) if crest_on else ""}
<rect x="1" y="1" width="958" height="598" rx="23" fill="none" stroke="url(#bd)" stroke-width="1.4"/>
{T(48, 62, name, 25, "#F7F4FA", 700)}{T(48, 89, sub, 13, "#B9A8CA")}
{body}
</svg>
'''


def panel(x, y, w, h, rx=20):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#panel)" stroke="{PANEL_STROKE}"/>'
            f'<path d="M{x+rx} {y+.8}H{x+w-rx}" stroke="url(#shine)" stroke-width="1.4"/>')


# ------------------------------------------------------------------ arcs
def pt(cx, cy, r, a):
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def arc_d(cx, cy, r, a1, a2):
    x1, y1 = pt(cx, cy, r, a1)
    x2, y2 = pt(cx, cy, r, a2)
    return f"M{f(x1)} {f(y1)}A{f(r)} {f(r)} 0 {1 if (a2-a1)%360>180 else 0} 1 {f(x2)} {f(y2)}"
