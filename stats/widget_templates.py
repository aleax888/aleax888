import datetime
import math

from .wlib import *


def orbit(cx, cy, r, dur=18, bead=True, rev=False):
    """slowly rotating dashed ring with a bead travelling around it."""
    a, b = (360, 0) if rev else (0, 360)
    s = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C_MAIN}" stroke-width="1.3" stroke-dasharray="3 9" opacity=".55">'
         f'<animateTransform attributeName="transform" type="rotate" from="{a} {cx} {cy}" to="{b} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    if bead:
        p = f"M{cx+r} {cy}A{r} {r} 0 1 1 {cx-r} {cy}A{r} {r} 0 1 1 {cx+r} {cy}"
        s += (f'<circle r="3.4" fill="#F1E9FA"><animateMotion dur="{dur*.6}s" repeatCount="indefinite" path="{p}"/></circle>')
    return s


# ====================================================================== 1. ACCOUNT
def account(stats):
    cs = [
        (176, stats["repositories"], "Repositories", "#763CAC", "#9D6BD3"),
        (480, stats["total_stars"], "Stars received", "#9D75BA", "#C7A6E2"),
        (784, stats["followers"], "Followers", "#C4A7DD", "#E9DDF5"),
    ]
    cy, R = 270, 92
    b = []
    # circuit links between the rings (flowing data)
    b.append(circuit_link([(280, cy), (312, cy), (330, cy - 18), (326, cy - 18)], C_MAIN, 1.8, 3.2, 0, ("dot", None)))
    for x1, x2, k in [(176, 480, 0), (480, 784, 1.6)]:
        xa, xb = x1 + 108, x2 - 108
        mid = (xa + xb) / 2
        pts = [(xa, cy), (mid - 22, cy), (mid - 4, cy - 18), (mid + 4, cy - 18), (mid + 22, cy), (xb, cy)]
        b.append(circuit_link(pts, C_MAIN, 1.8, 3.6, -k, ("dot", "dot")))
    b.pop(0)
    for i, (cx, num, label, c1, c2) in enumerate(cs):
        b.append(orbit(cx, cy, 108, dur=22 + i * 4, rev=bool(i % 2)))
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{R+12}" fill="#232231" stroke="#3E3350" stroke-width="1.5"/>')
        b.append(f'<linearGradient id="g{i}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{c2}"/><stop offset="1" stop-color="{c1}"/></linearGradient>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#20212E" stroke="url(#g{i})" stroke-width="6"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{R-12}" fill="none" stroke="#3B3347" stroke-width="1"/>')
        b.append(T(cx, cy + 4, num, 52, "#FFFFFF", 800, "middle"))
        b.append(T(cx, cy + 34, label, 15, "#B9A8CA", 600, "middle"))
    b.append(T(48, 580, f"Last update: {stats['updated_full']}", 11, "#81778D"))
    return frame(
        "GitHub account overview",
        f"Account totals: {stats['repositories']} public repositories, {stats['total_stars']} stars received, and {stats['followers']} followers.",
        "Account overview", "A snapshot of your public GitHub profile", "".join(b), seed=21, variant=0,
    )


# ====================================================================== 2. COMMIT HISTORY (radial fan)
def commits(stats):
    year_items = sorted(stats["commits_by_year"].items())[-6:]
    data = [(str(year)[2:], int(count)) for year, count in year_items]
    if not data:
        year_items = [(datetime.date.today().year, 0)]
        data = [(str(year_items[0][0])[2:], 0)]
    total = stats["commits_total"]
    cx, cy, rin = 480, 428, 100
    a0, a1, gap = 183.0, 357.3, 5.6
    wdt = ((a1 - a0) - gap * (len(data) - 1)) / len(data)
    peak = max(v for _, v in data)
    tone = {i: ("peak" if v == peak and peak else ("light" if i % 2 else "mid")) for i, (_, v) in enumerate(data)}
    fills = {"peak": "url(#sPeak)", "mid": "#8B69AE", "light": "#C4B0DA"}
    strokes = {"peak": "#8A4FC8", "mid": "#8B69AE", "light": "#C4B0DA"}
    defs = ('<linearGradient id="sPeak" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#693B93"/><stop offset="1" stop-color="#A66BE6"/></linearGradient>'
            '<radialGradient id="hub" cx=".5" cy=".4" r=".7"><stop stop-color="#2A2740"/><stop offset="1" stop-color="#1B1C28"/></radialGradient>')
    b = []
    # chart legend dot title (as in the reference)
    b.append(f'<circle cx="54" cy="128" r="5" fill="{C_ACC}"/>' + T(66, 133, "Commits per year", 13, "#E9E3EF", 700))
    # hub traces (circuit identity): flow out of the centre circle to both edges
    for sgn in (-1, 1):
        x0 = cx + sgn * 84
        pts = [(x0 - sgn * 2, cy + 26), (cx + sgn * 150, cy + 26), (cx + sgn * 176, cy + 52), (cx + sgn * 300, cy + 52), (cx + sgn * 322, cy + 74), (cx + sgn * 410, cy + 74)]
        b.append(circuit_link(pts, C_MAIN, 1.8, 4.2, -(1 if sgn > 0 else 2.2), ("none", "ring")))
        pts2 = [(cx + sgn * 80, cy + 50), (cx + sgn * 120, cy + 50), (cx + sgn * 142, cy + 72), (cx + sgn * 142, cy + 96)]
        b.append(circuit_link(pts2, C_DARK, 2.4, 3.5, -.8, ("none", "dot")))
    # sectors
    radial_scale = 145 / max(peak, 1)
    for i, (yr, v) in enumerate(data):
        sa1 = a0 + i * (wdt + gap)
        sa2 = sa1 + wdt
        rout = rin + max(8, radial_scale * v)
        p1i, p1o = pt(cx, cy, rin, sa1), pt(cx, cy, rout, sa1)
        p2o, p2i = pt(cx, cy, rout, sa2), pt(cx, cy, rin, sa2)
        d = (f"M{f(p1i[0])},{f(p1i[1])}L{f(p1o[0])},{f(p1o[1])}A{f(rout)},{f(rout)} 0 0 1 {f(p2o[0])},{f(p2o[1])}"
             f"L{f(p2i[0])},{f(p2i[1])}A{rin},{rin} 0 0 0 {f(p1i[0])},{f(p1i[1])}Z")
        t = tone[i]
        delay = .15 + i * .18
        tot = delay + .9
        k = delay / tot
        g = (f'<g>'
             f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" dur="{f(tot)}s" fill="freeze"/>'
             f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="scale" values=".72;.72;1" keyTimes="0;{k:.3f};1" dur="{f(tot)}s" calcMode="spline" keySplines="0 0 1 1;.2 .8 .2 1" fill="freeze"/>'
             f'<g transform="translate({-cx} {-cy})">')
        if t == "peak":
            g += f'<path d="{d}" fill="#763CAC" opacity=".35" stroke="#763CAC" stroke-width="18" stroke-linejoin="round"/>'
        g += f'<path d="{d}" fill="{fills[t]}" stroke="{strokes[t]}" stroke-width="8" stroke-linejoin="round"/>'
        # data streak inside bar (flowing)
        am = (sa1 + sa2) / 2
        s0, s1 = pt(cx, cy, rin + 14, am), pt(cx, cy, rout - 12, am)
        Ls = math.hypot(s1[0] - s0[0], s1[1] - s0[1])
        if Ls > 30:
            sd = f"M{f(s0[0])} {f(s0[1])}L{f(s1[0])} {f(s1[1])}"
            g += (f'<path d="{sd}" stroke="#FFFFFF" stroke-opacity=".0" fill="none"/>'
                  + pulse(sd, Ls, 3.2 + i * .35, -i * .6, "#FFFFFF", 2.4, 12).replace('stroke-linecap', 'opacity=".75" stroke-linecap'))
        g += '</g></g></g></g>'
        b.append(g)
        # label outside the bar
        lm = pt(cx, cy, rout + 34, (sa1 + sa2) / 2)
        col = "#CDB2EE" if t == "peak" else "#FFFFFF"
        sz = 15 if t == "peak" else 14
        b.append(f'<g>{fade_in(.5 + i * .18)}' + T(lm[0], lm[1], str(v), sz, col, 700, "middle")
                 + T(lm[0], lm[1] + 14, "'" + yr, 11, "#9D92AB", 600, "middle") + '</g>')
    # centre hub
    b.append(f'<circle cx="{cx}" cy="{cy}" r="90" fill="none" stroke="{C_MAIN}" stroke-width="1" stroke-dasharray="2 7" opacity=".5">'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="30s" repeatCount="indefinite"/></circle>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="84" fill="url(#hub)" stroke="#8A5FB6" stroke-width="2"/>')
    b.append(T(cx, cy + 4, str(total), 44, "#FFFFFF", 800, "middle"))
    b.append(T(cx, cy + 27, "total commits", 12, "#B9A8CA", 600, "middle"))
    first_year, last_year = year_items[0][0], year_items[-1][0]
    b.append(T(cx, cy + 45, f"{first_year}-{last_year}", 11, "#81778D", 400, "middle"))
    # side stat capsules
    avg = round(total / len(stats["commits_by_year"])) if stats["commits_by_year"] else 0
    best_year = (stats["best_year"]["year"], stats["best_year"]["commits"])
    current_year = int(stats["recent_window_end"][:4])
    current_count = stats["commits_by_year"].get(current_year, 0)
    previous_count = stats["commits_by_year"].get(current_year - 1, 0)
    growth = f"{(current_count / previous_count - 1) * 100:+.0f}%" if previous_count else "N/A"
    caps = [
        (48, 162, "Best year", f"{best_year[0]} - {best_year[1]}"),
        (48, 214, "Average / year", str(avg)),
        (688, 162, "This year", f"{current_year} - {current_count}"),
        (688, 214, f"vs {current_year - 1}", growth),
    ]
    for x, y, lab, val in caps:
        b.append(f'<rect x="{x}" y="{y}" width="224" height="40" rx="20" fill="url(#panel)" stroke="{PANEL_STROKE}"/>'
                 f'<circle cx="{x+20}" cy="{y+20}" r="5" fill="#9D75BA"/>'
                 + T(x + 34, y + 25, lab, 12.5, "#B9A8CA", 600) + T(x + 208, y + 25, val, 14, "#D9C2F0", 700, "end"))
    b.append(T(48, 570, f"Last update: {stats['updated_full']}", 11, "#81778D"))
    return frame(
        "GitHub commits by year",
        f"{total} total commits, with annual commit counts from {first_year} through {last_year}.",
        "Commit history", f"{stats['username']} - All-time contributions", "".join(b), seed=34, variant=1, defs_extra=defs,
    )


# ====================================================================== 3. HIGHLIGHTS
def highlights(stats):
    busiest = stats.get("busiest_day")
    rows = [
        ("Most active day", "Your weekly contribution peak", stats["most_active_weekday"], "clock"),
        (
            "Best single day",
            busiest["date_label"] if busiest else "No activity recorded",
            f"{busiest['contributions']} contributions" if busiest else "0 contributions",
            "cal",
        ),
        ("Longest streak", "Consecutive days with activity", f"{stats['longest_streak']} days", "bolt"),
    ]
    b = [panel(48, 124, 864, 426)]
    b.append(T(80, 164, "Highlights", 17, "#F7F4FA", 700))
    b.append(f'<circle cx="880" cy="159" r="4" fill="{C_ACC}"><animate attributeName="opacity" values="1;.25;1" dur="2.4s" repeatCount="indefinite"/></circle>')
    top, rh = 186, 118
    icons = {
        "clock": '<circle r="14"/><path d="M0 -7V0L6 4"/>',
        "cal": '<rect x="-12" y="-10" width="24" height="23" rx="4"/><path d="M-12 -2H12M-6 -15V-8M6 -15V-8"/>',
        "bolt": '<path d="M3 -15L-9 3H-1L-3 15L9 -3H1Z"/>',
    }
    for i, (t, s, v, ic) in enumerate(rows):
        cy = top + rh * i + rh / 2 + 4
        if i:
            y = top + rh * i + 4
            b.append(f'<path d="M80 {y}H880" stroke="#3A3148" stroke-width="1"/>')
            b.append(f'<path d="M80 {y}H880" stroke="#C8AFE0" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="70 800" stroke-dashoffset="70" opacity=".8">'
                     f'<animate attributeName="stroke-dashoffset" from="70" to="-800" dur="6.5s" begin="{-i*2.2}s" repeatCount="indefinite"/></path>')
        b.append(f'<circle cx="116" cy="{cy}" r="36" fill="{C_DARK}" fill-opacity=".2" stroke="#8059A0"/>')
        b.append(f'<circle cx="116" cy="{cy}" r="43" fill="none" stroke="{C_MAIN}" stroke-width="1.2" stroke-dasharray="3 9" opacity=".5">'
                 f'<animateTransform attributeName="transform" type="rotate" from="0 116 {cy}" to="{360 if i%2==0 else -360} 116 {cy}" dur="{20+i*5}s" repeatCount="indefinite"/></circle>')
        b.append(f'<g transform="translate(116 {cy})" fill="none" stroke="#D2B8EE" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{icons[ic]}</g>')
        b.append(T(184, cy - 4, t, 19, "#F7F4FA", 650))
        b.append(T(184, cy + 20, s, 13, "#9D92AB"))
        b.append(T(872, cy + 10, v, 28, "#D2B8EE", 800, "end"))
    b.append(T(48, 580, f"Last update: {stats['updated_full']}", 11, "#81778D"))
    return frame(
        "GitHub highlights",
        "Personal GitHub activity highlights: most active weekday, busiest contribution day, and longest contribution streak.",
        "Activity highlights", "A few milestones from across your GitHub history", "".join(b), seed=45, variant=2,
    )


# ====================================================================== 4. LANGUAGES
def languages(stats):
    cx, cy, r, sw = 300, 337, 150, 42
    palette = ["#8C62AF", "#9C77B8", "#763CAC", "#D2B8E7"]
    source_languages = stats["top_languages"] or [{"name": "No languages", "percent": 100.0}]
    langs = []
    for i, language in enumerate(source_languages):
        color = language.get("color") or palette[i % len(palette)]
        langs.append((language["name"], float(language["percent"]), color, color))
    top_name, top_percent = langs[0][0], langs[0][1]
    defs = ""
    b = []
    b.append(orbit(cx, cy, 186, dur=40, bead=True))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#393344" stroke-width="{sw}"/>')
    cap = math.degrees((sw / 2) / r)
    gap = 5.0
    a = -90.0
    idx = 0
    for name, pct, fill, _ in langs:
        span = pct * 3.6
        s1, s2 = a + gap / 2 + cap, a + span - gap / 2 - cap
        d = arc_d(cx, cy, r, s1, s2)
        L = math.radians(s2 - s1) * r
        dl = .2 + idx * .35
        b.append(f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{sw}" stroke-linecap="round" '
                 f'stroke-dasharray="{f(L+2)} {f(L+2)}">{reveal(L+2, dl, .9)}</path>')
        a += span
        idx += 1
    # flowing highlight along the C++ arc
    if top_percent > 0:
        d = arc_d(cx, cy, r, -90 + 2.5 + cap, -90 + top_percent * 3.6 - 2.5 - cap)
        L = math.radians(max(1, top_percent * 3.6 - 5 - 2 * cap)) * r
        b.append(pulse(d, L, 5.5, 1.5, "#FFFFFF", 5, 14).replace('stroke-linecap', 'opacity=".55" stroke-linecap'))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="111" fill="#20212E" stroke="#3B3347"/>')
    b.append(T(cx, 324, top_name, 31, "#FFFFFF", 700, "middle") + T(cx, 354, f"{top_percent:.1f}%", 18, "#B9A8CA", 400, "middle")
             + T(cx, 380, "TOP LANGUAGE", 11, "#81778D", 400, "middle", 1))
    # legend title with dot (as in the reference)
    b.append(f'<circle cx="578" cy="162" r="5" fill="{C_ACC}"/>' + T(590, 167, "Most used languages", 13, "#E9E3EF", 700))
    y0 = 226
    for i, (name, pct, fill, dot) in enumerate(langs):
        y = y0 + i * 80
        wfill = 276 * pct / 100 * (1 if False else 1)
        wfill = 276 * pct / 100
        barfill = dot
        b.append(f'<circle cx="584" cy="{y}" r="8" fill="{dot}"/>' + T(610, y + 6, name, 17, "#F1ECF5", 600)
                 + T(886, y + 6, f"{pct}%", 18, "#FFFFFF", 700, "end"))
        b.append(f'<rect x="610" y="{y+23}" width="276" height="6" rx="3" fill="#383345"/>')
        b.append(f'<rect x="610" y="{y+23}" width="{f(wfill)}" height="6" rx="3" fill="{barfill}">'
                 f'<animate attributeName="width" values="0;0;{f(wfill)}" keyTimes="0;.2;1" dur="{1.2+i*.2}s" fill="freeze"/></rect>')
        b.append(f'<circle cx="610" cy="{y+26}" r="3" fill="#F1E9FA" opacity="0"><animate attributeName="cx" values="610;{f(610+wfill)}" dur="{3.4+i*.5}s" begin="{-i*.8}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.8;1" dur="{3.4+i*.5}s" begin="{-i*.8}s" repeatCount="indefinite"/></circle>')
    b.append(T(48, 566, f"Last update: {stats['updated_full']}", 11, "#81778D"))
    language_summary = ", ".join(f"{name} {percent:.1f} percent" for name, percent, _, _ in langs)
    return frame(
        "Most used programming languages",
        f"Language breakdown: {language_summary}.",
        "Languages", "Most used languages across public repositories", "".join(b), seed=52, variant=0, defs_extra=defs,
    )


# ====================================================================== 5. RECENT COMMITS (line / area chart)
def recent(stats):
    daily = [int(entry["count"]) for entry in stats["recent_daily_commits"]]
    end = datetime.date.fromisoformat(stats["recent_window_end"])
    if not daily:
        daily = [0] * 30
    if len(daily) != 30:
        daily = ([0] * max(0, 30 - len(daily)) + daily)[-30:]

    n = len(daily)
    days = [end - datetime.timedelta(days=n - 1 - i) for i in range(n)]
    total = sum(daily)
    active = sum(1 for value in daily if value)
    peak = max(daily)
    peak_index = daily.index(peak)
    ymax = max(5, int(math.ceil(peak / 5.0) * 5))
    x0, x1, yb, yt = 108, 872, 492, 308
    sx = (x1 - x0) / (n - 1)
    X = lambda i: x0 + i * sx
    Y = lambda value: yb - (yb - yt) * value / ymax
    points = [(X(i), Y(value)) for i, value in enumerate(daily)]
    length = poly_len(points)
    line = poly_d(points)
    area = line + f"L{f(x1)} {yb}L{f(x0)} {yb}Z"
    defs = (
        '<linearGradient id="area" x2="0" y2="1"><stop stop-color="#8A4FC8" stop-opacity=".55"/><stop offset="1" stop-color="#763CAC" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0"><stop stop-color="#8A4FC8"/><stop offset=".5" stop-color="#C8AFE0"/><stop offset="1" stop-color="#E6D6F5"/></linearGradient>'
    )
    tiles = [
        (48, "Commits - 30 days", str(total), "doc"),
        (344, "Active days", f"{active} / {n}", "cal"),
        (640, "Best day", f"{peak} commits", "bolt"),
    ]
    icons = {
        "doc": '<rect x="-7" y="-9" width="14" height="18" rx="3"/><path d="M-3 -3H3M-3 1H3M-3 5H1"/>',
        "cal": '<rect x="-8" y="-7" width="16" height="15" rx="3"/><path d="M-8 -2H8M-4 -10V-5M4 -10V-5"/>',
        "bolt": '<path d="M2 -10L-6 2H-1L-2 10L6 -2H1Z"/>',
    }
    body = []
    for x, label, value, icon in tiles:
        body.append(panel(x, 112, 272, 84, 16))
        body.append(f'<g transform="translate({x+30} 142)" fill="none" stroke="#D2B8EE" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{icons[icon]}</g>')
        body.append(T(x + 52, 147, label, 13, "#B9A8CA", 500))
        body.append(T(x + 24, 182, value, 30, "#FFFFFF", 800))

    body.append(panel(48, 216, 864, 336))
    body.append(T(78, 252, "Daily commits", 17, "#F7F4FA", 700))
    first_day, last_day = days[0], days[-1]
    date_range = f"{first_day.strftime('%b')} {first_day.day} to {last_day.strftime('%b')} {last_day.day}"
    body.append(T(882, 252, date_range, 12.5, "#9D92AB", 500, "end"))
    step = max(1, ymax // 2) if ymax % 2 == 0 else ymax
    for value in range(0, ymax + 1, step):
        y = Y(value)
        if value == 0:
            body.append(f'<path d="M{x0-16} {f(y)}H{x1+16}" stroke="#4E4260"/>')
        else:
            body.append(f'<path d="M{x0-16} {f(y)}H{x1+16}" stroke="#3A3148" stroke-dasharray="4 8"/>')
        body.append(T(x0 - 26, y + 4, str(value), 11.5, "#8E849A", 400, "end"))

    body.append(f'<path d="{area}" fill="url(#area)" opacity="1">{fade_in(.9, 1.0)}</path>')
    body.append(f'<path d="{line}" fill="none" stroke="#763CAC" stroke-opacity=".28" stroke-width="12" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{f(length)} {f(length)}">{reveal(length, 0, 1.6)}</path>')
    body.append(f'<path d="{line}" fill="none" stroke="url(#ln)" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{f(length)} {f(length)}">{reveal(length, 0, 1.6)}</path>')
    body.append(pulse(line, length, 6.5, 1.8, "#FFFFFF", 4, 28).replace('stroke-linecap', 'opacity=".9" stroke-linecap'))

    peak_x, peak_y = points[peak_index]
    body.append(f'<path d="M{f(peak_x)} {f(peak_y)}V{yb}" stroke="{C_MAIN}" stroke-dasharray="3 5" opacity=".7"/>')
    for i, (x, y) in enumerate(points):
        if i not in (peak_index, n - 1) and daily[i]:
            body.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="3" fill="{BG1}" stroke="#D9C8EE" stroke-width="1.5"/>')
    body.append(f'<circle cx="{f(peak_x)}" cy="{f(peak_y)}" r="11" fill="#763CAC" opacity=".4"><animate attributeName="r" values="9;15;9" dur="2.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".45;.1;.45" dur="2.6s" repeatCount="indefinite"/></circle>')
    body.append(f'<circle cx="{f(peak_x)}" cy="{f(peak_y)}" r="6" fill="{BG1}" stroke="#F1E9FA" stroke-width="2.6"/>')
    last_x, last_y = points[-1]
    body.append(f'<circle cx="{f(last_x)}" cy="{f(last_y)}" r="5" fill="{BG1}" stroke="#F1E9FA" stroke-width="2.2"/>')
    body.append(T(last_x, last_y - 12, str(daily[-1]), 12.5, "#B9A8CA", 500, "middle"))
    tooltip_width = 56
    body.append(f'<g>{fade_in(1.4)}<rect x="{f(peak_x-tooltip_width/2)}" y="{f(peak_y-50)}" width="{tooltip_width}" height="28" rx="10" fill="#C8AFE0"/>')
    body.append(f'<path d="M{f(peak_x-6)} {f(peak_y-23)}L{f(peak_x)} {f(peak_y-16)}L{f(peak_x+6)} {f(peak_y-23)}Z" fill="#C8AFE0"/>')
    body.append(T(peak_x, peak_y - 31, str(peak), 15, "#1E202C", 800, "middle") + "</g>")

    label_indices = sorted(set(list(range(0, n, 5)) + [n - 1]))
    for i in label_indices:
        if n - 1 - i < 3 and i != n - 1:
            continue
        day = days[i]
        body.append(T(X(i), yb + 26, f"{day.strftime('%b')} {day.day}", 11.5, "#8E849A", 400, "middle"))
    body.append(T(48, 580, f"Last update: {stats['updated_full']}", 11, "#81778D"))
    return frame(
        "Recent GitHub commits",
        f"Rolling 30-day commit activity: {total} commits across {active} active days.",
        "Recent activity", "A rolling window: the 30 days before each update", "".join(body), seed=63, variant=1, defs_extra=defs,
    )
