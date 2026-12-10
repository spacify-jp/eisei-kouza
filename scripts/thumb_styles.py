#!/usr/bin/env python3
"""日本語の動画のサムネイル（遊び心の型。2026-12-10）。video.py の make_thumbnail から呼ばれる。

佐藤さんの方針：「AIっぽくしない」「型は統一しない。毎回いろんな遊び心を入れたい」。
グラデーション・放射線・左右対称のキャラ・ありがちな星空は使わない。
線のゆらぎ、紙や黒板の質感、1色の地、手書きの書き込みで、人の手が入った感じにする。

部品（型の上に重ねる。2026-12-10 佐藤さん「赤丸とハンコを組み合わせたい」）：
  赤ペンの丸（いちばん大きい行を囲む）と、朱肉の角印。ふだんは両方、3本に1本は片方だけ

型（STYLES の順に、同じシリーズの中で1本ずつずらして使う。続けて同じ型にならない）：
  note    手書きノート（罫線、鉛筆の字、閉じきらない赤丸、蛍光ペン、付箋）
  headline 文字だけ（1色の地に極太の文字、手書きのひとことを1つ）
  chat    チャット画面（台本の thumb_chat があるときだけ）
  chalk   黒板とチョーク
  manga   少年マンガのコマ（白黒＋赤、網点、長さのばらばらな集中線）
  paper   机の上の紙（検定は答案用紙、ほかは切り抜き）
  brush   書道とハンコ

台本に書く項目（どれも省略できる）：
  thumb: JAXAは何年？          今までどおり。thumb_a / thumb_b が無ければ、ここから2つに分ける
  thumb_a: JAXAは              上の小さい行
  thumb_b: 何年？              下の大きい行（いちばん目立つ）
  thumb_note: 意外と新しい      手書きのひとこと。台本にある事実・言い回しだけ
  thumb_style: chalk           型を決め打ちするとき（普段は書かない）
  thumb_parts: [circle, stamp] 重ねる部品（赤ペンの丸 circle、ハンコ stamp）。普段は書かない（自動で組み合わせる）
  thumb_stamp: 意外             ハンコの字（2〜4字）。普段はシリーズの名前（検定・転職・事例・講義）
  thumb_chat:                  チャット画面の会話（3〜4行。台本にある事実だけ。人の名前・社名は書かない）
    - [other, 上司, 来年、検定を受けてみない？]
    - [me, "", JAXAって何年にできたんでしたっけ]

必要な書体：fonts-noto-cjk、fonts-klee（手書き）、fonts-reggae（マンガ）、fonts-kouzan-mouhitsu（毛筆）
"""
import math
import random
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
W, H = 1280, 720          # 描くときの大きさ。書き出しは video.py の大きさ（1920x1080）に拡大する
INK = "#151515"
RED = "#d9261c"
GOTHIC = "'Noto Sans CJK JP','Noto Sans JP',sans-serif"
MINCHO = "'Noto Serif CJK JP',serif"
HAND = "'Klee One',cursive"
MANGA = "'Reggae One',sans-serif"
BRUSH = "'KouzanBrushFont',serif"

STAMP = {"EXAM": "検定", "CAREER": "転職", "CASEBOOK": "事例", "LEARN": "講義", "CODEX": "解析", "MARKET": "市場"}
STYLES = ["note", "headline", "chat", "chalk", "manga", "paper", "brush"]
SERIES_LABEL = {"EXAM": "検定対策", "CAREER": "仕事入門", "CASEBOOK": "事例", "CODEX": "解析", "LECTURE": "講義", "LEARN": "講義", "MARKET": "市場"}


# ---------- 文字 ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def units(s):
    return sum(0.6 if c.isascii() else 1.0 for c in str(s))


def fit(s, size, maxw):
    return max(10, min(size, int(maxw / max(units(s), 1))))


def T(x, y, s, size, fill=INK, family=GOTHIC, weight=900, anchor="start", extra=""):
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def kind(ch):
    if "ぁ" <= ch <= "ゖ":
        return "hira"
    if "ァ" <= ch <= "ヺ" or ch == "ー":
        return "kata"
    if ch.isascii() and (ch.isalnum() or ch in ",.%"):
        return "ascii"
    return "other"


def split_thumb(ctx):
    """thumb を上の行（a）と大きい行（b）に分ける。台本に thumb_a / thumb_b があれば、そちらを使う"""
    a, b = ctx.get("thumb_a"), ctx.get("thumb_b")
    if a or b:
        return str(a or ""), str(b or "")
    s = str(ctx.get("thumb") or ctx.get("title", ""))
    if len(s) <= 5:
        return "", s
    best = None
    for i in range(2, len(s) - 1):
        x, y = s[i - 1], s[i]
        if kind(x) == kind(y) and kind(x) in ("kata", "ascii"):
            continue                      # カタカナや数字の途中では切らない
        if y in "ゃゅょっーぁぃぅぇぉ、。）」？！?!→":
            continue
        ok = x in "はのがをにでもへと、" or (kind(x) == "hira" and kind(y) != "hira") or y in "「（≠×"
        if not ok:
            continue
        score = abs((len(s) - i) - len(s) * 0.5) - (1.2 if x in "はのがをにでもへと、" else 0)
        if best is None or score < best[0]:
            best = (score, i)
    if not best:
        return "", s
    return s[:best[1]], s[best[1]:]


def small_line(ctx):
    k = ctx.get("kicker", "")
    if ctx.get("series") == "EXAM" and ctx.get("yt_title") and "第" in ctx["yt_title"]:
        k += "　" + ctx["yt_title"].split("｜")[-1].replace("サテライトデータビジネス検定", "").strip()
    return k.strip()


# ---------- 質感と手描きの線 ----------
DEFS = (
    '<filter id="rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="4"/>'
    '<feDisplacementMap in="SourceGraphic" scale="7"/></filter>'
    '<filter id="rough2" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="9"/>'
    '<feDisplacementMap in="SourceGraphic" scale="14"/></filter>'
    '<filter id="chalk" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="3" result="n"/>'
    '<feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 -1.3 1.55" result="m"/>'
    '<feComposite in="SourceGraphic" in2="m" operator="in" result="c"/><feTurbulence type="fractalNoise" baseFrequency="0.04" seed="8" result="w"/>'
    '<feDisplacementMap in="c" in2="w" scale="4"/></filter>'
    '<filter id="stamp" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="2" seed="6" result="n"/>'
    '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -3 2.1" result="m"/>'
    '<feComposite in="SourceGraphic" in2="m" operator="in"/></filter>'
    '<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="2" stitchTiles="stitch"/>'
    '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .09 0"/></filter>'
    '<filter id="shadow"><feDropShadow dx="6" dy="10" stdDeviation="8" flood-opacity=".28"/></filter>'
    '<pattern id="dot" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="6" cy="6" r="2.6" fill="#151515"/></pattern>'
)


def svg(body, out_w, out_h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{out_w}" height="{out_h}">'
            f'<defs>{DEFS}</defs>{body}<rect width="{W}" height="{H}" filter="url(#grain)"/></svg>')


def red_circle(cx, cy, rx, ry, sw=8, color=RED):
    """ペンでぐるっと囲んだ丸（閉じきらない）"""
    return (f'<path d="M{cx - rx * .9:.0f} {cy - ry * .35:.0f} C{cx - rx * 1.05:.0f} {cy - ry * 1.25:.0f} {cx + rx * 1.1:.0f} {cy - ry * 1.2:.0f} {cx + rx:.0f} {cy:.0f}'
            f' S{cx - rx * .2:.0f} {cy + ry * 1.25:.0f} {cx - rx * 1.02:.0f} {cy + ry * .15:.0f} S{cx - rx * .3:.0f} {cy - ry * 1.15:.0f} {cx + rx * .35:.0f} {cy - ry * 1.08:.0f}"'
            f' fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" filter="url(#rough)"/>')


def hanko(x, y, label, size=170, rot=-6):
    """朱肉の角印（かすれ付き）。label は2〜4字"""
    lab = str(label)[:4]
    fs = size * (0.4 if len(lab) <= 2 else 0.3)
    inner = size - 16
    if len(lab) <= 2:
        txt = T(x, y + fs * 0.36, lab, int(fs), "#f4efe2", MINCHO, 900, "middle")
    else:   # 4字は2行に
        txt = T(x, y - fs * 0.15, lab[:2], int(fs), "#f4efe2", MINCHO, 900, "middle") + T(x, y + fs * 0.95, lab[2:], int(fs), "#f4efe2", MINCHO, 900, "middle")
    return (f'<g transform="rotate({rot} {x} {y})" filter="url(#stamp)" opacity=".92"><rect x="{x - size / 2:.0f}" y="{y - size / 2:.0f}" width="{size}" height="{size}" rx="{size * .07:.0f}" fill="{RED}"/>'
            f'<rect x="{x - inner / 2:.0f}" y="{y - inner / 2:.0f}" width="{inner}" height="{inner}" rx="{size * .04:.0f}" fill="none" stroke="#f4efe2" stroke-width="{size * .03:.0f}"/>{txt}</g>')


def circle_box(box, color=RED, sw=9, filt="rough"):
    """box（x, 文字の上端 y, 幅, 高さ）をペンで囲む"""
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    rx = min(w * 0.56 + 20, (cx - 14) / 1.1, (W - 14 - cx) / 1.1)   # 画面の外にはみ出さない
    ry = min(h * 0.62 + 10, (cy - 14) / 1.25, (H - 14 - cy) / 1.25)
    out = red_circle(cx, cy, rx, ry, sw, color)
    return out if filt == "rough" else out.replace('filter="url(#rough)"', f'filter="url(#{filt})"')


def sat_doodle(x, y, s, color):
    st = f'fill="none" stroke="{color}" stroke-width="{5 / s:.1f}" stroke-linecap="round" stroke-linejoin="round"'
    g = (f'<rect x="-34" y="-28" width="68" height="56" rx="6" {st}/>'
         f'<rect x="-150" y="-20" width="96" height="40" {st}/><rect x="54" y="-20" width="96" height="40" {st}/>'
         f'<path d="M-54 0 h20 M34 0 h20 M-118 -20 v40 M-86 -20 v40 M86 -20 v40 M118 -20 v40 M0 -28 v-26" {st}/>'
         f'<circle cx="0" cy="-60" r="7" {st}/>')
    return f'<g transform="translate({x},{y}) scale({s})" filter="url(#rough)">{g}</g>'


# ---------- 型 ----------
def st_note(c):
    a, b, note, small = c["a"], c["b"], c["note"], c["small"]
    o = f'<rect width="{W}" height="{H}" fill="#f7f3e8"/>'
    o += "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#9ec3e6" stroke-width="2" opacity=".7"/>' for y in range(60, H, 56))
    o += f'<line x1="110" y1="0" x2="110" y2="{H}" stroke="#f08a8a" stroke-width="3" opacity=".8"/>'
    o += T(140, 96, small, fit(small, 34, 760), "#3b4a6b", HAND, 600)
    if a:
        o += T(150, 250, a, fit(a, 120, 760), INK, HAND, 600)
    sb = fit(b, 190, 700)
    wb = units(b) * sb
    o += (f'<rect x="140" y="{480 - sb * 0.62:.0f}" width="{wb + 30:.0f}" height="{sb * 0.58:.0f}" fill="#ffe34d" opacity=".85" '
          f'filter="url(#rough2)" transform="rotate(-1.2 140 400)"/>')
    o += T(150, 480, b, sb, INK, HAND, 600)
    c["anchors"] = dict(box=(150, 480 - sb * 0.86, wb, sb), stamp=(1130, 330, 150))
    if note:
        o += (f'<g transform="rotate(5 1050 560)"><rect x="880" y="470" width="340" height="190" fill="#ffe873" filter="url(#rough)"/>'
              f'<rect x="1000" y="456" width="100" height="32" fill="#fff" opacity=".55"/>'
              + T(1050, 580, note, fit(note, 52, 290), INK, HAND, 600, "middle") + '</g>')
    o += sat_doodle(1060, 190, 0.85, "#2a5db0")
    return o


def st_headline(c):
    a, b, note, small, label = c["a"], c["b"], c["note"], c["small"], c["label"]
    bg = ["#ffd400", "#ffffff", "#7fd1ff", "#ffffff"][c["n"] % 4]
    o = f'<rect width="{W}" height="{H}" fill="{bg}"/><rect x="0" y="0" width="{W}" height="86" fill="{INK}"/>'
    o += T(48, 58, small, fit(small, 38, 900), "#fff")
    o += T(W - 48, 58, label, 38, "#ffd400", anchor="end")
    if a:
        sa = fit(a, 150, 1180)
        o += T(44, 120 + sa, a, sa, INK, extra='letter-spacing="-6"')
    sb = fit(b, 290, 1180)
    o += T(36, 640, b, sb, RED, extra='letter-spacing="-12"')
    c["anchors"] = dict(box=(36, 640 - sb * 0.86, units(b) * sb - len(b) * 12, sb), stamp=(1150, 200, 150))
    if note:
        o += f'<g transform="rotate(-6 1000 300)">' + T(1230, 330, note, fit(note, 54, 420), INK, HAND, 600, "end") + '</g>'
        o += (f'<g transform="translate(1060,350) rotate(150)" filter="url(#rough)"><path d="M0 0 q60 -50 140 -20" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
              f'<path d="M118 -44 l24 24 l-32 12" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return o


def st_chat(c):
    a, b, note, small, chat = c["a"], c["b"], c["note"], c["small"], c["chat"]
    o = f'<rect width="{W}" height="{H}" fill="#e9e4da"/>'
    o += '<g transform="rotate(-4 330 380)" filter="url(#shadow)">'
    o += f'<rect x="80" y="20" width="500" height="760" rx="56" fill="{INK}"/>'
    o += '<rect x="98" y="38" width="464" height="724" rx="42" fill="#cfdce8"/><rect x="98" y="38" width="464" height="84" fill="#f6f6f6"/>'
    o += T(330, 94, "トーク", 30, INK, GOTHIC, 700, "middle")
    y, fs = 160, 25
    for row in chat[:4]:
        who, name, msg = (list(row) + ["", "", ""])[:3]
        lines = []
        for part in str(msg).split("\n"):
            while units(part) > 13:
                lines.append(part[:13])
                part = part[13:]
            lines.append(part)
        wmax = max(units(l) for l in lines) * fs + 40
        hh = len(lines) * fs * 1.35 + 26
        tx = 540 - wmax + 20 if who == "me" else 196
        ty = y + 40 if who == "me" else y + 56
        spans = "".join(f'<tspan x="{tx:.0f}" dy="{0 if i == 0 else fs * 1.35:.0f}">{esc(l)}</tspan>' for i, l in enumerate(lines))
        if who == "me":
            o += f'<rect x="{540 - wmax:.0f}" y="{y}" width="{wmax:.0f}" height="{hh:.0f}" rx="22" fill="#ffffff"/>'
            o += T(540 - wmax - 10, y + hh, "既読", 18, "#667", GOTHIC, 500, "end")
        else:
            o += f'<circle cx="140" cy="{y + 24}" r="24" fill="#8fa3b8"/>' + T(176, y + 8, name, 18, "#445", GOTHIC, 500)
            o += f'<rect x="176" y="{y + 16}" width="{wmax:.0f}" height="{hh:.0f}" rx="22" fill="#fff8d6"/>'
            hh += 16
        o += f'<text font-family="{GOTHIC}" font-size="{fs}" font-weight="500" fill="{INK}" y="{ty}">{spans}</text>'
        y += hh + 34
    o += '</g>'
    if a:
        o += T(660, 250, a, fit(a, 96, 560), INK)
    sb = fit(b, 150, 560)
    o += T(652, 420, b, sb, RED)
    c["anchors"] = dict(box=(652, 420 - sb * 0.86, units(b) * sb, sb), stamp=(1170, 120, 140))
    if note:
        sn = fit(note, 44, 540)
        o += f'<rect x="660" y="490" width="{units(note) * sn + 48:.0f}" height="76" fill="{INK}"/>' + T(684, 544, note, sn, "#fff")
    o += T(660, 650, small, fit(small, 30, 580), "#555", GOTHIC, 700)
    return o


def st_chalk(c):
    a, b, note, small = c["a"], c["b"], c["note"], c["small"]
    r = random.Random(c["n"])
    o = f'<rect width="{W}" height="{H}" fill="#7b5a3a"/><rect x="28" y="28" width="{W - 56}" height="{H - 100}" fill="#24463a"/>'
    for _ in range(7):
        x, y = r.uniform(80, 1100), r.uniform(80, 540)
        o += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r.uniform(120, 260):.0f}" ry="{r.uniform(30, 60):.0f}" fill="#fff" opacity=".05" transform="rotate({r.uniform(-15, 15):.0f} {x:.0f} {y:.0f})"/>'
    o += f'<rect x="0" y="{H - 72}" width="{W}" height="72" fill="#5c4128"/>'
    o += f'<rect x="900" y="{H - 64}" width="70" height="16" rx="6" fill="#f3f0e6"/><rect x="990" y="{H - 62}" width="50" height="14" rx="6" fill="#f4a3a3"/>'
    g = '<g filter="url(#chalk)">' + T(90, 110, small, fit(small, 34, 1000), "#f3f0e6", HAND, 600)
    if a:
        g += T(90, 270, a, fit(a, 120, 900), "#f3f0e6", HAND, 600)
    sb = fit(b, 190, 1000)
    g += T(90, 470, b, sb, "#ffe066", HAND, 600)
    g += f'<path d="M90 500 q{units(b) * sb / 2:.0f} 20 {units(b) * sb:.0f} -6" stroke="#ff8f8f" stroke-width="10" fill="none" stroke-linecap="round"/>'
    c["anchors"] = dict(box=(90, 470 - sb * 0.86, units(b) * sb, sb), stamp=None, pen="#ff9b9b", filt="chalk")
    if note:
        g += T(1180, 600, "→ " + note, fit("→ " + note, 48, 700), "#9fd3ff", HAND, 600, "end")
    return o + g + '</g>'


def st_manga(c):
    a, b, note, small = c["a"], c["b"], c["note"], c["small"]
    r = random.Random(7 + c["n"])
    cx, cy = 760, 380
    o = f'<rect width="{W}" height="{H}" fill="#fff"/>'
    for _ in range(150):
        ang = r.uniform(0, 2 * math.pi)
        r0, w = r.uniform(250, 420), r.uniform(2, 9)
        x1, y1 = cx + r0 * math.cos(ang), cy + r0 * .62 * math.sin(ang)
        x2, y2 = cx + 1400 * math.cos(ang), cy + 1400 * math.sin(ang)
        nx, ny = -math.sin(ang) * w, math.cos(ang) * w
        o += f'<path d="M{x1:.0f} {y1:.0f} L{x2 + nx:.0f} {y2 + ny:.0f} L{x2 - nx:.0f} {y2 - ny:.0f}z" fill="{INK}"/>'
    o += f'<rect x="0" y="560" width="{W}" height="160" fill="url(#dot)" opacity=".55"/>'
    o += f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="none" stroke="{INK}" stroke-width="12"/>'
    pts = []
    for i in range(36):
        ang = 2 * math.pi * i / 36
        rr = (1.0 if i % 2 == 0 else 0.82) * r.uniform(0.95, 1.05)
        pts.append(f"{cx + 470 * rr * math.cos(ang):.0f},{cy + 250 * rr * math.sin(ang):.0f}")
    o += f'<polygon points="{" ".join(pts)}" fill="#fff" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
    if a:
        o += T(cx, cy - 40, a, fit(a, 100, 640), INK, MANGA, 400, "middle")
    sb = fit(b, 170, 600)
    by = cy + (130 if a else 60)
    o += T(cx, by, b, sb, RED, MANGA, 400, "middle", extra=f'stroke="{INK}" stroke-width="6" paint-order="stroke"')
    c["anchors"] = dict(box=(cx - units(b) * sb / 2, by - sb * 0.86, units(b) * sb, sb), stamp=(1120, 560, 130))
    if note:
        o += f'<rect x="40" y="40" width="130" height="420" fill="#fff" stroke="{INK}" stroke-width="6"/>'
        o += T(105, 70, note, fit(note, 50, 380), INK, GOTHIC, 900, "start", extra='writing-mode="tb" glyph-orientation-vertical="0"')
    o += f'<rect x="40" y="{H - 130}" width="560" height="74" fill="{INK}"/>' + T(60, H - 78, small, fit(small, 34, 520), "#fff")
    return o


def st_paper(c):
    a, b, note, small, ctx = c["a"], c["b"], c["note"], c["small"], c["ctx"]
    o = f'<rect width="{W}" height="{H}" fill="#7a5a3c"/>'
    o += "".join(f'<path d="M0 {y} q640 {random.Random(y).uniform(-18, 18):.0f} {W} 0" stroke="#6a4c30" stroke-width="3" fill="none"/>' for y in range(20, H, 38))
    if ctx.get("series") == "EXAM":
        o += '<g transform="rotate(-3 430 370)" filter="url(#shadow)"><rect x="70" y="40" width="720" height="660" fill="#fbfaf5"/>'
        o += T(110, 110, "解答用紙", 44, INK, MINCHO, 900)
        o += f'<line x1="110" y1="132" x2="760" y2="132" stroke="{INK}" stroke-width="3"/>'
        q = "問1　" + (a + b)
        o += T(110, 220, q, fit(q, 38, 640), INK, MINCHO, 700)
        for i, lab in enumerate("アイウエ"):
            x = 160 + i * 150
            o += f'<ellipse cx="{x}" cy="320" rx="34" ry="44" fill="none" stroke="#c0392b" stroke-width="3"/>' + T(x, 334, lab, 34, "#c0392b", GOTHIC, 700, "middle")
        o += f'<ellipse cx="{160 + (c["n"] % 4) * 150}" cy="320" rx="30" ry="40" fill="#333" opacity=".85" filter="url(#rough)"/>'
        o += T(110, 470, "問2　……", 38, "#888", MINCHO, 700)
        o += red_circle(300, 560, 150, 70, 10) + T(290, 595, "?", 110, RED, HAND, 600, "middle") + '</g>'
    else:
        head = str(ctx.get("title", ""))
        sub = next((s.get("sub", "") for s in ctx.get("scenes", []) if s.get("kind") == "cover"), "")
        o += '<g transform="rotate(-2 420 370)" filter="url(#shadow)"><rect x="70" y="50" width="700" height="640" fill="#efe9da"/>'
        o += T(110, 120, ctx.get("kicker", ""), 30, "#555", MINCHO, 700)
        o += f'<line x1="110" y1="140" x2="730" y2="140" stroke="#555" stroke-width="2"/>'
        lines, cur = [], ""
        for ch in head.split("：")[0]:
            if units(cur + ch) > 9:
                lines.append(cur)
                cur = ""
            cur += ch
        lines.append(cur)
        for i, l in enumerate(lines[:3]):
            o += T(110, 240 + i * 92, l, 70, INK, MINCHO, 900)
        yy = 240 + min(len(lines), 3) * 92 - 20
        if sub:
            o += T(110, yy, sub, fit(sub, 30, 620), INK, MINCHO, 700)
        for i in range(4):
            o += f'<line x1="110" y1="{yy + 50 + i * 34}" x2="{730 - (i == 3) * 260}" y2="{yy + 50 + i * 34}" stroke="#aaa" stroke-width="10"/>'
        o += '</g><rect x="300" y="36" width="160" height="40" fill="#fff" opacity=".6" transform="rotate(-8 380 56)"/>'
    if a:
        o += T(1230, 260, a, fit(a, 110, 420), "#fff", GOTHIC, 900, "end", extra=f'stroke="{INK}" stroke-width="14" paint-order="stroke"')
    sb = fit(b, 150, 440)
    o += T(1230, 430, b, sb, "#ffd400", GOTHIC, 900, "end", extra=f'stroke="{INK}" stroke-width="16" paint-order="stroke"')
    c["anchors"] = dict(box=(1230 - units(b) * sb, 430 - sb * 0.86, units(b) * sb, sb), stamp=(680, 590, 150), circle=False)
    if note:
        o += T(1230, 540, note, fit(note, 44, 440), "#fff", HAND, 600, "end")
    o += T(1230, 650, small, fit(small, 28, 440), "#fff", GOTHIC, 700, "end")
    return o


def st_brush(c):
    a, b, note, small, label = c["a"], c["b"], c["note"], c["small"], c["label"]
    o = f'<rect width="{W}" height="{H}" fill="#f4efe2"/>'
    r = random.Random(3)
    for _ in range(90):
        x, y = r.uniform(0, W), r.uniform(0, H)
        o += f'<path d="M{x:.0f} {y:.0f} q{r.uniform(-30, 30):.0f} {r.uniform(-10, 10):.0f} {r.uniform(20, 60):.0f} {r.uniform(-6, 6):.0f}" stroke="#d9cfb8" stroke-width="1.5" fill="none"/>'
    big = b.rstrip("？?!！")
    q = b[len(big):]
    size = fit(big, 300, 760)
    o += T(60, 470, big, size, INK, BRUSH, 400)
    if q:
        o += T(60 + units(big) * size, 470, q, 200, INK, BRUSH, 400)
    if a:
        o += T(70, 120, a, fit(a, 56, 900), INK, MINCHO, 900)
    c["anchors"] = dict(box=(60, 470 - size * 0.86, units(big) * size + (100 if q else 0), size), stamp=(1100, 520, 200))
    line = small + ("　" + note if note else "")
    o += T(70, 640, line, fit(line, 34, 880), "#444", MINCHO, 700)
    o += '<g transform="translate(1180,110)">' + "".join(T(0, 40 + i * 46, ch, 40, INK, MINCHO, 700, "middle") for i, ch in enumerate(label)) + '</g>'
    return o


DRAW = {"note": st_note, "headline": st_headline, "chat": st_chat, "chalk": st_chalk, "manga": st_manga, "paper": st_paper, "brush": st_brush}


def brush_has(text):
    """毛筆の書体に、その字がすべてあるか（無い字はほかの書体で出て、ちぐはぐになる）"""
    try:
        import subprocess
        from PIL import ImageFont
        path = subprocess.run(["fc-match", "KouzanBrushFont", "--format=%{file}"], capture_output=True, text=True).stdout.strip()
        if "ouzan" not in path:
            return False
        f = ImageFont.truetype(path, 40)
        sig = lambda ch: (f.getmask(ch).getbbox(), bytes(f.getmask(ch)))
        tofu = sig("\u0378")   # 割り当ての無い字。無い字はこれと同じ形になる
        return all(ch in "？?!！" or sig(ch) != tofu for ch in text)
    except Exception:
        return False


# ---------- どの型にするか ----------
def order_in_series(ctx, vid):
    """同じシリーズの日本語の動画の中で、この動画が何本目か（公開日・番号・id の順）"""
    rows = []
    for p in sorted((ROOT / "video").glob("*/script.yaml")):
        try:
            c = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        if c.get("lang", "ja") != "ja" or c.get("series") != ctx.get("series"):
            continue
        rows.append((str(c.get("release") or ""), int(c.get("number") or 0), p.parent.name))
    if vid not in [r[2] for r in rows]:
        rows.append((str(ctx.get("release") or ""), int(ctx.get("number") or 0), vid))
    rows.sort()
    return [r[2] for r in rows].index(vid)


TEXT_WEIGHT = 1      # 文字の型の出やすさ
FIG_WEIGHT = 5       # 図解の型（その動画の図から描くもの）の出やすさ
GENERIC_WEIGHT = 1   # 図解の型（軌道・虫めがね。図の仕様が無くても描けるもの）の出やすさ
RECENT = 4           # 同じシリーズの直近この本数と、同じ型にしない
PARTS = [["circle", "stamp"], ["circle"], ["stamp"], ["circle", "stamp"], ["circle"], []]


def _ok_text(s, ctx):
    a, b = split_thumb(ctx)
    if s == "chat":
        return bool(ctx.get("thumb_chat"))
    if s == "brush":
        return len(b.rstrip("？?!！")) <= 4 and _brush_has(b)
    return True


_BRUSH = {}


def _brush_has(text):
    if text not in _BRUSH:
        _BRUSH[text] = brush_has(text)
    return _BRUSH[text]


def _seed(vid):
    import hashlib
    return int(hashlib.md5(("thumb:" + str(vid)).encode("utf-8")).hexdigest()[:8], 16)


def _choose(ctx, vid, hist):
    """1本分の組み合わせ（型・色・左右・部品）。hist は、それより前に公開する動画の組み合わせ"""
    import thumb_figs
    rng = random.Random(_seed(vid))
    figs = thumb_figs.load_figs(ctx, vid)
    ta, tb = split_thumb(ctx)
    thumb_figs.THUMB["text"] = ta + tb
    same = [h for h in hist if h["series"] == ctx.get("series")]
    if ctx.get("thumb_style") in DRAW or ctx.get("thumb_style") in thumb_figs.DRAW:
        style = ctx["thumb_style"]
    else:
        cand = {s: TEXT_WEIGHT for s in STYLES if _ok_text(s, ctx)}
        for s in thumb_figs.FIG_STYLES:
            if thumb_figs.can_draw(s, figs):
                if s in ("orbit", "scope"):
                    cand[s] = GENERIC_WEIGHT
                elif s in thumb_figs.PICTURE_STYLES:   # 絵の図から描く型をいちばん出やすく。見出しと中身が重なる図ほど
                    f = thumb_figs.best_illust({"figs": figs}, {"picture": None, "duo": 2, "koma3": 3}[s])
                    rel = min(thumb_figs.relevance(f), 3)
                    cand[s] = FIG_WEIGHT * 4 * (1 + rel) ** 2 if rel else FIG_WEIGHT
                else:   # サムネイルの文と中身が重なる図（同じ数字・言葉）ほど選ばれやすく
                    t = {"timeline": ("flow",), "bars": ("bar",), "tiles": ("cards",), "versus": ("split",), "koma": ("flow", "cards")}[s]
                    f = thumb_figs.first(figs, *t, need=1)
                    rel = min(thumb_figs.relevance(f) if f else 0, 3)
                    cand[s] = FIG_WEIGHT * (1 + rel) ** 2 if rel else 2
        pic = [k for k in cand if k in thumb_figs.PICTURE_STYLES]
        if pic:   # 絵の図がある動画は、いつも絵から描く（2026-12-10 佐藤さん「図解リッチに」）。直前と同じ型だけ避け、色・左右・部品・絵の中身で変える
            pool = {k: cand[k] for k in pic if not same or k != same[-1]["style"]} or {k: cand[k] for k in pic}
        else:
            recent = {h["style"] for h in same[-RECENT:]}
            day = {h["style"] for h in hist if h["release"] and h["release"] == str(ctx.get("release") or "")}
            pool = {s: w for s, w in cand.items() if s not in recent | day} or \
                   {s: w for s, w in cand.items() if not same or s != same[-1]["style"]} or cand
            if sum(1 for k in pool if k in thumb_figs.FIG_STYLES and k not in ("orbit", "scope")) >= 2:
                pool = {k: w for k, w in pool.items() if k not in ("orbit", "scope")}   # 図のある動画は、その図から描く
        keys = sorted(pool, key=lambda k: (-pool[k], k))
        style = rng.choices(keys, weights=[pool[k] for k in keys])[0]
    pals = [k for k in thumb_figs.PALETTES if k not in {h["pal"] for h in same[-2:]}]
    pal = rng.choice(pals)
    prev_parts = same[-1]["parts"] if same else None
    parts = ctx.get("thumb_parts")
    if parts is None:
        opts = [x for x in PARTS if x != prev_parts]
        parts = rng.choice(opts)
    return dict(series=ctx.get("series"), release=str(ctx.get("release") or ""), style=style, pal=pal,
                flip=rng.random() < 0.5, parts=list(parts), figs=figs, seed=_seed(vid))


def plan(ctx, vid):
    """この動画のサムネイルの組み合わせ。日本語の動画を公開の順に並べ、1本ずつ、直近と被らないように決めていく"""
    rows = []
    for p in sorted((ROOT / "video").glob("*/script.yaml")):
        if p.parent.name == vid:
            continue
        try:
            c = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        if c.get("lang", "ja") != "ja" or not c.get("series"):
            continue
        rows.append((str(c.get("release") or "9999"), str(c.get("series")), int(c.get("number") or 0), p.parent.name, c))
    rows.append((str(ctx.get("release") or "9999"), str(ctx.get("series")), int(ctx.get("number") or 0), vid, ctx))
    rows.sort(key=lambda r: r[:4])
    hist = []
    for *_, v, c in rows:
        ch = _choose(c, v, hist)
        if v == vid:
            return ch
        hist.append(ch)


def pick_style(ctx, vid):
    return plan(ctx, vid)["style"]


def make(ctx, vid, out_w=1920, out_h=1080):
    """サムネイルの SVG を返す"""
    import thumb_figs
    a, b = split_thumb(ctx)
    pl = plan(ctx, vid)
    style = pl["style"]
    thumb_figs.THUMB["text"] = a + b
    c = dict(a=a, b=b, note=str(ctx.get("thumb_note") or ""), small=small_line(ctx), chat=ctx.get("thumb_chat") or [],
             label=SERIES_LABEL.get(ctx.get("series"), ctx.get("series", "")), n=order_in_series(ctx, vid), ctx=ctx,
             pal=thumb_figs.PALETTES[pl["pal"]], flip=pl["flip"], figs=pl["figs"], rng=random.Random(pl["seed"]))
    body = (DRAW.get(style) or thumb_figs.DRAW[style])(c)
    an = c.get("anchors", {})
    parts = pl["parts"]
    if "circle" in parts:
        box = c.get("hi_box") or an.get("box")   # 図解の型は、図の中の目立たせたい所を囲む
        if box and an.get("circle", True):
            body += circle_box(box, an.get("pen", RED), 9, an.get("filt", "rough"))
    if "stamp" in parts and an.get("stamp"):
        x, y, size = an["stamp"]
        body += hanko(x, y, ctx.get("thumb_stamp") or STAMP.get(ctx.get("series"), c["label"]), size)
    return svg(body, out_w, out_h), style + "／" + pl["pal"] + ("／反転" if pl["flip"] else "") + "／" + ("+".join(parts) or "部品なし")
