#!/usr/bin/env python3
"""絵を描く部品集と、図の型 illust（2026-12-10）。

佐藤さんの決定：「箱と矢印だけ、左右の箱の比較だけの図は禁止。図解はちゃんと絵を描く。アイコンも多用する」。
動画の図は、この型で「場面の絵」を描く。人（表情としぐさ）・衛星・地球・空・海と船・街・畑・建物・お金・書類などの部品を、
台本の中身に合わせて置き、吹き出しと短い札で要点を書く。

figures/<id>.yaml の書き方：
  - id: optical-vs-sar
    type: illust
    alt: 図を文で説明（必須）
    between: VS                    # 2枚のあいだの丸（省略可）
    note: 出典：…                   # 数字を描いた図は必ず
    panels:                        # 1〜4枚。3枚はコマ割り（左から順に読む）、4枚は 2×2（cols で列の数。nobadge: true で番号を消す）
      - bg: day                    # 空：day / dusk / night / space / office / plain
        ground: farm               # 地面：grass / sand / sea / city / farm / forest / snow / floor / none
        caption: 光学衛星は、太陽の光で撮る   # 下の帯（1行、20字まで）
        role: satellite            # 帯の色：satellite（青）/ human（橙）/ none（灰）
        art:                       # 置くもの。x, y は絵の面の中の割合（0〜1）。size は大きさの倍率
          - {a: sun, x: .12, y: .15}
          - {a: satellite, x: .55, y: .18, kind: optical}
          - {a: light, from: [.55, .25], to: [.5, .8]}          # 光の帯。電波は a: radar
          - {a: cloud, x: .35, y: .4, size: 1.3}
          - {a: person, x: .2, y: .96, pose: think, face: worried, shirt: "#ff6b2c", say: 雲で見えない…}
          - {a: label, x: .78, y: .55, text: 反射した光, to: [.6, .7]}
          - {a: big, x: .5, y: .5, text: "5,775", unit: シーン/日}

置けるもの（a:）は ART の名前。人は pose（stand / point / think / wave / cheer / hold / laptop / sit）、
face（smile / flat / worried / surprised / happy）、shirt（色）、hair（short / long / bun / none）、flip。
文字は短く。事実は台本と章にあるものだけ。数字の図は note に出どころ。
"""
import math
from html import escape

INK = "#24324a"
SKIN = ["#f6d2b4", "#eabf98", "#d9a578"]
HAIR = ["#2b2522", "#4a3426", "#6b4a2f"]
NAVY, BLUE, PALE = "#12314f", "#2f6fb3", "#e8f1fb"
WARM, WARM_PALE = "#ff6b2c", "#ffeee5"
GOLD, SUN, GREEN, DGREEN, WATER, DWATER, RED, GRAY = "#e0a21b", "#f7c234", "#6cbf5d", "#3f8f4a", "#5aa0e6", "#2f78c4", "#e0403a", "#8a949c"
FONT = "'Noto Sans CJK JP','Noto Sans JP','Hiragino Sans',sans-serif"
HANDF = "'Klee One','Noto Sans CJK JP',cursive"
ROLE = {"satellite": (BLUE, "#ffffff"), "human": (WARM, "#ffffff"), "none": ("#5b6673", "#ffffff"), "gold": (GOLD, INK), "green": (DGREEN, "#ffffff")}
COLORS = {"warm": WARM, "blue": BLUE, "navy": NAVY, "gold": GOLD, "green": GREEN, "red": RED, "gray": GRAY, "water": WATER, "white": "#ffffff", "ink": INK}


def col(c, d):
    return COLORS.get(c, c) if c else d


def esc(s):
    return escape(str(s))


def units(s):
    return sum(0.55 if c.isascii() else 1.0 for c in str(s))


def T(x, y, s, size, fill=INK, weight=800, anchor="middle", family=FONT, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size:.1f}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def wrap(s, n):
    s, out, cur = str(s), [], ""
    for ch in s:
        if units(cur + ch) > n and cur:
            if ch in "、。）」ー？！":
                cur += ch
                continue
            out.append(cur)
            cur = ""
        cur += ch
    if cur:
        out.append(cur)
    return out


def G(x, y, s, body, flip=False, rot=0):
    f = -s if flip else s
    r = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x:.1f},{y:.1f}){r} scale({f:.3f},{s:.3f})">{body}</g>'


def shadow(x, y, w, op=.18):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{w:.1f}" ry="{w * .18:.1f}" fill="#000" opacity="{op}"/>'


SW = 'stroke="#24324a" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'


# ---------------- 人 ----------------
def person(x, y, s, pose="stand", face="smile", shirt=WARM, hair="short", skin=0, pants=NAVY, flip=False, hairc=0, **_):
    """足もと (x, y)。高さはおよそ 170*s"""
    sk = SKIN[skin % 3]
    hc = HAIR[hairc % 3]
    shirt = col(shirt, WARM)
    b = []
    # 脚
    if pose == "sit":
        b.append(f'<path d="M-16 -58 h34 v10 h20 v48 h-14 v-36 h-40 z" fill="{pants}" {SW}/>')
    else:
        b.append(f'<path d="M-18 -62 L-16 0 L-4 0 L0 -40 L4 0 L16 0 L18 -62 Z" fill="{pants}" {SW}/>')
        b.append(f'<path d="M-20 0 h18 v-6 h-14 z M2 0 h18 l-2 -6 h-14 z" fill="{INK}"/>')
    # 胴
    b.append(f'<path d="M-26 -60 Q-30 -112 -14 -118 L14 -118 Q30 -112 26 -60 Z" fill="{shirt}" {SW}/>')
    b.append(f'<path d="M-7 -118 L0 -106 L7 -118" fill="#ffffff" {SW}/>')
    # 腕（肩は (±22, -110)）
    arm = lambda d, hand: (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
                           f'<path d="{d}" fill="none" stroke="{shirt}" stroke-width="10" stroke-linecap="round"/>'
                           f'<circle cx="{hand[0]}" cy="{hand[1]}" r="7" fill="{sk}" {SW}/>')
    L = {"stand": ("M-22 -108 Q-32 -86 -30 -66", (-30, -64)), "point": ("M-22 -108 Q-32 -86 -30 -66", (-30, -64)),
         "think": ("M-22 -108 Q-32 -86 -30 -66", (-30, -64)), "wave": ("M-22 -108 Q-32 -86 -30 -66", (-30, -64)),
         "cheer": ("M-22 -108 Q-40 -130 -38 -152", (-38, -154)), "hold": ("M-22 -108 Q-30 -90 -12 -84", (-10, -84)),
         "laptop": ("M-22 -108 Q-30 -90 -10 -80", (-8, -80)), "sit": ("M-22 -108 Q-30 -90 -10 -80", (-8, -80))}[pose]
    R = {"stand": ("M22 -108 Q32 -86 30 -66", (30, -64)), "point": ("M22 -108 Q44 -118 62 -134", (64, -136)),
         "think": ("M22 -108 Q30 -86 10 -132", (8, -134)), "wave": ("M22 -108 Q44 -126 44 -152", (44, -154)),
         "cheer": ("M22 -108 Q40 -130 38 -152", (38, -154)), "hold": ("M22 -108 Q30 -90 12 -84", (10, -84)),
         "laptop": ("M22 -108 Q30 -90 10 -80", (8, -80)), "sit": ("M22 -108 Q30 -90 10 -80", (8, -80))}[pose]
    b.append(arm(*L))
    if pose == "hold":
        b.append(f'<g transform="translate(0,-92) rotate(-6)"><rect x="-20" y="-24" width="40" height="50" rx="3" fill="#ffffff" {SW}/>'
                 f'<path d="M-12 -12 h24 M-12 -2 h24 M-12 8 h16" stroke="{GRAY}" stroke-width="3"/></g>')
    if pose in ("laptop", "sit"):
        b.append(f'<path d="M-30 -76 h60 l-8 -30 h-44 z" fill="#c9d3df" {SW}/><circle cx="0" cy="-92" r="4" fill="#ffffff"/>')
    b.append(arm(*R))
    # 首と頭
    b.append(f'<rect x="-6" y="-128" width="12" height="12" fill="{sk}"/>')
    b.append(f'<circle cx="0" cy="-150" r="25" fill="{sk}" {SW}/>')
    if hair == "short":
        b.append(f'<path d="M-25 -150 Q-27 -180 0 -178 Q27 -180 25 -150 Q18 -166 0 -164 Q-14 -164 -25 -150 Z" fill="{hc}" {SW}/>')
    elif hair == "long":
        b.append(f'<path d="M-26 -146 Q-30 -182 0 -179 Q30 -182 26 -146 L30 -118 L18 -122 L20 -150 Q10 -164 -6 -162 Q-18 -160 -20 -150 L-18 -122 L-30 -118 Z" fill="{hc}" {SW}/>')
    elif hair == "bun":
        b.append(f'<circle cx="0" cy="-182" r="11" fill="{hc}" {SW}/><path d="M-25 -150 Q-27 -180 0 -177 Q27 -180 25 -150 Q14 -166 -4 -164 Q-16 -162 -25 -150 Z" fill="{hc}" {SW}/>')
    # 顔
    eyes = '<circle cx="-9" cy="-150" r="3" fill="#24324a"/><circle cx="9" cy="-150" r="3" fill="#24324a"/>'
    if face == "happy":
        eyes = '<path d="M-13 -149 q4 -5 8 0 M5 -149 q4 -5 8 0" fill="none" stroke="#24324a" stroke-width="3" stroke-linecap="round"/>'
    mouth = {"smile": '<path d="M-8 -139 q8 7 16 0" fill="none" stroke="#24324a" stroke-width="3" stroke-linecap="round"/>',
             "happy": '<path d="M-9 -140 q9 11 18 0 z" fill="#c0392b" stroke="#24324a" stroke-width="2.5"/>',
             "flat": '<path d="M-6 -138 h12" stroke="#24324a" stroke-width="3" stroke-linecap="round"/>',
             "worried": '<path d="M-7 -136 q7 -6 14 0" fill="none" stroke="#24324a" stroke-width="3" stroke-linecap="round"/>',
             "surprised": '<ellipse cx="0" cy="-137" rx="5" ry="6" fill="#24324a"/>'}.get(face, "")
    brows = ""
    if face == "worried":
        brows = '<path d="M-14 -160 l9 3 M14 -160 l-9 3" stroke="#24324a" stroke-width="2.5" stroke-linecap="round"/>'
        b.append('<path d="M30 -170 q6 10 0 14 q-6 -4 0 -14 z" fill="#7cc4ff" stroke="#24324a" stroke-width="1.5"/>')
    if face == "surprised":
        brows = '<path d="M-14 -163 q5 -4 9 0 M5 -163 q5 -4 9 0" fill="none" stroke="#24324a" stroke-width="2.5" stroke-linecap="round"/>'
    cheeks = '<circle cx="-15" cy="-141" r="4" fill="#ff8a8a" opacity=".45"/><circle cx="15" cy="-141" r="4" fill="#ff8a8a" opacity=".45"/>'
    b.append(eyes + brows + mouth + cheeks)
    return shadow(x, y, 30 * s) + G(x, y, s, "".join(b), flip)


# ---------------- 宇宙と空 ----------------
def satellite(x, y, s, kind="optical", flip=False, rot=-8, **_):
    b = [f'<path d="M-6 -20 L6 -20 L6 20 L-6 20 Z" fill="#c9d3df" {SW}/>']
    for sx in (-1, 1):
        x0 = 14 if sx > 0 else -74
        b.append(f'<rect x="{x0}" y="-16" width="60" height="32" fill="#2f5d94" {SW}/>')
        b.append("".join(f'<line x1="{x0 + i * 15}" y1="-16" x2="{x0 + i * 15}" y2="16" stroke="#9cc3ee" stroke-width="2"/>' for i in (1, 2, 3)))
        b.append(f'<line x1="{x0}" y1="0" x2="{x0 + 60}" y2="0" stroke="#9cc3ee" stroke-width="2"/>')
        b.append(f'<line x1="{8 * sx}" y1="0" x2="{14 * sx}" y2="0" stroke="{INK}" stroke-width="3"/>')
    b.append(f'<rect x="-22" y="-26" width="44" height="46" rx="4" fill="{GOLD}" {SW}/>')
    b.append('<path d="M-16 -18 l10 6 l-6 10 l12 4 M4 -20 l8 10 l-10 8 l12 6" fill="none" stroke="#f6d27a" stroke-width="2"/>')
    if kind == "sar":
        b.append(f'<path d="M-30 20 h60 l-8 14 h-44 z" fill="#e8edf3" {SW}/><path d="M-20 27 h40" stroke="{GRAY}" stroke-width="2"/>')
    else:
        b.append(f'<rect x="-10" y="20" width="20" height="14" fill="#3a4b63" {SW}/><ellipse cx="0" cy="36" rx="9" ry="4" fill="#7fc8ff" {SW}/>')
    b.append(f'<line x1="0" y1="-26" x2="0" y2="-42" stroke="{INK}" stroke-width="3"/><circle cx="0" cy="-44" r="4" fill="{RED}" {SW}/>')
    return G(x, y, s, "".join(b), flip, rot)


def sun(x, y, s, **_):
    rays = "".join(f'<path d="M{math.cos(a) * 44:.1f} {math.sin(a) * 44:.1f} L{math.cos(a) * 58:.1f} {math.sin(a) * 58:.1f}" stroke="{SUN}" stroke-width="7" stroke-linecap="round"/>'
                   for a in [i * math.pi / 6 for i in range(12)])
    return G(x, y, s, rays + f'<circle r="34" fill="{SUN}" stroke="#e8a317" stroke-width="3"/><circle cx="-10" cy="-8" r="8" fill="#fde58a"/>')


def moon(x, y, s, **_):
    return G(x, y, s, f'<path d="M10 -34 A36 36 0 1 0 30 22 A28 28 0 1 1 10 -34 Z" fill="#f6e7a1" stroke="#d9c46a" stroke-width="3"/>')


def cloud(x, y, s, dark=False, rain=False, **_):
    f = "#8d9bb0" if dark else "#ffffff"
    b = (f'<path d="M-60 20 Q-78 20 -76 4 Q-74 -12 -54 -10 Q-52 -36 -24 -34 Q-12 -54 12 -44 Q34 -56 46 -30 Q74 -30 72 -4 Q76 20 54 20 Z" '
         f'fill="{f}" stroke="#9fb0c6" stroke-width="3"/>')
    if rain:
        b += "".join(f'<path d="M{x0} 30 l-6 16" stroke="{WATER}" stroke-width="5" stroke-linecap="round"/>' for x0 in (-40, -14, 12, 38))
    return G(x, y, s, b)


def stars(w, h, x0, y0, n=24, seed=3):
    import random
    r = random.Random(seed)
    return "".join(f'<circle cx="{x0 + r.random() * w:.1f}" cy="{y0 + r.random() * h:.1f}" r="{r.uniform(1, 2.6):.1f}" fill="#ffffff" opacity="{r.uniform(.5, 1):.2f}"/>' for _ in range(n))


def earth(x, y, s, **_):
    """地球の一部（上の弧）。(x, y) は弧のてっぺん"""
    b = (f'<circle cx="0" cy="420" r="420" fill="{WATER}" stroke="{INK}" stroke-width="3"/>'
         f'<path d="M-260 140 q60 -70 140 -60 q40 30 110 0 q50 -30 110 20 q-30 60 -120 40 q-80 30 -150 50 q-60 0 -90 -50 z" fill="{GREEN}" stroke="{DGREEN}" stroke-width="3"/>'
         f'<path d="M120 60 q60 -30 120 10 q-20 40 -80 30 z" fill="{GREEN}" stroke="{DGREEN}" stroke-width="3"/>'
         f'<circle cx="0" cy="420" r="430" fill="none" stroke="#9fd0ff" stroke-width="10" opacity=".5"/>')
    return G(x, y, s, b)


def orbit(x, y, s, w=1.0, **_):
    return G(x, y, s, f'<ellipse cx="0" cy="0" rx="{260 * w}" ry="70" fill="none" stroke="#ffffff" stroke-width="3" stroke-dasharray="10 10" opacity=".7"/>')


def rocket(x, y, s, fly=False, **_):
    b = (f'<path d="M0 -150 C24 -120 26 -80 22 -40 L-22 -40 C-26 -80 -24 -120 0 -150 Z" fill="#ffffff" {SW}/>'
         f'<path d="M0 -150 C10 -138 14 -126 16 -116 L-16 -116 C-14 -126 -10 -138 0 -150 Z" fill="{RED}" {SW}/>'
         f'<circle cx="0" cy="-88" r="10" fill="#7fc8ff" {SW}/>'
         f'<path d="M-22 -60 L-40 -26 L-22 -36 Z M22 -60 L40 -26 L22 -36 Z" fill="{BLUE}" {SW}/>'
         f'<path d="M-12 -40 Q0 {10 if fly else -6} 12 -40 Z" fill="{SUN}" stroke="#e8a317" stroke-width="3"/>')
    if not fly:
        b += (f'<path d="M-60 0 h120 v-8 h-120 z" fill="#5b6673" {SW}/>'
              f'<path d="M40 -8 v-130 h10 v130 M40 -40 h-14 M40 -90 h-14" fill="none" stroke="#5b6673" stroke-width="5"/>')
    return G(x, y, s, b)


def station(x, y, s, flip=False, **_):
    """地上局のパラボラ（足もと）"""
    b = (f'<path d="M-14 0 L-6 -50 L6 -50 L14 0 Z" fill="#c9d3df" {SW}/>'
         f'<g transform="translate(0,-56) rotate(-30)"><path d="M-44 -6 A44 26 0 0 0 44 -6 Z" fill="#ffffff" {SW}/>'
         f'<line x1="0" y1="-4" x2="0" y2="-34" stroke="{INK}" stroke-width="3"/><circle cx="0" cy="-36" r="4" fill="{RED}"/></g>')
    return shadow(x, y, 30 * s) + G(x, y, s, b, flip)


# ---------------- 地上 ----------------
def tree(x, y, s, **_):
    return shadow(x, y, 20 * s) + G(x, y, s, f'<rect x="-5" y="-30" width="10" height="30" fill="#8a5a33" {SW}/><circle cx="0" cy="-52" r="28" fill="{GREEN}" stroke="{DGREEN}" stroke-width="3"/>'
                                             f'<circle cx="-10" cy="-60" r="8" fill="#8fd17f"/>')


def house(x, y, s, color="#ffffff", roof=RED, **_):
    return shadow(x, y, 46 * s) + G(x, y, s, f'<rect x="-40" y="-56" width="80" height="56" fill="{col(color, "#ffffff")}" {SW}/>'
                                             f'<path d="M-50 -54 L0 -96 L50 -54 Z" fill="{col(roof, RED)}" {SW}/>'
                                             f'<rect x="-10" y="-30" width="20" height="30" fill="#8a5a33" {SW}/><rect x="16" y="-44" width="16" height="14" fill="#bfe1ff" {SW}/>')


def office(x, y, s, color="#dfe8f2", floors=5, **_):
    h = floors * 30 + 10
    win = "".join(f'<rect x="{-34 + i * 24}" y="{-h + 12 + j * 30}" width="16" height="18" fill="#9cc8f0"/>' for i in range(3) for j in range(floors))
    return shadow(x, y, 50 * s) + G(x, y, s, f'<rect x="-44" y="-{h}" width="88" height="{h}" fill="{col(color, "#dfe8f2")}" {SW}/>{win}'
                                             f'<rect x="-12" y="-24" width="24" height="24" fill="#5b6673" {SW}/>')


def gov(x, y, s, **_):
    """役所・国の機関（柱の建物と旗）"""
    cols_ = "".join(f'<rect x="{-48 + i * 22}" y="-70" width="10" height="58" fill="#ffffff" {SW}/>' for i in range(5))
    return shadow(x, y, 70 * s) + G(x, y, s, f'<rect x="-66" y="-12" width="132" height="12" fill="#c9d3df" {SW}/>{cols_}'
                                             f'<path d="M-66 -70 L0 -110 L66 -70 Z" fill="#e8edf3" {SW}/><circle cx="0" cy="-86" r="8" fill="{RED}"/>'
                                             f'<line x1="56" y1="-110" x2="56" y2="-150" stroke="{INK}" stroke-width="3"/><rect x="56" y="-150" width="30" height="20" fill="#ffffff" {SW}/>'
                                             f'<circle cx="71" cy="-140" r="5" fill="{RED}"/>')


def factory(x, y, s, smoke=True, **_):
    b = (f'<path d="M-70 0 V-60 L-40 -40 V-60 L-10 -40 V-60 L20 -40 V-100 H44 V0 Z" fill="#dfe3ea" {SW}/>'
         + "".join(f'<rect x="{-60 + i * 30}" y="-28" width="16" height="16" fill="#9cc8f0" {SW}/>' for i in range(3)))
    if smoke:
        b += '<circle cx="32" cy="-118" r="12" fill="#d5dbe3"/><circle cx="44" cy="-136" r="15" fill="#e3e7ee"/><circle cx="60" cy="-156" r="18" fill="#eef1f5"/>'
    return shadow(x, y, 70 * s) + G(x, y, s, b)


def ship(x, y, s, flip=False, **_):
    cont = "".join(f'<rect x="{-60 + i * 22}" y="-46" width="20" height="18" fill="{c}" {SW}/>' for i, c in enumerate([RED, BLUE, GOLD, GREEN, WARM]))
    b = (f'<path d="M-80 -28 H80 L64 0 H-70 Z" fill="{NAVY}" {SW}/><path d="M-76 -18 H74" stroke="{RED}" stroke-width="5"/>{cont}'
         f'<rect x="48" y="-70" width="24" height="42" fill="#ffffff" {SW}/><rect x="52" y="-64" width="16" height="8" fill="#9cc8f0"/>')
    return G(x, y, s, b, flip)


def boat(x, y, s, flip=False, **_):
    return G(x, y, s, f'<path d="M-40 -14 H40 L28 0 H-30 Z" fill="#ffffff" {SW}/><rect x="-10" y="-34" width="26" height="20" fill="{BLUE}" {SW}/>', flip)


def car(x, y, s, color=BLUE, flip=False, **_):
    c = col(color, BLUE)
    return G(x, y, s, f'<path d="M-44 -12 V-28 L-28 -30 L-16 -48 H18 L32 -30 L44 -26 V-12 Z" fill="{c}" {SW}/>'
                      f'<path d="M-12 -44 H14 L24 -31 H-22 Z" fill="#bfe1ff" {SW}/><circle cx="-24" cy="-10" r="10" fill="{INK}"/><circle cx="26" cy="-10" r="10" fill="{INK}"/>', flip)


def mountain(x, y, s, snow=True, **_):
    b = f'<path d="M-120 0 L-30 -130 L10 -80 L50 -110 L130 0 Z" fill="#8fa98b" {SW}/>'
    if snow:
        b += f'<path d="M-30 -130 L-50 -100 L-36 -104 L-26 -94 L-14 -106 Z" fill="#ffffff" stroke="#24324a" stroke-width="2"/>'
    return G(x, y, s, b)


def field(x, y, s, color=GREEN, **_):
    c = col(color, GREEN)
    rows = "".join(f'<path d="M{-90 + i * 30} 0 L{-60 + i * 34} -60" stroke="{DGREEN}" stroke-width="4" opacity=".6"/>' for i in range(7))
    return G(x, y, s, f'<path d="M-110 0 L-70 -60 H110 L130 0 Z" fill="{c}" {SW}/>{rows}')


def flood(x, y, s, **_):
    return G(x, y, s, f'<path d="M-140 0 Q-120 -14 -100 0 T-60 0 T-20 0 T20 0 T60 0 T100 0 T140 0 V30 H-140 Z" fill="{WATER}" opacity=".85"/>'
                      f'<path d="M-120 10 q10 -6 20 0 M-20 14 q10 -6 20 0 M80 10 q10 -6 20 0" stroke="#ffffff" stroke-width="3" fill="none"/>')


def fire(x, y, s, **_):
    return G(x, y, s, f'<path d="M0 0 C-40 0 -40 -40 -16 -70 C-14 -50 -4 -46 0 -60 C10 -90 30 -96 26 -120 C54 -90 50 -50 40 -30 C40 0 20 0 0 0 Z" fill="#ff7a2f" {SW}/>'
                      f'<path d="M0 -4 C-16 -4 -18 -26 -4 -40 C0 -30 8 -30 10 -44 C24 -28 22 -4 0 -4 Z" fill="{SUN}"/>')


# ---------------- 道具・お金・書類 ----------------
def doc(x, y, s, stamp=False, title="", **_):
    b = (f'<path d="M-34 -46 H18 L34 -30 V46 H-34 Z" fill="#ffffff" {SW}/><path d="M18 -46 V-30 H34" fill="none" {SW}/>'
         + "".join(f'<path d="M-22 {yy} H{22 if yy < 30 else 6}" stroke="{GRAY}" stroke-width="4" stroke-linecap="round"/>' for yy in (-18, -4, 10, 24)))
    if stamp:
        b += f'<circle cx="18" cy="30" r="13" fill="none" stroke="{RED}" stroke-width="4"/><text x="18" y="35" font-size="13" font-family="{FONT}" font-weight="900" fill="{RED}" text-anchor="middle">印</text>'
    out = G(x, y, s, b)
    if title:
        out += T(x, y - 54 * s, title, 18 * max(s, .8), INK)
    return out


def coins(x, y, s, **_):
    b = "".join(f'<ellipse cx="0" cy="{-i * 10}" rx="26" ry="9" fill="{GOLD}" stroke="#a06d00" stroke-width="2.5"/>' for i in range(5))
    b += f'<ellipse cx="34" cy="-6" rx="22" ry="22" fill="{GOLD}" stroke="#a06d00" stroke-width="3"/><text x="34" y="2" font-size="24" font-weight="900" font-family="{FONT}" fill="#8a5a00" text-anchor="middle">¥</text>'
    return shadow(x, y, 40 * s) + G(x, y, s, b)


def laptop(x, y, s, chart=True, **_):
    b = f'<path d="M-50 -10 H50 L60 6 H-60 Z" fill="#c9d3df" {SW}/><rect x="-44" y="-74" width="88" height="62" rx="4" fill="#24324a" {SW}/><rect x="-38" y="-68" width="76" height="50" fill="#e8f1fb"/>'
    if chart:
        b += f'<path d="M-30 -26 L-12 -40 L4 -32 L28 -58" fill="none" stroke="{WARM}" stroke-width="4"/><rect x="-30" y="-58" width="20" height="10" fill="{GREEN}"/>'
    return G(x, y, s, b)


def phone(x, y, s, **_):
    return G(x, y, s, f'<rect x="-22" y="-44" width="44" height="88" rx="8" fill="#24324a" {SW}/><rect x="-17" y="-36" width="34" height="66" fill="#e8f1fb"/>'
                      f'<rect x="-12" y="-28" width="20" height="8" rx="3" fill="#ffffff" stroke="{GRAY}"/><rect x="-6" y="-14" width="20" height="8" rx="3" fill="#ffe9a8" stroke="{GRAY}"/>')


def magnifier(x, y, s, **_):
    return G(x, y, s, f'<circle cx="-10" cy="-10" r="34" fill="#dff1ff" fill-opacity=".6" stroke="{INK}" stroke-width="8"/><path d="M14 14 L46 46" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
                      f'<path d="M-28 -22 q8 -16 24 -18" stroke="#ffffff" stroke-width="5" fill="none" stroke-linecap="round"/>')


def board(x, y, s, kind="bar", **_):
    """ホワイトボードのグラフ（足もと）"""
    b = f'<path d="M-50 0 L-40 -40 M50 0 L40 -40" stroke="{INK}" stroke-width="4"/><rect x="-70" y="-130" width="140" height="94" fill="#ffffff" {SW}/>'
    if kind == "bar":
        b += "".join(f'<rect x="{-50 + i * 26}" y="{-50 - h}" width="18" height="{h}" fill="{c}"/>' for i, (h, c) in enumerate([(14, GRAY), (26, GRAY), (40, BLUE), (64, WARM)]))
    else:
        b += f'<path d="M-56 -52 L-30 -70 L-4 -62 L24 -96 L56 -110" fill="none" stroke="{WARM}" stroke-width="5"/>'
    return G(x, y, s, b)


def calendar(x, y, s, text="", **_):
    b = (f'<rect x="-40" y="-40" width="80" height="80" rx="6" fill="#ffffff" {SW}/><rect x="-40" y="-40" width="80" height="22" rx="6" fill="{RED}" {SW}/>'
         f'<path d="M-24 -48 v14 M24 -48 v14" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    if text:
        b += f'<text x="0" y="24" font-size="{30 if len(str(text)) <= 4 else 22}" font-weight="900" font-family="{FONT}" fill="{INK}" text-anchor="middle">{esc(text)}</text>'
    return G(x, y, s, b)


def handshake(x, y, s, **_):
    return G(x, y, s, f'<path d="M-70 -10 L-30 -30 L0 -20 L30 -30 L70 -10" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
                      f'<path d="M-70 -10 L-30 -30" stroke="{BLUE}" stroke-width="11" stroke-linecap="round"/><path d="M70 -10 L30 -30" stroke="{WARM}" stroke-width="11" stroke-linecap="round"/>'
                      f'<ellipse cx="0" cy="-24" rx="22" ry="14" fill="{SKIN[0]}" {SW}/>')


def bulb(x, y, s, **_):
    rays = "".join(f'<path d="M{math.cos(a) * 40:.0f} {math.sin(a) * 40 - 10:.0f} L{math.cos(a) * 52:.0f} {math.sin(a) * 52 - 10:.0f}" stroke="{SUN}" stroke-width="5" stroke-linecap="round"/>' for a in [math.pi * (1 + i / 6) for i in range(7)])
    return G(x, y, s, rays + f'<path d="M-18 14 A28 28 0 1 1 18 14 V24 H-18 Z" fill="#fff3a8" {SW}/><rect x="-14" y="24" width="28" height="12" fill="#c9d3df" {SW}/>')


def mapsheet(x, y, s, **_):
    return G(x, y, s, f'<path d="M-60 -40 L-20 -50 L20 -40 L60 -50 V40 L20 50 L-20 40 L-60 50 Z" fill="#f4ecd2" {SW}/>'
                      f'<path d="M-20 -50 V40 M20 -40 V50" stroke="#c9b98a" stroke-width="2"/><path d="M-50 10 q30 -30 60 0 t50 -10" stroke="{WATER}" stroke-width="5" fill="none"/>'
                      f'<path d="M16 -24 a10 10 0 1 1 0.1 0 M16 -14 l0 14" fill="{RED}" stroke="{RED}" stroke-width="4"/>')


def lock(x, y, s, **_):
    return G(x, y, s, f'<path d="M-18 -10 V-28 A18 18 0 0 1 18 -28 V-10" fill="none" stroke="{INK}" stroke-width="8"/><rect x="-28" y="-12" width="56" height="44" rx="6" fill="{GOLD}" {SW}/>'
                      f'<circle cx="0" cy="8" r="6" fill="{INK}"/>')


def law(x, y, s, **_):
    return G(x, y, s, f'<line x1="0" y1="-60" x2="0" y2="20" stroke="{INK}" stroke-width="6"/><line x1="-50" y1="-50" x2="50" y2="-50" stroke="{INK}" stroke-width="6"/>'
                      f'<path d="M-50 -50 L-66 -14 H-34 Z M50 -50 L34 -14 H66 Z" fill="#fff3d0" {SW}/><rect x="-26" y="18" width="52" height="10" fill="{INK}"/>')


def books(x, y, s, **_):
    return G(x, y, s, "".join(f'<rect x="{-40 + i * 3}" y="{-18 - i * 16}" width="80" height="16" rx="2" fill="{c}" {SW}/>' for i, c in enumerate([BLUE, WARM, GREEN, GOLD])))


def check(x, y, s, ok=True, **_):
    c = DGREEN if ok else RED
    p = '<path d="M-22 0 L-6 16 L24 -18" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>' if ok else \
        '<path d="M-16 -16 L16 16 M16 -16 L-16 16" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/>'
    return G(x, y, s, f'<circle r="34" fill="{c}" stroke="#ffffff" stroke-width="5"/>{p}')


def question(x, y, s, **_):
    return G(x, y, s, f'<circle r="30" fill="#ffffff" {SW}/><text x="0" y="14" font-size="42" font-weight="900" font-family="{FONT}" fill="{WARM}" text-anchor="middle">?</text>')


def flag(x, y, s, color=RED, **_):
    return G(x, y, s, f'<line x1="0" y1="0" x2="0" y2="-80" stroke="{INK}" stroke-width="4"/><path d="M0 -80 H50 L42 -66 L50 -52 H0 Z" fill="{col(color, RED)}" {SW}/>')


def pin(x, y, s, color=RED, **_):
    c = col(color, RED)
    return G(x, y, s, f'<path d="M0 0 C-6 -14 -24 -28 -24 -44 A24 24 0 1 1 24 -44 C24 -28 6 -14 0 0 Z" fill="{c}" {SW}/><circle cx="0" cy="-44" r="9" fill="#ffffff"/>')


def iss(x, y, s, **_):
    pan = "".join(f'<rect x="{x0}" y="{y0}" width="34" height="70" fill="#2f5d94" stroke="#24324a" stroke-width="2.5"/>' for x0 in (-110, -70, 36, 76) for y0 in (-80, 10))
    return G(x, y, s, f'<rect x="-120" y="-5" width="240" height="10" fill="#c9d3df" {SW}/>{pan}<rect x="-30" y="-16" width="60" height="32" rx="12" fill="#e8edf3" {SW}/>'
                      f'<rect x="-8" y="-40" width="16" height="80" fill="#e8edf3" {SW}/>')


ART = {
    "person": person, "satellite": satellite, "sun": sun, "moon": moon, "cloud": cloud, "earth": earth, "orbit": orbit, "rocket": rocket,
    "station": station, "tree": tree, "house": house, "office": office, "gov": gov, "factory": factory, "ship": ship, "boat": boat, "car": car,
    "mountain": mountain, "field": field, "flood": flood, "fire": fire, "doc": doc, "coins": coins, "laptop": laptop, "phone": phone,
    "magnifier": magnifier, "board": board, "calendar": calendar, "handshake": handshake, "bulb": bulb, "map": mapsheet, "lock": lock,
    "law": law, "books": books, "check": check, "question": question, "flag": flag, "pin": pin, "iss": iss,
}
# 置き場所の基準：足もと（下の中心）で置くもの。ほかは中心
FOOT = {"person", "station", "tree", "house", "office", "gov", "factory", "ship", "boat", "car", "mountain", "field", "flood", "fire", "coins", "board", "flag", "pin", "rocket", "laptop"}


# ---------------- 線・文字 ----------------
def light(x1, y1, x2, y2, s, **_):
    w = 70 * s
    return (f'<path d="M{x1 - 8 * s:.1f} {y1:.1f} L{x2 - w:.1f} {y2:.1f} L{x2 + w:.1f} {y2:.1f} L{x1 + 8 * s:.1f} {y1:.1f} Z" fill="#ffe26a" opacity=".45"/>'
            f'<ellipse cx="{x2:.1f}" cy="{y2:.1f}" rx="{w:.1f}" ry="{w * .22:.1f}" fill="#ffd23a" opacity=".55"/>')


def radar(x1, y1, x2, y2, s, back=False, **_):
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    L = math.hypot(x2 - x1, y2 - y1)
    arcs = "".join(f'<path d="M{d:.0f} {-0.35 * d - 8:.0f} Q{d + 14:.0f} 0 {d:.0f} {0.35 * d + 8:.0f}" fill="none" stroke="{WARM}" stroke-width="{5 * s:.1f}" stroke-linecap="round"/>'
                   for d in [L * k / 5 for k in range(1, 5)])
    out = f'<g transform="translate({x1:.1f},{y1:.1f}) rotate({ang:.1f})">{arcs}</g>'
    if back:
        out += f'<path d="M{x2:.1f} {y2:.1f} L{x1:.1f} {y1:.1f}" stroke="{BLUE}" stroke-width="{3 * s:.1f}" stroke-dasharray="6 6"/>'
    return out


def arrowline(x1, y1, x2, y2, s, color=INK, **_):
    c = col(color, INK)
    ang = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - 16 * math.cos(ang), y2 - 16 * math.sin(ang)
    nx, ny = -math.sin(ang) * 9, math.cos(ang) * 9
    mx, my = (x1 + x2) / 2 - (y2 - y1) * .15, (y1 + y2) / 2 + (x2 - x1) * .15
    return (f'<path d="M{x1:.1f} {y1:.1f} Q{mx:.1f} {my:.1f} {hx:.1f} {hy:.1f}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{hx + nx:.1f} {hy + ny:.1f} L{hx - nx:.1f} {hy - ny:.1f} Z" fill="{c}"/>')


BOUNDS = [0, 0, 9999, 9999]   # いま描いている絵の面（文字をはみ出させない）


def inside(x, w, y=None, h=0):
    x0, y0, x1, y1 = BOUNDS
    x = min(max(x, x0 + w / 2 + 6), x1 - w / 2 - 6)
    if y is None:
        return x
    return x, min(max(y, y0 + h / 2 + 6), y1 - h / 2 - 6)


def say(x, y, text, s, tail=(0, 1), think=False, **_):
    """吹き出し。(x, y) は吹き出しの中心。tail は口の向き（-1〜1）"""
    fs = 19
    lines = wrap(text, min(9, max(4, (BOUNDS[2] - BOUNDS[0] - 40) / fs)))
    w = max(units(l) for l in lines) * fs + 30
    h = len(lines) * fs * 1.3 + 22
    x, y = inside(x, w, y, h + 40)
    tx, ty = tail
    if think:
        bub = f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" fill="#ffffff" {SW}/>'
        bub += f'<circle cx="{x + tx * w * .3:.1f}" cy="{y + h / 2 + 12:.1f}" r="7" fill="#ffffff" {SW}/><circle cx="{x + tx * w * .4:.1f}" cy="{y + h / 2 + 28:.1f}" r="4" fill="#ffffff" {SW}/>'
    else:
        bx = x + tx * w * .25
        bub = (f'<path d="M{x - w / 2 + 12:.1f} {y - h / 2:.1f} H{x + w / 2 - 12:.1f} Q{x + w / 2:.1f} {y - h / 2:.1f} {x + w / 2:.1f} {y - h / 2 + 12:.1f} V{y + h / 2 - 12:.1f} '
               f'Q{x + w / 2:.1f} {y + h / 2:.1f} {x + w / 2 - 12:.1f} {y + h / 2:.1f} H{bx + 10:.1f} L{bx + tx * 24:.1f} {y + h / 2 + 20:.1f} L{bx - 6:.1f} {y + h / 2:.1f} '
               f'H{x - w / 2 + 12:.1f} Q{x - w / 2:.1f} {y + h / 2:.1f} {x - w / 2:.1f} {y + h / 2 - 12:.1f} V{y - h / 2 + 12:.1f} Q{x - w / 2:.1f} {y - h / 2:.1f} {x - w / 2 + 12:.1f} {y - h / 2:.1f} Z" '
               f'fill="#ffffff" {SW}/>')
    t = "".join(T(x, y - h / 2 + 11 + fs * 1.05 + i * fs * 1.3, l, fs, INK, 800) for i, l in enumerate(lines))
    return bub + t


def label(x, y, text, s, to=None, color=None, **_):
    """札（色の地に白い文字）。to があれば、そこへ線を引く"""
    c = col(color, NAVY)
    fs = 18
    lines = wrap(text, min(10, max(4, (BOUNDS[2] - BOUNDS[0] - 36) / fs)))
    w = max(units(l) for l in lines) * fs + 24
    h = len(lines) * fs * 1.25 + 14
    x, y = inside(x, w, y, h)
    out = ""
    if to:
        out += f'<path d="M{x:.1f} {y:.1f} L{to[0]:.1f} {to[1]:.1f}" stroke="{c}" stroke-width="3"/><circle cx="{to[0]:.1f}" cy="{to[1]:.1f}" r="6" fill="{c}" stroke="#ffffff" stroke-width="2"/>'
    out += f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="{c}" stroke="#ffffff" stroke-width="2.5"/>'
    out += "".join(T(x, y - h / 2 + 7 + fs * 0.98 + i * fs * 1.25, l, fs, "#ffffff", 800) for i, l in enumerate(lines))
    return out


def big(x, y, text, s, unit="", color=None, sub="", **_):
    """大きな数字（縁取り）"""
    c = col(color, WARM)
    fs = 64 * s
    twt = sum(0.6 if ch.isascii() else 1.0 for ch in str(text)) * fs
    tw = twt + (units(unit) * fs * 0.36 + 6 if unit else 0)
    room = BOUNDS[2] - BOUNDS[0] - 20
    if tw > room:
        fs *= room / tw
        tw = room
    left = min(max(x - twt / 2, BOUNDS[0] + 10), BOUNDS[2] - 10 - tw)
    x = left + twt / 2
    if sub:
        fsub = min(18, (room) / max(units(sub), 1))
    out = T(x, y, text, fs, c, 900, extra=f'stroke="#ffffff" stroke-width="{10 * s:.1f}" paint-order="stroke"')
    if unit:
        out += T(x + twt / 2 + 4, y, unit, fs * 0.36, INK, 800, "start", extra='stroke="#ffffff" stroke-width="5" paint-order="stroke"')
    if sub:
        out += T(inside(x, units(sub) * fsub), y + fs * 0.5, sub, fsub, INK, 800, extra='stroke="#ffffff" stroke-width="5" paint-order="stroke"')
    return out


# ---------------- 背景 ----------------
def background(bg, ground, x0, y0, w, h, seed=1):
    out = []
    sky = {"day": "#cfe8ff", "dusk": "#ffd9b8", "night": "#1b2a4a", "space": "#0f1a33", "office": "#f3efe6", "plain": "#f4f6fa"}.get(bg, bg)
    out.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{sky}"/>')
    if bg in ("night", "space"):
        out.append(stars(w, h * (0.8 if bg == "space" else 0.55), x0, y0, 30, seed))
    if bg == "office":
        out.append(f'<rect x="{x0 + w * .62}" y="{y0 + h * .1}" width="{w * .3}" height="{h * .38}" fill="#cfe8ff" stroke="#c9bfa8" stroke-width="6"/>'
                   f'<path d="M{x0 + w * .77} {y0 + h * .1} V{y0 + h * .48}" stroke="#c9bfa8" stroke-width="4"/>')
    gy = y0 + h * 0.78
    g = {"grass": ("#a8d98f", "#8cc673"), "sand": ("#ecd9b0", "#d9c08c"), "sea": ("#5aa0e6", "#3f86cf"), "city": ("#c4ccd8", "#aab4c3"),
         "farm": ("#b9dd8e", "#9cc874"), "forest": ("#7fbf6a", "#5aa553"), "snow": ("#f4f8ff", "#dfe8f5"), "floor": ("#d9c7a8", "#c6b08c")}.get(ground)
    if g:
        out.append(f'<rect x="{x0}" y="{gy:.1f}" width="{w}" height="{y0 + h - gy:.1f}" fill="{g[0]}"/>')
        out.append(f'<path d="M{x0} {gy:.1f} H{x0 + w}" stroke="{g[1]}" stroke-width="4"/>')
        if ground == "sea":
            out.append("".join(f'<path d="M{x0 + i * 46} {gy + 18 + (i % 2) * 14:.1f} q11 -8 22 0" stroke="#ffffff" stroke-width="3" fill="none" opacity=".8"/>' for i in range(int(w / 46) + 1)))
        if ground == "city":
            import random
            r = random.Random(seed)
            xs = x0
            while xs < x0 + w:
                bw, bh = r.uniform(26, 50), r.uniform(30, 90)
                out.append(f'<rect x="{xs:.0f}" y="{gy - bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="#b9c3d1" opacity=".8"/>')
                xs += bw + 4
        if ground == "farm":
            out.append("".join(f'<path d="M{x0 + i * 40} {y0 + h} L{x0 + w * .5 + (i * 40 - w * .5) * .5:.0f} {gy:.1f}" stroke="#8fbf65" stroke-width="3"/>' for i in range(int(w / 40) + 2)))
        if ground == "forest":
            import random
            r = random.Random(seed + 4)
            out.append("".join(f'<circle cx="{x0 + r.random() * w:.0f}" cy="{gy + r.uniform(-4, 6):.0f}" r="{r.uniform(12, 22):.0f}" fill="#4f9a45"/>' for _ in range(int(w / 18))))
    return "".join(out)


# ---------------- 図の型 illust ----------------
def panel_svg(p, x0, y0, w, h, uid="p", seed=1):
    """絵の面を1枚描く（帯なし）。図とサムネイルの両方から使う"""
    BOUNDS[:] = [x0, y0, x0 + w, y0 + h]
    out = [f'<clipPath id="c{uid}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#c{uid})">']
    out.append(background(p.get("bg", "day"), p.get("ground", "grass"), x0, y0, w, h, seed))
    base = h / 300   # 大きさの基準（絵の面の高さ300で倍率1）
    X = lambda f: x0 + float(f) * w
    Y = lambda f: y0 + float(f) * h
    later = []
    for d in p.get("art", []) or []:
        d = dict(d)
        a = d.pop("a", "")
        s = base * float(d.pop("size", 1)) * 0.62
        if a in ("light", "radar", "arrow"):
            (fx, fy), (tx, ty) = d.pop("from"), d.pop("to")
            fn = {"light": light, "radar": radar, "arrow": arrowline}[a]
            out.append(fn(X(fx), Y(fy), X(tx), Y(ty), s / 0.62, **d))
        elif a == "say":
            later.append(say(X(d.pop("x")), Y(d.pop("y")), d.pop("text"), s, **d))
        elif a == "label":
            to = d.pop("to", None)
            later.append(label(X(d.pop("x")), Y(d.pop("y")), d.pop("text"), s, to=(X(to[0]), Y(to[1])) if to else None, **d))
        elif a == "big":
            later.append(big(X(d.pop("x")), Y(d.pop("y")), d.pop("text"), s / 0.62 * 0.9, **d))
        elif a == "stars":
            out.append(stars(w, h * .6, x0, y0, 20, seed + 9))
        elif a in ART:
            x, y = X(d.pop("x", .5)), Y(d.pop("y", .5))
            sy = d.pop("say", None)
            out.append(ART[a](x, y, s, **d))
            if sy and a == "person":   # 人の頭の上に吹き出し
                later.append(say(x + (40 if x < x0 + w * .6 else -40) * s / .62 * 0.6, y - 230 * s, sy, s, tail=(-0.6 if x < x0 + w * .6 else 0.6, 1)))
        else:
            raise ValueError(f"illust：知らない部品です：{a}（使えるもの：{', '.join(sorted(ART))}、light、radar、arrow、say、label、big）")
    out += later
    out.append('</g>')
    return "".join(out)


def fig_illust(spec, W=640):
    """figures.py の型 illust。(高さ, 中身の SVG) を返す"""
    panels = spec["panels"]
    n = len(panels)
    cols = int(spec.get("cols", n if n <= 3 else 2))   # 4コマは 2×2 に並べる
    rows = -(-n // cols)
    pad, gap = 16, (34 if spec.get("between") and n == 2 else 12)
    pw = (W - pad * 2 - gap * (cols - 1)) / cols
    ah = spec.get("height", 300 if cols == 1 else (270 if cols == 2 and rows == 1 else (190 if rows > 1 else 230)))
    cap_h = 44 if any(p.get("caption") for p in panels) else 0
    row_h = ah + cap_h + gap
    out = []
    for k, p in enumerate(panels):
        x0 = pad + (k % cols) * (pw + gap)
        y0 = pad + (k // cols) * row_h
        out.append(f'<rect x="{x0 - 2:.1f}" y="{y0 - 2}" width="{pw + 4:.1f}" height="{ah + cap_h + 4}" rx="16" fill="{INK}"/>')
        out.append(panel_svg(p, x0, y0, pw, ah, f'{spec.get("id", "f")}{k}', k + 1))
        if p.get("caption"):
            bg, fg = ROLE.get(p.get("role", "satellite"), ROLE["satellite"])
            cap = str(p["caption"])
            fs = min(19, (pw - 20) / max(units(cap), 1))
            out.append(f'<path d="M{x0:.1f} {y0 + ah} H{x0 + pw:.1f} V{y0 + ah + cap_h - 14} Q{x0 + pw:.1f} {y0 + ah + cap_h} {x0 + pw - 14:.1f} {y0 + ah + cap_h} '
                       f'H{x0 + 14:.1f} Q{x0:.1f} {y0 + ah + cap_h} {x0:.1f} {y0 + ah + cap_h - 14} Z" fill="{bg}"/>')
            out.append(T(x0 + pw / 2, y0 + ah + cap_h / 2 + fs * 0.36, cap, fs, fg, 800))
        if n >= 3 and not spec.get("nobadge"):
            out.append(f'<circle cx="{x0 + 22:.1f}" cy="{y0 + 22}" r="15" fill="{WARM}" stroke="#ffffff" stroke-width="3"/>' + T(x0 + 22, y0 + 29, str(k + 1), 18, "#ffffff", 900))
    if spec.get("between") and n == 2:
        cx = pad + pw + gap / 2
        b = str(spec["between"])
        out.append(f'<circle cx="{cx:.1f}" cy="{pad + ah / 2:.1f}" r="30" fill="{SUN}" stroke="{INK}" stroke-width="4"/>' + T(cx, pad + ah / 2 + 8, b, 22 if len(b) <= 2 else 16, INK, 900))
    pad_y = pad + (rows - 1) * row_h
    y = pad_y + ah + cap_h + 10
    if spec.get("note"):
        for line in wrap(spec["note"], (W - pad * 2) / 13):
            y += 18
            out.append(T(pad + 2, y, line, 13, "#5b6673", 700, "start"))
        y += 6
    return y + pad, "".join(out)


# 箱と矢印だけの図（2026-12-10 から、動画では使わない）
BOX_TYPES = {"flow", "split", "cards", "funnel", "scale", "range", "sightline"}
