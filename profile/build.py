#!/usr/bin/env python3
"""Builds the profile README and its animated SVGs in my line style.
The avatar is profile/avatar.gif (my own profile picture GIF) when present.

Reads profile/config.json (what to show) and profile/data.json (cached numbers),
refreshes the numbers from the GitHub API when a token is set (GH_TOKEN or GITHUB_TOKEN),
then writes assets/pole/*-dark.svg and *-light.svg plus README.md.
Python standard library only.
"""
import base64, json, math, os, sys, urllib.request, urllib.error
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, 'profile')
OUT = os.path.join(ROOT, 'assets', 'pole')
CFG = json.load(open(os.path.join(HERE, 'config.json')))
DATA_PATH = os.path.join(HERE, 'data.json')
DATA = json.load(open(DATA_PATH))

FONT = "'Google Sans Flex','Google Sans','Product Sans',system-ui,-apple-system,'Segoe UI',Roboto,Ubuntu,sans-serif"
W = 840                                   # README column width the SVGs are drawn for
THEMES = {
    'dark':  dict(fg='#ffffff', text='#bdbdbd', muted='#9a9a9a', line='rgba(255,255,255,.28)', soft='rgba(255,255,255,.45)', on='#000000'),
    'light': dict(fg='#1f2328', text='#4b5159', muted='#6b737c', line='rgba(31,35,40,.28)', soft='rgba(31,35,40,.45)', on='#ffffff'),
}

# ------------------------------------------------------------------ live numbers
def fetch():
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:
        print('no token: using cached numbers in profile/data.json')
        return
    login = CFG['login']
    def get(path, body=None):
        req = urllib.request.Request('https://api.github.com/' + path,
                                     data=json.dumps(body).encode() if body else None,
                                     headers={'Authorization': 'Bearer ' + token,
                                              'Accept': 'application/vnd.github+json',
                                              'User-Agent': 'profile-builder'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    def keep(fn, what):
        try:
            fn()
        except (urllib.error.URLError, KeyError, TypeError, ValueError) as e:
            print(f'could not refresh {what}: {e}; keeping the cached value')
    def user():
        u = get(f'users/{login}')
        DATA['repos'], DATA['followers'] = u['public_repos'], u['followers']
    def stars():
        total, page = 0, 1
        while True:
            rs = get(f'users/{login}/repos?type=owner&per_page=100&page={page}')
            total += sum(r['stargazers_count'] for r in rs if not r['fork'])
            if len(rs) < 100:
                break
            page += 1
        DATA['stars'] = total
    def contributions():
        q = {'query': 'query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions}}}}',
             'variables': {'l': login}}
        DATA['contributions'] = get('graphql', q)['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions']
    keep(user, 'repos and followers'); keep(stars, 'stars'); keep(contributions, 'contributions')
    for col in CFG['columns']:
        for it in col['items']:
            if it.get('repo'):
                def one(r=it['repo']):
                    DATA['repo_stars'][r] = get(f'repos/{r}')['stargazers_count']
                keep(one, it['repo'])
    with open(DATA_PATH, 'w') as f:
        json.dump(DATA, f, indent=2)
        f.write('\n')

# ------------------------------------------------------------------ shapes
# My ambigram (from DiM-profile.svg): white line, round caps, the same upside down.
D_PATH = ("M103.26,219.95C104.67,236.69 106.33,253.40 107.50,270.16C108.66,286.92 109.13,303.35 110.24,320.51C111.35,337.68 112.73,355.29 114.15,373.15"
          "C115.58,391.01 117.48,409.46 118.79,427.66C120.10,445.87 120.98,464.59 122.02,482.38C123.07,500.17 124.00,518.37 125.04,534.39C126.08,550.41 126.95,565.95 128.28,578.51"
          "C129.61,591.06 129.48,602.84 133.03,609.73C136.57,616.62 142.18,620.17 149.54,619.83C156.91,619.50 166.98,612.54 177.24,607.73C187.50,602.92 199.36,594.39 211.11,590.99"
          "C222.86,587.59 235.55,585.56 247.72,587.32C259.89,589.07 272.31,596.67 284.14,601.52C295.97,606.37 308.36,613.66 318.70,616.41C329.04,619.16 339.02,622.05 346.18,618.00"
          "C353.34,613.95 357.21,603.36 361.65,592.11C366.08,580.86 369.45,565.88 372.81,550.48C376.17,535.09 379.17,517.54 381.79,499.75C384.41,481.96 386.95,462.56 388.54,443.74"
          "C390.13,424.91 390.82,405.80 391.30,386.80C391.79,367.81 392.05,348.59 391.45,329.75C390.84,310.92 389.70,291.85 387.67,273.79C385.63,255.74 383.19,237.97 379.26,221.42"
          "C375.33,204.86 370.73,188.62 364.10,174.44C357.47,160.25 348.94,147.30 339.50,136.32C330.05,125.34 319.14,116.14 307.45,108.54C295.76,100.94 282.73,94.69 269.37,90.74"
          "C256.00,86.79 241.58,84.69 227.28,84.82C212.98,84.96 198.14,87.39 183.57,91.55C169.00,95.70 154.08,102.11 139.85,109.73C125.61,117.35 111.93,126.99 98.17,137.25"
          "C84.41,147.52 70.91,159.98 57.28,171.34")
I_PATH = ("M436.66,166.82C444.64,168.44 454.45,168.09 460.61,171.68C466.77,175.27 470.99,181.02 473.63,188.34C476.26,195.65 475.93,205.71 476.43,215.55"
          "C476.93,225.40 476.63,236.73 476.62,247.40C476.62,258.06 476.39,269.41 476.39,279.54C476.39,289.67 476.36,299.14 476.65,308.18C476.94,317.23 477.68,325.57 478.12,333.79"
          "C478.56,342.01 478.90,349.60 479.28,357.50C479.67,365.40 480.01,372.99 480.45,381.21C480.89,389.43 481.63,397.77 481.92,406.82C482.21,415.86 482.18,425.33 482.18,435.46"
          "C482.18,445.59 481.95,456.94 481.95,467.60C481.94,478.27 481.64,489.60 482.14,499.45C482.64,509.29 482.30,519.35 484.94,526.66C487.58,533.98 491.80,539.73 497.96,543.32"
          "C504.12,546.91 513.93,546.56 521.91,548.18")
CX, CY, VB = 479.28, 357.50, 1203.72

def _beziers(d):
    """Cubic segments of a path made of one M and C commands (all the mark's strokes are)."""
    nums = [float(v) for v in d.replace('M', ' ').replace('C', ' ').replace(',', ' ').split()]
    pts = list(zip(nums[0::2], nums[1::2]))
    return pts[0], [pts[i:i + 3] for i in range(1, len(pts), 3)]

def _length(d):
    p0, segs = _beziers(d); total = 0
    for a, b, c in segs:
        prev = p0
        for i in range(1, 41):
            t = i / 40; u = 1 - t
            q = (u**3 * p0[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t**3 * c[0],
                 u**3 * p0[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t**3 * c[1])
            total += math.dist(prev, q); prev = q
        p0 = c
    return total

# The i, split at its middle node so each half can grow from its own end toward the centre
_MID = I_PATH.index('C479.67,365.40')          # the segment before this ends on the centre point 479.28,357.50
I_TOP = I_PATH[:_MID]
I_BOT = 'M479.28,357.50' + I_PATH[_MID:]

# Timeline of the final DiM-profile.gif (5.08 s loop): hold, springy half turn, pause, erase in the pen's
# direction (strokes together, then the dots shrink), a blank beat, draw-on (strokes together, then the dots pop in), hold.
LOOP = 5.08
SPIN0, SPIN_T = 0.5, 1.2
ERASE0, ERASE1, DOTS_OUT = 1.8, 2.5, 2.7
DRAW0, DRAW1, DOTS_IN = 3.03, 4.53, 4.83

def _spin_values():
    """Damped spring (damping ratio 0.6): crosses 180 at about 0.44 s, swings about 17 degrees past, settles by 1.2 s."""
    z, wn = 0.6, 6.29; wd = wn * math.sqrt(1 - z * z)
    times, vals = [0, SPIN0], [0, 0]
    for i in range(1, 31):
        t = SPIN_T * i / 30
        err = math.exp(-z * wn * t) * (math.cos(wd * t) + z / math.sqrt(1 - z * z) * math.sin(wd * t))
        w = min(1, max(0, (SPIN_T - t) / 0.3)); w = w * w * (3 - 2 * w)      # fade the last bit of error out so it lands exactly
        times.append(SPIN0 + t); vals.append(180 * (1 - err * (w if t > SPIN_T - 0.3 else 1)))
    times.append(LOOP); vals.append(180)
    return times, vals

def _kt(times):
    return ';'.join(f'{t / LOOP:.4f}' for t in times)

def _stroke_anim(L, from_end):
    """Dash offsets on a 1-on-2-off pattern (in path lengths) so erase and redraw both run in the pen's direction
    and the offset only ever moves one way, so the loop never flashes. from_end: the pen starts at the path's end."""
    sg = 1 if from_end else -1
    vals = [0, 0, 1.05, 1.95, 3, 3]
    times = [0, ERASE0, ERASE1, DRAW0, DRAW1, LOOP]
    v = ';'.join(f'{sg * x * L:.1f}' for x in vals)
    return (f' stroke-dasharray="{L:.1f} {2 * L:.1f}" stroke-dashoffset="0">'
            f'<animate attributeName="stroke-dashoffset" values="{v}" keyTimes="{_kt(times)}" dur="{LOOP}s" repeatCount="indefinite" '
            f'calcMode="spline" keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1"/>'
            # belt and braces: also hide the stroke while it is fully erased, so no renderer leaves a round-cap speck
            f'<animate attributeName="stroke-opacity" values="1;1;0;0;1;1" keyTimes="{_kt([0, ERASE1 + .02, ERASE1 + .03, DRAW0 - .03, DRAW0 - .02, LOOP])}" '
            f'dur="{LOOP}s" repeatCount="indefinite"/>')

def _dot_anim(r=21.15):
    times = [0, ERASE1, DOTS_OUT, DOTS_IN - 0.3, DOTS_IN - 0.1, DOTS_IN, LOOP]
    vals = [r, r, 0, 0, r * 1.15, r, r]
    return (f'<animate attributeName="r" values="{";".join(f"{x:.2f}" for x in vals)}" keyTimes="{_kt(times)}" dur="{LOOP}s" '
            f'repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.4 0 1 1;0 0 1 1;.2 0 0 1;.4 0 .2 1;0 0 1 1"/>')

def mark(cx, cy, size, col='#fff'):
    """My profile picture as in the final DiM-profile.gif: hold, springy half turn, erase, redraw."""
    s = size / VB
    LD, LT, LB = _length(D_PATH), _length(I_TOP), _length(I_BOT)
    d_stroke = f'<path d="{D_PATH}"' + _stroke_anim(LD, True) + '</path>'
    strokes = (d_stroke + f'<g transform="rotate(180 {CX} {CY})">{d_stroke}</g>'
               + f'<path d="{I_TOP}"' + _stroke_anim(LT, False) + '</path>'
               + f'<path d="{I_BOT}"' + _stroke_anim(LB, True) + '</path>')
    dot = f'<circle cx="472.45" cy="88.50" r="21.15" fill="{col}" stroke="none">{_dot_anim()}</circle>'
    g = (f'<g fill="none" stroke="{col}" stroke-width="42.3" stroke-linecap="round" stroke-linejoin="round">'
         f'{strokes}{dot}<g transform="rotate(180 {CX} {CY})">{dot}</g></g>')
    times, vals = _spin_values()
    spin = (f'<animateTransform attributeName="transform" type="rotate" dur="{LOOP}s" repeatCount="indefinite" '
            f'keyTimes="{_kt(times)}" values="{";".join(f"{v:.2f} {CX} {CY}" for v in vals)}"/>')
    return f'<g transform="translate({cx - CX * s:.2f} {cy - CY * s:.2f}) scale({s:.5f})"><g>{spin}{g}</g></g>'

# Material 3 Expressive style shapes, drawn as polar curves
SHAPES = {'cookie4': (4, .09, 1), 'cookie12': (12, .04, 1), 'sunny': (8, .09, .6), 'clover4': (4, .22, 1), 'circle': (1, 0, 1)}

def blob(cx, cy, R, name, steps=48, nd=1):
    n, k, sharp = SHAPES[name]
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c = math.cos(n * t)
        c = math.copysign(abs(c) ** sharp, c)
        r = R * (1 + k * c)
        pts.append(f'{cx + r * math.cos(t):.{nd}f},{cy + r * math.sin(t):.{nd}f}')
    return 'M' + ' '.join(pts) + 'Z'

def svg(w, h, body, label=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<style>text{{font-family:{FONT}}}</style>{body}</svg>\n')

# ------------------------------------------------------------------ pieces
def header(t):
    """Pole banner aligned like a Discord profile, from the spacing template (680x240 space)."""
    k = W / 680
    H = round(240 * k, 1)
    AX, AY, AR, AI = 92.6 * k, 240 * k, 76.2 * k, 70 * k
    radii = [round(r * k, 1) for r in [112, 146, 184, 226, 272, 322, 376, 434, 496, 562, 632, 708, 790]]
    rings = ''.join(f'<circle cx="{AX:.1f}" cy="{AY:.1f}" r="{r}" fill="none" stroke="#fff" stroke-width="1.3" opacity=".32"/>' for r in radii)
    sky = ''
    for i, r in enumerate(radii):                       # star trails in opposite pairs, turning 180 degrees every 14 s
        phi = math.radians(190 + (i * 47.3) % 160); tr = (22 + 10 * (i % 2)) / r; sr = 2.3 + .6 * (i % 3)
        for p in (phi, phi + math.pi):
            x, y = AX + r * math.cos(p), AY + r * math.sin(p)
            x0, y0 = AX + r * math.cos(p - tr), AY + r * math.sin(p - tr)
            sky += (f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x:.1f},{y:.1f}" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" opacity=".75"/>'
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{sr:.1f}" fill="#fff"/>')
    sky = f'<g>{sky}<animateTransform attributeName="transform" type="rotate" from="0 {AX:.1f} {AY:.1f}" to="180 {AX:.1f} {AY:.1f}" dur="14s" repeatCount="indefinite"/></g>'
    bright = f'<circle cx="{AX:.1f}" cy="{AY:.1f}" r="{87 * k:.1f}" fill="none" stroke="#fff" stroke-width="{2.6 * k:.2f}"/>'
    shape_d = f'M0,{H} V32 A32,32 0 0 1 32,0 H{W - 32} A32,32 0 0 1 {W},32 V{H} Z'
    HH = round(424 * k)
    defs = (f'<defs><clipPath id="banner"><path d="{shape_d}"/></clipPath>'
            # the avatar's outer ring is cut out of the banner, so the page shows through like on Discord
            f'<mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{HH}"><rect width="{W}" height="{HH}" fill="#fff"/>'
            f'<circle cx="{AX:.1f}" cy="{AY:.1f}" r="{AR:.1f}" fill="#000"/></mask></defs>')
    banner = (f'<g mask="url(#cut)"><path d="{shape_d}" fill="#000" stroke="{t["line"]}" stroke-width="1.3"/>'
              f'<g clip-path="url(#banner)">{rings}{sky}{bright}</g></g>')
    gif = os.path.join(HERE, 'avatar.gif')
    if os.path.exists(gif):
        # the real profile picture GIF, cropped to a circle the way Discord shows it
        data = base64.b64encode(open(gif, 'rb').read()).decode()
        defs = defs.replace('</defs>', f'<clipPath id="avatar"><circle cx="{AX:.1f}" cy="{AY:.1f}" r="{AI:.1f}"/></clipPath></defs>')
        pic = (f'<image href="data:image/gif;base64,{data}" x="{AX - AI:.1f}" y="{AY - AI:.1f}" width="{2 * AI:.1f}" height="{2 * AI:.1f}" '
               f'clip-path="url(#avatar)" preserveAspectRatio="xMidYMid slice"/>')
    else:
        pic = mark(AX, AY, 2 * AI)              # drawn fallback when no GIF is in profile/
    av = (f'<circle cx="{AX:.1f}" cy="{AY:.1f}" r="{AI:.1f}" fill="#000"/>' + pic +
          f'<circle cx="{AX:.1f}" cy="{AY:.1f}" r="{AI:.1f}" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="1.3"/>')
    txt = (f'<text x="{27 * k:.1f}" y="{380 * k:.1f}" font-size="{44 * k:.1f}" font-weight="700" fill="{t["fg"]}">{escape(CFG["name"])}</text>'
           f'<text x="{27 * k:.1f}" y="{412 * k:.1f}" font-size="19" fill="{t["text"]}">{escape(CFG["tagline"])}</text>')
    return svg(W, HH, defs + banner + av + txt, f'{CFG["name"]}: {CFG["tagline"]}')

def divider(t):
    """A ripple runs left to right; each dot swells and morphs Circle, Cookie, Sunny and back."""
    seq = [blob(0, 0, 10, n) for n in ('circle', 'cookie12', 'sunny', 'cookie12', 'circle')]
    dv = ';'.join(seq); N = 42; T = 3.2; ks = ';'.join(['.2 0 0 1'] * 4); dots = ''
    for i in range(N):
        b = -(N - i) * 0.11
        dots += (f'<g transform="translate({10 + i * 20} 14)"><path d="{seq[0]}" fill="{t["fg"]}" transform="scale(.2)" opacity=".25">'
                 f'<animate attributeName="d" values="{dv}" dur="{T}s" begin="{b:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines="{ks}"/>'
                 f'<animateTransform attributeName="transform" type="scale" values=".2;.4;.65;.4;.2" dur="{T}s" begin="{b:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines="{ks}"/>'
                 f'<animate attributeName="opacity" values=".25;.6;1;.6;.25" dur="{T}s" begin="{b:.2f}s" repeatCount="indefinite"/></path></g>')
    return svg(W, 28, dots)

CW = 412                                  # one column of the Build / Design lists

def col_head(t, title, glyph):
    g = f'<path d="{blob(11, 20, 8.5, glyph, steps=96)}" fill="none" stroke="{t["fg"]}" stroke-width="1.8" stroke-linejoin="round"/>'
    return svg(CW, 34, g + f'<text x="32" y="28" font-size="22" font-weight="500" fill="{t["fg"]}">{escape(title)}</text>', title)

def row(t, item, pos, n, stars):
    """One list row, its own rounded container (M3 Expressive segmented list: big outer corners, small inner ones)."""
    h = 58; big, small = 24, 6
    top = big if pos == 0 else small
    bot = big if pos == n - 1 else small
    x0, y0, x1, y1 = .65, .65, CW - .65, h - .65
    d = (f'M{x0 + top},{y0} H{x1 - top} A{top},{top} 0 0 1 {x1},{y0 + top} V{y1 - bot} A{bot},{bot} 0 0 1 {x1 - bot},{y1} '
         f'H{x0 + bot} A{bot},{bot} 0 0 1 {x0},{y1 - bot} V{y0 + top} A{top},{top} 0 0 1 {x0 + top},{y0} Z')
    body = (f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="1.3"/>'
            f'<text x="22" y="35" font-size="17"><tspan font-weight="600" fill="{t["fg"]}">{escape(item["name"])}</tspan>'
            f'<tspan fill="{t["text"]}"> {escape(item["blurb"])}</tspan></text>')
    s = DATA['repo_stars'].get(item.get('repo', ''))
    if stars and s is not None:
        body += f'<text x="{CW - 22}" y="35" font-size="14" text-anchor="end" fill="{t["muted"]}">{s:,} ★</text>'
    return svg(CW, h, body, f'{item["name"]}, {item["blurb"]}')

def stats(t):
    """Material 3 wavy progress bars: wavy part with round caps easing flat at both ends, gap, track, stop dot."""
    items = [(DATA['stars'], 'stars'), (DATA['contributions'], 'contributions'), (DATA['repos'], 'repos'), (DATA['followers'], 'followers')]
    F, T, ox, oy = 16, 1.6, 30, 28
    body = f'<rect x=".65" y=".65" width="{W - 1.3}" height="{142 - 1.3}" rx="32" fill="none" stroke="{t["line"]}" stroke-width="1.3"/>'
    for i, (v, label) in enumerate(items):
        x = ox + i * 195; x0, x1 = x + 2, x + 118; y = oy + 70
        def frame(ph):
            pts = []
            for j in range(0, int(x1 - x0) + 1, 2):
                u = j / (x1 - x0); amp = 4 * min(1, u * 6, (1 - u) * 6)
                pts.append(f'{x0 + j},{y + amp * math.sin(j / 7 + ph):.1f}')
            return 'M' + ' '.join(pts)
        frames = [frame(2 * math.pi * j / F) for j in range(F + 1)]   # phase grows, so the wave travels right to left
        body += (f'<text x="{x}" y="{oy + 34}" font-size="30" font-weight="600" fill="{t["fg"]}">{v:,}</text>'
                 f'<text x="{x}" y="{oy + 54}" font-size="13" fill="{t["muted"]}">{label}</text>'
                 f'<path d="{frames[0]}" fill="none" stroke="{t["fg"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">'
                 f'<animate attributeName="d" values="{";".join(frames)}" dur="{T}s" repeatCount="indefinite"/></path>'
                 f'<line x1="{x1 + 14}" y1="{y}" x2="{x + 168}" y2="{y}" stroke="{t["fg"]}" stroke-width="4" stroke-linecap="round" opacity=".22"/>'
                 f'<circle cx="{x + 168}" cy="{y}" r="2.2" fill="{t["fg"]}"/>')
    label = ', '.join(f'{v:,} {l}' for v, l in items)
    return svg(W, 142, body, label)

def text_w(s, size):
    """Rough width of a label, for sizing pills without a font on hand."""
    wide = sum(1 for ch in s if ch in 'mwMW@')
    narrow = sum(1 for ch in s if ch in 'ilj.,:;|!I\'1 ')
    return size * (0.56 * (len(s) - wide - narrow) + 0.85 * wide + 0.3 * narrow)

def pill(t, x, y, label, filled=False, size=15):
    w = text_w(label, size) + 34; h = 36
    fill = t['fg'] if filled else 'none'
    stroke = t['fg'] if filled else t['soft']
    col = t['on'] if filled else t['fg']
    return (f'<rect x="{x + .65:.1f}" y="{y + .65}" width="{w - 1.3:.1f}" height="{h - 1.3}" rx="{(h - 1.3) / 2}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
            f'<text x="{x + w / 2:.1f}" y="{y + 23}" font-size="{size}" text-anchor="middle" fill="{col}">{escape(label)}</text>'), w

def stack(t):
    gap = 8; parts = []; total = 0
    for s in CFG['stack']:
        p, w = pill(t, 0, 0, s); parts.append((s, w)); total += w
    total += gap * (len(parts) - 1)
    x = (W - total) / 2; body = ''
    for s, w in parts:
        body += pill(t, x, 2, s)[0]; x += w + gap
    return svg(W, 40, body, 'Stack: ' + ', '.join(CFG['stack']))

def button(t, b):
    _, w = pill(t, 0, 0, b['label'], b['filled'])
    w = math.ceil(w)
    return svg(w, 40, pill(t, 0, 2, b['label'], b['filled'])[0], b['label']), w

# ------------------------------------------------------------------ README
def slug(s):
    return ''.join(ch.lower() if ch.isalnum() else '-' for ch in s).strip('-')

def write_pair(name, make):
    for th, t in THEMES.items():
        with open(os.path.join(OUT, f'{name}-{th}.svg'), 'w') as f:
            f.write(make(t))

def pic(name, alt, width):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/pole/{name}-dark.svg">'
            f'<img src="assets/pole/{name}-light.svg" width="{width}" alt="{escape(alt, {chr(34): "&quot;"})}"></picture>')

def link(url, inner):
    return f'<a href="{escape(url, {chr(34): "&quot;"})}">{inner}</a>' if url else inner

def main():
    if '--offline' not in sys.argv:
        fetch()
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.svg'):
            os.remove(os.path.join(OUT, f))
    md = ['<!-- Built by profile/build.py from profile/config.json. Edit those, not this file. -->', '<div align="center">', '']
    write_pair('header', header)
    md += [pic('header', f'{CFG["name"]}: {CFG["tagline"]}', '100%'), '']
    write_pair('divider', divider)
    md += [pic('divider', '', '100%'), '']

    cols = CFG['columns']
    heads = []
    for c in cols:
        write_pair(f'head-{slug(c["title"])}', lambda t, c=c: col_head(t, c['title'], c['glyph']))
        heads.append(pic(f'head-{slug(c["title"])}', c['title'], '49%'))
    lines = ['&nbsp;'.join(heads)]
    n = max(len(c['items']) for c in cols)
    for i in range(n):
        cells = []
        for c in cols:
            if i >= len(c['items']):
                continue
            it = c['items'][i]
            name = f'row-{slug(c["title"])}-{slug(it["name"])}'
            write_pair(name, lambda t, it=it, c=c: row(t, it, i, len(c['items']), c.get('stars', False)))
            url = it.get('url') or (f'https://github.com/{it["repo"]}' if it.get('repo') else '')
            cells.append(link(url, pic(name, f'{it["name"]}, {it["blurb"]}', '49%')))
        lines.append('&nbsp;'.join(cells))
    md += ['<br>\n'.join(lines), '']

    write_pair('stats', stats)
    md += [pic('stats', 'GitHub numbers', '100%'), '']
    write_pair('stack', stack)
    md += [pic('stack', 'Stack: ' + ', '.join(CFG['stack']), '100%'), '']
    md += [pic('divider', '', '100%'), '', '</div>', '', '<p align="right">']
    btns = []
    for b in CFG['buttons']:
        name = f'button-{slug(b["label"])}'
        widths = {}
        for th, t in THEMES.items():
            s, w = button(t, b); widths[th] = w
            with open(os.path.join(OUT, f'{name}-{th}.svg'), 'w') as f:
                f.write(s)
        btns.append(link(b['url'], pic(name, b['label'], widths['dark'])))
    md += ['&nbsp;'.join(btns), '</p>', '']
    with open(os.path.join(ROOT, 'README.md'), 'w') as f:
        f.write('\n'.join(md))
    print('built', len(os.listdir(OUT)), 'images')

if __name__ == '__main__':
    main()
