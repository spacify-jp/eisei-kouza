#!/usr/bin/env python3
"""日本語の動画のサムネイル：図解の型（2026-12-10）。thumb_styles.py から呼ばれる。

佐藤さんの依頼：「サムネイルをもっと図解リッチに、クリエイティブに。毎回違うバージョンを。同じパターンだと飽きる」。
文字だけの型（thumb_styles.py の7つ）に、動画の図（figures/<id>.yaml）の中身を描き直した型を足す。
図に入れる事実は、その動画の図の仕様にあるものだけ（年・数字・見出しをそのまま使う。計算した数字や、新しい言葉は足さない）。

図解の型（使えるものから、直近と被らないように選ぶ。選び方は thumb_styles.pick）：
  timeline  年表（flow の図）。曲がる道に年のピン。いちばん新しい／人の印のピンを目立たせる
  bars      数字（bar の図）。巨大な棒グラフと数字、出どころ
  tiles     要点（cards の図）。机に散らばった付箋。1枚だけ色を変える
  versus    対比（split の図）。左右の色分けと真ん中の丸
  koma      コマ割り（flow か cards の図）。3コマのマンガ。sdb-course の標準図解「コマ割り」の考え方
  orbit     軌道の図（図の仕様が無くても使える）。地球の弧、衛星、観測の光、地上の印
  scope     衛星画像と虫めがね（図の仕様が無くても使える）。畑や街の区画を拡大

色の組（PALETTES）、文字の置き場（左右・上下の反転）、重ねる部品も、動画ごとに変える。
"""
import math
import random
import re
from pathlib import Path

import yaml

from thumb_styles import (ROOT, W, H, INK, RED, GOTHIC, MINCHO, HAND, MANGA, T, esc, fit, units, sat_doodle)

# 地・文字・目立たせる色・2つ目の色・紙（カードの地）
PALETTES = {
    "navy":   dict(bg="#12314f", ink="#ffffff", acc="#e0a21b", acc2="#6fc3ff", paper="#f7f3e8", line="#2c5680"),
    "cream":  dict(bg="#f6efe0", ink="#151515", acc="#d9261c", acc2="#1f5f99", paper="#ffffff", line="#d9cdb3"),
    "mint":   dict(bg="#d7efe2", ink="#10302a", acc="#ff5a36", acc2="#1b7f6a", paper="#ffffff", line="#a9d6bf"),
    "lemon":  dict(bg="#ffd400", ink="#151515", acc="#d9261c", acc2="#1f5f99", paper="#ffffff", line="#e6b800"),
    "night":  dict(bg="#141414", ink="#ffffff", acc="#ffd400", acc2="#ff6b8b", paper="#fdfaf2", line="#333333"),
    "sky":    dict(bg="#cfe8ff", ink="#0f2747", acc="#ff7a1a", acc2="#0f2747", paper="#ffffff", line="#a8d0f5"),
    "coral":  dict(bg="#ff7a5c", ink="#1a1a1a", acc="#12314f", acc2="#ffffff", paper="#fff6ea", line="#ff9a80"),
}


# ---------- 図の仕様を読む ----------
def load_figs(ctx, vid):
    """その動画の図の仕様（figures/<id>.yaml の figures）。台本の場面の image から、図のファイルを探す"""
    names = []
    for s in ctx.get("scenes", []) or []:
        m = re.match(r"figures/([^/]+)/", str(s.get("image", "")))
        if m and m.group(1) not in names:
            names.append(m.group(1))
    if vid not in names:
        names.append(vid)
    out = []
    for n in names:
        p = ROOT / "figures" / f"{n}.yaml"
        if not p.exists():
            continue
        try:
            d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        out += [f for f in d.get("figures", []) or [] if isinstance(f, dict)]
    return out


def _grams(t):
    t = str(t).replace(",", "")
    nums = set(re.findall(r"\d+(?:\.\d+)?", t))
    words = set(t[i:i + 2] for i in range(len(t) - 1) if not re.search(r"[ぁ-ゖ、。？！?!\s]", t[i:i + 2]))
    return nums | words


THUMB = {"text": ""}   # いま描いている動画のサムネイルの文（図を選ぶ手がかり）


def relevance(f, text=None):
    """図の中身と、サムネイルの文の重なり（数字と、ひらがなを含まない2字）"""
    text = THUMB["text"] if text is None else text
    if not text:
        return 0
    return len(_grams(text) & _grams(yaml.safe_dump(f, allow_unicode=True)))


def first(figs, *types, need=2):
    """その種類の図のうち、サムネイルの文といちばん重なるもの（同じなら先のもの）"""
    figs = sorted(figs, key=lambda f: -relevance(f))
    for f in figs:
        if f.get("type") in types:
            items = f.get("steps") or f.get("items") or []
            if f.get("type") == "split":
                if f.get("left") and f.get("right"):
                    return f
            elif len(items) >= need:
                return f
    return None


def can_draw(style, figs):
    ill = [f for f in figs if f.get("type") == "illust" and f.get("panels")]
    return {
        "picture": bool(ill),
        "duo": any(len(f["panels"]) >= 2 for f in ill),
        "koma3": any(len(f["panels"]) >= 3 for f in ill),
        "timeline": first(figs, "flow", need=3) is not None,
        "bars": bool((f := first(figs, "bar")) and all(isinstance(i.get("value"), (int, float)) for i in f["items"][:3])),
        "tiles": first(figs, "cards", need=3) is not None,
        "versus": first(figs, "split") is not None,
        "koma": first(figs, "flow", "cards", need=3) is not None,
        "orbit": True,
        "scope": True,
    }.get(style, False)


FIG_STYLES = ["picture", "duo", "koma3", "timeline", "bars", "tiles", "versus", "koma", "orbit", "scope"]
# 絵の図（type: illust）から描く型。2026-12-10 から、新しい動画の図はすべて illust なので、ふだんはこの3つと文字の型から選ばれる
PICTURE_STYLES = ["picture", "duo", "koma3"]


# ---------- 共通の部品 ----------
def clip(s, n):
    s = str(s or "")
    return s if units(s) <= n else s[: max(1, int(n) - 1)] + "…"


def outline(fill, stroke, sw):
    return f'stroke="{stroke}" stroke-width="{sw}" paint-order="stroke" stroke-linejoin="round"'


def headline(c, x, y_top, maxw, anchor="start", big=170, on_dark=None, bottom=H - 24):
    """a（小さい行）と b（いちばん大きい行）を置き、b の箱を anchors に残す。bottom を越えるときは小さくする"""
    p = c["pal"]
    for _ in range(12):
        lines = _b_lines(c["b"], big, maxw)
        sb = min(fit(l, big, maxw) for l in lines)
        sa = fit(c["a"], int(big * 0.55), maxw) if c["a"] else 0
        if y_top + (sa + 14 if sa else 0) + sb * 0.92 * len(lines) + sb * 0.15 <= bottom:
            break
        big = int(big * 0.9)
    dark = on_dark if on_dark is not None else p["ink"] == "#ffffff"
    col_a = p["ink"]
    col_b = p["acc"]
    st = outline(col_b, p["bg"], 14) if not dark else ""
    o, y = "", y_top
    if c["a"]:
        y += sa
        o += T(x, y, c["a"], sa, col_a, GOTHIC, 900, anchor, extra=st)
        y += 14
    for l in lines:
        y += sb * 0.92
        o += T(x, y, l, sb, col_b, GOTHIC, 900, anchor, extra=st + ' letter-spacing="-4"')
    wb = max(units(l) for l in lines) * sb
    bx = x if anchor == "start" else (x - wb if anchor == "end" else x - wb / 2)
    c["anchors"] = dict(box=(bx, y - sb * 0.86 * len(lines) - (len(lines) - 1) * sb * 0.06, wb, sb * len(lines)))
    return o, y


def _b_lines(b, big, maxw):
    """b が1行で小さくなりすぎるときは2行に"""
    if fit(b, big, maxw) < big * 0.72 and len(b) >= 6:
        import thumb_styles
        b1, b2 = thumb_styles.split_thumb({"thumb": b})
        if b1:
            return [b1, b2]
    return [b]


def tag(c, x, y, anchor="start"):
    """左上か右下の小さな帯（シリーズと講座の名前）"""
    p, s = c["pal"], c["small"]
    if not s:
        return ""
    fs = fit(s, 28, 620)
    w = units(s) * fs + 36
    bx = x if anchor == "start" else x - w
    return (f'<rect x="{bx:.0f}" y="{y - fs - 10:.0f}" width="{w:.0f}" height="{fs + 22:.0f}" fill="{p["ink"]}"/>'
            + T(bx + 18, y, s, fs, p["bg"], GOTHIC, 800))


def note_bubble(c, x, y, rot=-4):
    """手書きのひとこと（吹き出し）"""
    n = c["note"]
    if not n:
        return ""
    p = c["pal"]
    fs = fit(n, 46, 420)
    w = units(n) * fs + 60
    return (f'<g transform="rotate({rot} {x} {y})"><path d="M{x - w / 2:.0f} {y - 46} h{w:.0f} v84 h-{w * 0.62:.0f} l-26 34 l4 -34 h-{w * 0.38 - 22:.0f} z" '
            f'fill="{p["paper"]}" stroke="{INK}" stroke-width="5" stroke-linejoin="round" filter="url(#rough)"/>'
            + T(x, y + 12, n, fs, INK, HAND, 600, "middle") + '</g>')


def icon(kind, x, y, s, color):
    """線画の小さな絵（人・地球・建物・書類・衛星）"""
    st = f'fill="none" stroke="{color}" stroke-width="{6 / s:.1f}" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "satellite":
        return sat_doodle(x, y, s * 0.55, color)
    g = {
        "human": f'<circle cx="0" cy="-34" r="22" {st}/><path d="M-40 40 q0 -46 40 -46 q40 0 40 46" {st}/>',
        "earth": f'<circle r="46" {st}/><ellipse rx="20" ry="46" {st}/><path d="M-46 0 h92 M-40 -22 h80 M-40 22 h80" {st}/>',
        "doc": f'<path d="M-30 -42 h44 l18 18 v66 h-62 z M14 -42 v18 h18" {st}/><path d="M-18 -6 h36 M-18 10 h36 M-18 26 h24" {st}/>',
        "build": f'<path d="M-40 44 v-60 l40 -28 l40 28 v60 z" {st}/><path d="M-18 44 v-24 h36 v24 M-20 -8 h10 M10 -8 h10" {st}/>',
        "bulb": f'<path d="M-24 6 a32 32 0 1 1 48 0 q-10 10 -10 22 h-28 q0 -12 -10 -22 z M-12 40 h24" {st}/>',
    }.get(kind, "")
    return f'<g transform="translate({x},{y}) scale({s})" filter="url(#rough)">{g}</g>'


ICONS_BY_ROLE = {"human": "human", "satellite": "satellite"}
ICON_CYCLE = ["satellite", "doc", "earth", "build", "human"]


# ---------- 図解の型 ----------
def st_timeline(c):
    """年表：曲がる道に年のピン"""
    p, r = c["pal"], c["rng"]
    f = first(c["figs"], "flow", need=3)
    steps = f["steps"]
    if len(steps) > 5:   # 最初・最後・人の印を残して5つに
        keep = {0, len(steps) - 1} | {i for i, s in enumerate(steps) if s.get("who") or s.get("role")}
        rest = [i for i in range(len(steps)) if i not in keep]
        while len(keep) < 5 and rest:
            keep.add(rest.pop(len(rest) // 2))
        steps = [steps[i] for i in sorted(keep)][:5]
    hi = next((i for i, s in enumerate(steps) if s.get("who") or s.get("role")), len(steps) - 1)
    flip = c["flip"]
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    # 道（下の左から右上へ、S字に）
    pts = [(80, 640), (420, 690), (560, 470), (860, 520), (1010, 330), (1220, 300)]
    if flip:   # 時間は左から右のまま。道を上に、文字を下に
        pts = [(80, 250), (420, 200), (560, 370), (860, 330), (1010, 260), (1200, 230)]
    d = f"M{pts[0][0]} {pts[0][1]} C{pts[1][0]} {pts[1][1]} {pts[2][0] - 120} {pts[2][1] + 60} {pts[2][0]} {pts[2][1]} S{pts[3][0]} {pts[3][1] + 40} {pts[4][0]} {pts[4][1]} S{pts[5][0] - 60} {pts[5][1]} {pts[5][0]} {pts[5][1]}"
    o += f'<path d="{d}" fill="none" stroke="{p["line"]}" stroke-width="84" stroke-linecap="round"/>'
    o += f'<path d="{d}" fill="none" stroke="{p["paper"]}" stroke-width="6" stroke-dasharray="26 22" stroke-linecap="round"/>'
    # ピンの位置（道の上を等間隔に近く）
    n = len(steps)
    o_pins = ""
    path_pts = []
    for k in range(n):
        t = k / max(n - 1, 1)
        # 折れ線で近似した道の点
        seg = t * (len(pts) - 1)
        i = min(int(seg), len(pts) - 2)
        u = seg - i
        x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u
        y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u - 10
        path_pts.append((x, y))
    for k, (s, (x, y)) in enumerate(zip(steps, path_pts)):
        big = k == hi
        col = p["acc"] if big else p["paper"]
        tcol = INK if (not big or p["acc"] in ("#ffffff", "#ffd400", "#e0a21b")) else "#ffffff"
        yr = clip(s.get("title", ""), 7)
        fs = 44 if big else 32
        wpin = max(units(yr) * fs + 34, 90)
        hp = fs + 30
        py = y - hp - 34
        x = min(max(x, wpin / 2 + 24), W - wpin / 2 - 24)
        o_pins += (f'<g filter="url(#shadow)"><path d="M{x - wpin / 2:.0f} {py:.0f} h{wpin:.0f} v{hp:.0f} h-{wpin / 2 - 14:.0f} l-14 22 l-14 -22 h-{wpin / 2 - 14:.0f} z" '
                   f'fill="{col}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/></g>'
                   + T(x, py + hp - 15, yr, fs, tcol, GOTHIC, 900, "middle")
                   + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{12 if big else 8}" fill="{INK}"/>')
        if big:
            txt = clip(re.sub(r"（.*?）", "", str(s.get("text", ""))), 15)
            ft = fit(txt, 34, 380)
            tx = min(max(x, 40 + units(txt) * ft / 2), W - 40 - units(txt) * ft / 2)
            o_pins += T(tx, y + 62 if not flip else py - 24, txt, ft, p["ink"] if p["ink"] != "#ffffff" else "#ffffff", GOTHIC, 900, "middle",
                        extra=outline("", p["bg"], 10))
            c["hi_box"] = (x - wpin / 2, py, wpin, hp)
    o += o_pins
    if not flip:
        h, _ = headline(c, 60, 40, 700, "start", 160)
        c["anchors"]["stamp"] = (W - 150, H - 140, 130)
    else:
        h, _ = headline(c, 60, 410 if c["a"] else 450, 1160, "start", 150)
        c["anchors"]["stamp"] = (W - 150, H - 150, 140)
    o += h
    o += note_bubble(c, W - 280, H - 260 if not flip else 90, -3) if c["note"] else ""
    return o


def st_bars(c):
    """数字：巨大な棒グラフ"""
    p, r = c["pal"], c["rng"]
    f = first(c["figs"], "bar")
    items = f["items"][:3]
    vmax = max(float(i["value"]) for i in items) or 1
    flip = c["flip"]
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    # 方眼
    o += "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{p["line"]}" stroke-width="2"/>' for y in range(40, H, 60))
    gx0 = 640 if not flip else 60
    gw = 580
    base = H - 90
    top = 230
    n = len(items)
    bw = gw / n * 0.62
    unit = f.get("unit", "")
    vals = [float(i["value"]) for i in items]
    hi = vals.index(max(vals))
    # 矢印は「前と後」の比べ（ラベルが年・前後）で、増えているときだけ。会社どうしの比べには付けない
    trend = all(b > a for a, b in zip(vals, vals[1:])) and all(re.search(r"年|前|後|ころ|から|実績|目標|以前|以降", str(i.get("label", ""))) for i in items)
    for k, it in enumerate(items):
        v = float(it["value"])
        hgt = max(26, (base - top) * (v / vmax) ** 0.9)
        x = gx0 + gw / n * (k + 0.19)
        last = k == hi
        col = p["acc"] if last else p["paper"]
        o += (f'<rect x="{x:.0f}" y="{base - hgt:.0f}" width="{bw:.0f}" height="{hgt:.0f}" fill="{col}" stroke="{INK}" stroke-width="6" '
              f'filter="url(#rough)"/>')
        val = f'{it["value"]:,}' if isinstance(it["value"], int) else f'{it["value"]}'
        fs = fit(val, 92 if last else 64, bw + 120)
        o += T(x + bw / 2, base - hgt - 18, val, fs, p["ink"], GOTHIC, 900, "middle", extra=outline("", p["bg"], 10))
        lab = clip(re.sub(r"（.*?）", "", str(it.get("label", ""))), 10)
        o += T(x + bw / 2, base + 46, lab, fit(lab, 28, gw / n - 10), p["ink"], GOTHIC, 800, "middle")
        if last:
            c["hi_box"] = (x - 40, base - hgt - 18 - fs * 0.9, bw + 80, fs)
    o += f'<line x1="{gx0 - 10}" y1="{base}" x2="{gx0 + gw}" y2="{base}" stroke="{INK if p["ink"] != "#ffffff" else "#ffffff"}" stroke-width="8"/>'
    if n >= 2 and trend:   # 上向きの矢印（手描き）
        ax = gx0 + gw / n * 0.6
        o += (f'<path d="M{ax:.0f} {base - 150:.0f} q{gw * 0.12:.0f} -170 {gw * 0.3:.0f} -220" fill="none" stroke="{p["acc2"]}" stroke-width="12" '
              f'stroke-linecap="round" filter="url(#rough)"/>'
              f'<path d="M{ax + gw * 0.3 - 44:.0f} {base - 380:.0f} l44 -10 l-18 42" fill="none" stroke="{p["acc2"]}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>')
    if unit:
        o += T(gx0 - 10, base + 84, f"単位：{unit}", 22, p["ink"], GOTHIC, 700, extra='opacity=".8"')
    hx = W - 60 if flip else 60
    h, y = headline(c, hx, 70, 560, "end" if flip else "start", 170)
    o += h
    src = f.get("source", "")
    if src:
        s = "出典：" + clip(src, 40)
        o += T(60 if not flip else W - 60, H - 30, s, fit(s, 22, 560), p["ink"], GOTHIC, 500, "start" if not flip else "end", extra='opacity=".8"')
    c["anchors"]["stamp"] = ((W - 160) if flip else 160, y + 150, 140)
    if c["note"]:
        o += note_bubble(c, (W - 300) if flip else 300, y + 130, -4)
        c["anchors"]["stamp"] = ((W - 560) if flip else 560, y + 150, 120)
    return o


def st_tiles(c):
    """要点：机に散らばった付箋"""
    p, r = c["pal"], c["rng"]
    f = first(c["figs"], "cards", need=3)
    items = f["items"][:4]
    hi = next((i for i, it in enumerate(items) if it.get("role") == "human"), r.randrange(len(items)))
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    o += f'<rect x="0" y="{H - 200}" width="{W}" height="200" fill="{p["line"]}" opacity=".5"/>'
    flip = c["flip"]
    x0 = 640 if not flip else 30
    slots = [(x0, 50), (x0 + 310, 90), (x0 + 10, 370), (x0 + 330, 390)]
    for k, it in enumerate(items):
        x, y = slots[k]
        rot = r.uniform(-7, 7)
        big = k == hi
        col = p["acc"] if big else p["paper"]
        tc = "#ffffff" if big and p["acc"] not in ("#ffffff", "#ffd400", "#e0a21b") else INK
        title = re.sub(r"（.*?）", "", str(it.get("title", "")))
        o += (f'<g transform="rotate({rot:.1f} {x + 150} {y + 120})" filter="url(#shadow)">'
              f'<rect x="{x}" y="{y}" width="280" height="250" fill="{col}" stroke="{INK}" stroke-width="5"/>'
              f'<rect x="{x + 100}" y="{y - 18}" width="80" height="34" fill="#ffffff" opacity=".6"/>'
              + icon(ICONS_BY_ROLE.get(it.get("role"), ICON_CYCLE[(k + c["n"]) % len(ICON_CYCLE)]), x + 140, y + 90, 0.9, tc)
              + T(x + 140, y + 200, clip(title, 8), fit(clip(title, 8), 46, 250), tc, GOTHIC, 900, "middle") + '</g>')
        if big:
            c["hi_box"] = (x, y, 280, 250)
    hx = W - 50 if flip else 50
    h, y = headline(c, hx, 60, 560, "end" if flip else "start", 170)
    o += h
    o += tag(c, 50 if not flip else W - 50, H - 40, "start" if not flip else "end")
    c["anchors"]["stamp"] = ((W - 150) if flip else 150, min(y + 150, H - 200), 130)
    if c["note"]:
        o += note_bubble(c, (W - 300) if flip else 300, min(y + 120, H - 220), 4)
        c["anchors"]["stamp"] = ((W - 520) if flip else 520, min(y + 150, H - 200), 110)
    return o


def st_versus(c):
    """対比：左右の色分け"""
    p = c["pal"]
    f = first(c["figs"], "split")
    L, R = f["left"], f["right"]
    link = str(f.get("link") or "VS")
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    o += f'<path d="M0 250 H700 L580 {H} H0 Z" fill="{p["paper"]}"/>'
    o += f'<path d="M700 250 H{W} V{H} H580 Z" fill="{p["acc2"]}"/>'
    o += f'<path d="M700 250 L580 {H}" stroke="{INK}" stroke-width="10"/>'
    tl, tr = clip(L.get("title", ""), 10), clip(R.get("title", ""), 10)
    fl, fr = fit(tl, 64, 470), fit(tr, 64, 470)
    o += T(50, 350, tl, fl, INK, GOTHIC, 900)
    o += T(W - 50, 350, tr, fr, "#ffffff", GOTHIC, 900, "end", extra=outline("", INK, 8))
    short = lambda x: clip(re.sub(r"（.*?）|\(.*?\)", "", str(x)), 15)
    il = [short(x) for x in (L.get("items") or [])[:2]]
    ir = [short(x) for x in (R.get("items") or [])[:2]]
    for k, s in enumerate(il):
        o += T(60, 440 + k * 70, "・" + s, fit(s, 34, 470), INK, GOTHIC, 700)
    for k, s in enumerate(ir):
        o += T(W - 60, 440 + k * 70, s, fit(s, 34, 500), "#ffffff", GOTHIC, 700, "end", extra=outline("", INK, 6))
    o += icon(ICONS_BY_ROLE.get(L.get("role"), "human"), 470, 600, 1.1, INK)
    o += icon(ICONS_BY_ROLE.get(R.get("role"), "satellite"), 790, 600, 1.1, "#ffffff")
    o += (f'<g filter="url(#shadow)"><circle cx="640" cy="330" r="74" fill="{p["acc"]}" stroke="{INK}" stroke-width="8"/></g>'
          + T(640, 330 + fit(link, 70, 110) * 0.36, link, fit(link, 70, 110), INK if p["acc"] != "#d9261c" else "#ffffff", GOTHIC, 900, "middle"))
    c["hi_box"] = (566, 256, 148, 148)
    h, y = headline(c, 50, 20, 1180, "start", 120, on_dark=p["ink"] == "#ffffff")
    o += h
    c["anchors"]["stamp"] = (W - 120, 130, 120)
    return o


def st_koma(c):
    """コマ割り：3コマのマンガ"""
    p, r = c["pal"], c["rng"]
    f = first(c["figs"], "flow", "cards", need=3)
    rows = f.get("steps") or f.get("items")
    pick = [rows[0], rows[len(rows) // 2], rows[-1]] if len(rows) > 3 else rows[:3]
    o = f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
    flip = c["flip"]
    # コマの形（大きさの違う3つ。最後のコマが大きい）
    if not flip:
        panels = [(24, 24, 400, 330), (24, 366, 400, 330), (436, 24, 820, 672)]
    else:
        panels = [(856, 24, 400, 330), (856, 366, 400, 330), (24, 24, 820, 672)]
    for k, (x, y, w, h) in enumerate(panels):
        it = pick[k]
        last = k == 2
        bg = p["bg"] if last else ("#ffffff" if k == 0 else p["paper"])
        o += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}" stroke="{INK}" stroke-width="10"/>'
        if not last:
            o += f'<rect x="{x + 5}" y="{y + h - 90}" width="{w - 10}" height="85" fill="url(#dot)" opacity=".25"/>'
            kind = ICONS_BY_ROLE.get(it.get("role") or it.get("who"), ICON_CYCLE[(k * 2 + c["n"]) % len(ICON_CYCLE)])
            o += icon(kind, x + w - 110, y + h / 2 + 30, 1.25, INK)
            t1 = clip(re.sub(r"（.*?）", "", str(it.get("title", ""))), 7)
            o += (f'<path d="M{x + 24} {y + 26} h{min(units(t1) * 50 + 40, w - 40):.0f} v84 h-{min(units(t1) * 50 + 40, w - 40) - 60:.0f} l-26 30 l2 -30 h-34 z" '
                  f'fill="#ffffff" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
                  + T(x + 44, y + 88, t1, fit(t1, 50, w - 90), INK, GOTHIC, 900))
            t2 = clip(it.get("text", ""), 12)
            o += T(x + 24, y + h - 34, t2, fit(t2, 28, w - 48), INK, GOTHIC, 800)
            o += T(x + w - 20, y + 44, "①②"[k], 40, RED, GOTHIC, 900, "end")
    x, y, w, h = panels[2]
    # 3コマ目：集中線と答えの見出し
    cx, cy = x + w / 2, y + h / 2 + 40
    lines = ""
    for _ in range(70):
        ang = r.uniform(0, 2 * math.pi)
        r0 = r.uniform(250, 330)
        wd = r.uniform(2, 7)
        x1, y1 = cx + r0 * math.cos(ang), cy + r0 * 0.75 * math.sin(ang)
        x2, y2 = cx + 900 * math.cos(ang), cy + 900 * math.sin(ang)
        nx, ny = -math.sin(ang) * wd, math.cos(ang) * wd
        lines += f'<path d="M{x1:.0f} {y1:.0f} L{x2 + nx:.0f} {y2 + ny:.0f} L{x2 - nx:.0f} {y2 - ny:.0f}z"/>'
    lc = "#ffffff" if p["ink"] == "#ffffff" else INK
    o += f'<clipPath id="k3"><rect x="{x + 5}" y="{y + 5}" width="{w - 10}" height="{h - 10}"/></clipPath><g clip-path="url(#k3)" fill="{lc}" opacity=".35">{lines}</g>'
    o += T(x + w - 24, y + 50, "③", 40, RED, GOTHIC, 900, "end")
    h2, yy = headline(c, cx, y + 150, w - 90, "middle", 150)
    o += h2
    last = pick[2]
    t3 = clip(re.sub(r"（.*?）", "", str(last.get("title", ""))), 9)
    o += (f'<rect x="{cx - 260:.0f}" y="{yy + 40:.0f}" width="520" height="86" fill="{p["paper"]}" stroke="{INK}" stroke-width="6" transform="rotate(-2 {cx} {yy + 80})"/>'
          + T(cx, yy + 102, t3, fit(t3, 52, 480), INK, GOTHIC, 900, "middle"))
    c["hi_box"] = (cx - 250, yy + 44, 500, 80)
    c["anchors"]["stamp"] = (x + 110, y + 110, 130)
    if c["note"]:
        o += T(x + 40, y + h - 40, c["note"], fit(c["note"], 40, w - 300), lc, HAND, 600)
    return o


def st_orbit(c):
    """軌道の図：地球の弧、衛星、観測の光"""
    p, r = c["pal"], c["rng"]
    flip = c["flip"]
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    for _ in range(26):   # 小さな点（星の代わりに、紙の上の点）
        o += f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, 380):.0f}" r="{r.uniform(1.5, 3.5):.1f}" fill="{p["ink"]}" opacity=".25"/>'
    ex = 900 if not flip else 380
    # 地球の弧と、軌道の点線
    o += f'<circle cx="{ex}" cy="{H + 760}" r="1000" fill="{p["acc2"]}" stroke="{INK}" stroke-width="8"/>'
    o += f'<path d="M{ex - 700} {H - 30} q300 -60 520 -20 q120 20 260 -30" fill="none" stroke="{p["paper"]}" stroke-width="16" stroke-linecap="round" opacity=".55"/>'
    o += f'<circle cx="{ex}" cy="{H + 760}" r="1180" fill="none" stroke="{p["ink"]}" stroke-width="4" stroke-dasharray="4 18" stroke-linecap="round" opacity=".6"/>'
    sx, sy = (ex + 180, 190) if not flip else (ex - 180, 190)
    gx, gy = sx - 60 if not flip else sx + 60, H - 70
    # 観測の光（三角）
    o += f'<path d="M{sx} {sy + 30} L{gx - 130} {gy} L{gx + 130} {gy} Z" fill="{p["acc"]}" opacity=".35"/>'
    o += f'<path d="M{sx} {sy + 30} L{gx - 130} {gy} M{sx} {sy + 30} L{gx + 130} {gy}" stroke="{p["acc"]}" stroke-width="5" stroke-dasharray="14 10"/>'
    o += f'<ellipse cx="{gx}" cy="{gy}" rx="140" ry="26" fill="{p["acc"]}" stroke="{INK}" stroke-width="5"/>'
    o += sat_doodle(sx, sy, 1.0, p["ink"])
    hx = 60 if not flip else W - 60
    h, y = headline(c, hx, 60, 660, "start" if not flip else "end", 180)
    o += h
    o += tag(c, hx, H - 40, "start" if not flip else "end")
    c["hi_box"] = (gx - 150, gy - 40, 300, 80)
    c["anchors"]["stamp"] = ((hx + 80) if not flip else (hx - 80), y + 120, 120)
    if c["note"]:
        o += note_bubble(c, (hx + 380) if not flip else (hx - 380), y + 100, -3)
    return o


def st_scope(c):
    """衛星画像と虫めがね：区画の模様を拡大"""
    p, r = c["pal"], c["rng"]
    flip = c["flip"]
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    x0 = 520 if not flip else 0
    cols = ["#7fb069", "#a7c957", "#d4a373", "#6a994e", "#bc8a5f", "#cfd8dc", "#90a955"]
    cells = ""
    for i in range(14):
        for j in range(15):
            cells += f'<rect x="{x0 + i * 56}" y="{j * 50}" width="56" height="50" fill="{r.choice(cols)}"/>'
    cells += f'<path d="M{x0} {r.uniform(200, 500):.0f} q300 {r.uniform(-120, 120):.0f} 760 {r.uniform(-80, 80):.0f}" stroke="#4f86c6" stroke-width="30" fill="none"/>'
    cells += f'<path d="M{x0 + r.uniform(100, 600):.0f} 0 l{r.uniform(-60, 60):.0f} {H}" stroke="#eeeeee" stroke-width="14" fill="none"/>'
    o += f'<g opacity=".95">{cells}</g>'
    o += "".join(f'<line x1="{x0}" y1="{y}" x2="{x0 + 760}" y2="{y}" stroke="#000" stroke-width="1" opacity=".15"/>' for y in range(0, H, 50))
    # 虫めがね
    lx, ly, lr = (x0 + 330, 330, 190)
    big = ""
    for i in range(6):
        for j in range(6):
            big += f'<rect x="{lx - lr + i * 64}" y="{ly - lr + j * 64}" width="64" height="64" fill="{r.choice(cols)}" stroke="#00000022"/>'
    o += (f'<clipPath id="lens"><circle cx="{lx}" cy="{ly}" r="{lr}"/></clipPath><g clip-path="url(#lens)">{big}</g>'
          f'<circle cx="{lx}" cy="{ly}" r="{lr}" fill="none" stroke="{INK}" stroke-width="22"/>'
          f'<circle cx="{lx}" cy="{ly}" r="{lr + 11}" fill="none" stroke="{p["paper"]}" stroke-width="4"/>'
          f'<path d="M{lx + lr * .72:.0f} {ly + lr * .72:.0f} l150 150" stroke="{INK}" stroke-width="44" stroke-linecap="round"/>'
          f'<path d="M{lx - lr * .6:.0f} {ly - lr * .3:.0f} q30 -90 120 -110" stroke="#ffffff" stroke-width="12" fill="none" stroke-linecap="round" opacity=".7"/>')
    q = "？"
    o += T(lx, ly + 70, q, 200, "#ffffff", GOTHIC, 900, "middle", extra=outline("", INK, 14))
    c["hi_box"] = (lx - lr, ly - lr, lr * 2, lr * 2)
    hx = 50 if not flip else W - 50
    o += (f'<rect x="{0 if not flip else 760}" y="0" width="520" height="{H}" fill="{p["bg"]}"/>' if True else "")
    h, y = headline(c, hx, 70, 470, "start" if not flip else "end", 190)
    o += h
    o += tag(c, hx, H - 40, "start" if not flip else "end")
    c["anchors"]["stamp"] = ((hx + 90) if not flip else (hx - 90), min(y + 130, H - 200), 130)
    if c["note"]:
        o += note_bubble(c, (hx + 300) if not flip else (hx - 300), min(y + 110, H - 230), 3)
    return o


def best_illust(c, n_panels=None):
    figs = [f for f in c["figs"] if f.get("type") == "illust" and f.get("panels")]
    if n_panels in (2, 3):   # 2枚の型は、4コマの図の先頭2枚でもよい。見出しと中身が重なる図を先に
        figs = [f for f in figs if len(f["panels"]) >= n_panels]
    return sorted(figs, key=lambda f: (-relevance(f), len(f["panels"]) != (n_panels or len(f["panels"]))))[0]


def _panel(p, x, y, w, h, uid, seed):
    import illust
    return (f'<rect x="{x - 6}" y="{y - 6}" width="{w + 12}" height="{h + 12}" rx="22" fill="{INK}"/>'
            + illust.panel_svg(p, x, y, w, h, uid, seed))


def st_picture(c):
    """絵の図の1枚を大きく描き、見出しを横に"""
    p, r = c["pal"], c["rng"]
    f = best_illust(c)
    panels = f["panels"]
    pn = max(panels, key=lambda q: len(q.get("art") or []) + relevance(q) * 3)
    flip = c["flip"]
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    if units(c["b"]) * 150 > 560:   # 見出しが長いときは、上に横いっぱいに置き、絵を下に（絵の縦横の比はそのまま）
        if len(panels) >= 2:
            return st_duo(c)
        h, y = headline(c, 40, 16, 1200, "start", 130, bottom=260)
        top = max(int(y) + 30, 240)
        ph = H - top - 30
        pw = min(int(ph * 1.45), 1208)
        px = (W - pw) // 2 + (180 if not flip else -180)
        o += _panel(pn, px, top, pw, ph, "tp", c["n"] + 1) + h
        c["anchors"]["stamp"] = ((px - 120) if not flip else (px + pw + 120), top + ph / 2, 140)
        if c["note"]:
            o += note_bubble(c, (px - 190) if not flip else (px + pw + 190), top + 80, -4)
        return o
    px = 520 if not flip else 30
    o += f'<g transform="rotate({1.5 if not flip else -1.5} {px + 365} 360)">' + _panel(pn, px, 40, 730, 640, "tp", c["n"] + 1) + '</g>'
    hx = 40 if not flip else W - 40
    h, y = headline(c, hx, 60, 450, "start" if not flip else "end", 160)
    o += h
    o += tag(c, hx, H - 40, "start" if not flip else "end")
    c["anchors"]["stamp"] = ((hx + 110) if not flip else (hx - 110), min(y + 140, H - 190), 130)
    if c["note"]:
        o += note_bubble(c, (hx + 300) if not flip else (hx - 300), min(y + 110, H - 230), -3)
        c["anchors"]["stamp"] = ((hx + 90) if not flip else (hx - 90), min(y + 260, H - 150), 110)
    return o


def st_duo(c):
    """絵の図の2枚を並べ（比べる）、見出しを上に"""
    p = c["pal"]
    f = best_illust(c, 2)
    a_, b_ = f["panels"][:2]
    o = f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>'
    h, y = headline(c, 40, 16, 1200, "start", 120, bottom=250)
    o += h
    top = max(int(y) + 30, 230)
    ph = H - top - 30
    o += _panel(a_, 36, top, 585, ph, "da", 2) + _panel(b_, 659, top, 585, ph, "db", 3)
    for q, x in ((a_, 36), (b_, 659)):   # 何の絵かが分かるよう、コマの名前を下に
        cap = str(q.get("caption") or "")
        if cap:
            fs = min(34, 540 / max(units(cap), 1))
            cw = units(cap) * fs + 36
            o += (f'<rect x="{x + 292 - cw / 2:.0f}" y="{top + ph - fs - 30:.0f}" width="{cw:.0f}" height="{fs + 22:.0f}" rx="12" fill="{INK}"/>'
                  + T(x + 292, top + ph - 26, cap, fs, "#ffffff", GOTHIC, 800, "middle"))
    link = str(f.get("between") or "VS")
    o += (f'<g filter="url(#shadow)"><circle cx="640" cy="{top + ph / 2:.0f}" r="56" fill="{p["acc"]}" stroke="{INK}" stroke-width="8"/></g>'
          + T(640, top + ph / 2 + 22, link, 60 if len(link) <= 2 else 36, INK if p["acc"] not in ("#d9261c",) else "#ffffff", GOTHIC, 900, "middle"))
    c["hi_box"] = (584, top + ph / 2 - 56, 112, 112)
    c["anchors"]["stamp"] = (W - 110, 110, 120)
    return o


def st_koma3(c):
    """絵の図の3枚をマンガのコマ割りに。最後のコマを大きく"""
    p = c["pal"]
    f = best_illust(c, 3)
    ps = f["panels"][:3]
    flip = c["flip"]
    o = f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
    if not flip:
        small = [(24, 24, 400, 326), (24, 370, 400, 326)]
        bigp = (446, 24, 810, 672)
    else:
        small = [(856, 24, 400, 326), (856, 370, 400, 326)]
        bigp = (24, 24, 810, 672)
    for k, (x, y, w, h) in enumerate(small):
        o += _panel(ps[k], x, y, w, h, f"k{k}", k + 2)
        o += f'<circle cx="{x + 30}" cy="{y + 30}" r="22" fill="{RED}" stroke="#ffffff" stroke-width="4"/>' + T(x + 30, y + 41, str(k + 1), 30, "#ffffff", GOTHIC, 900, "middle")
    x, y, w, h = bigp
    o += _panel(ps[2], x, y, w, h, "k2", 5)
    o += f'<rect x="{x}" y="{y}" width="{w}" height="250" fill="{p["bg"]}" opacity=".9"/>'
    hh, yy = headline(c, x + 30, y + 10, w - 60, "start", 130, bottom=y + 245)
    o += hh
    c["anchors"]["stamp"] = (x + w - 90, y + h - 90, 120)
    return o


DRAW = {"picture": st_picture, "duo": st_duo, "koma3": st_koma3, "timeline": st_timeline, "bars": st_bars, "tiles": st_tiles, "versus": st_versus,
        "koma": st_koma, "orbit": st_orbit, "scope": st_scope}
