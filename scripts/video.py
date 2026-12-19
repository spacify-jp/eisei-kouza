#!/usr/bin/env python3
"""講義動画とユースケース解説動画を作る。

使い方：
  python scripts/video.py <動画のid>            video/<id>/script.yaml から動画を作る
  python scripts/video.py <動画のid> --slides   スライドの画像だけ作る（確認用）
  python scripts/video.py <動画のid> --thumb    サムネイルだけ作り直す（投稿済みの動画の改善用）

必要なもの：
  - ffmpeg、Chromium（図のPNG化と同じ）、Pillow、numpy
  - 合成音声：VOICEVOX（環境変数 VOICEVOX_PY に、voicevox_core の入ったPythonを指定）
    なければ Open JTalk（pyopenjtalk）を使う。どちらも商用で使えるが、利用規約の表記が要る

動画の台本（script.yaml）の形：
  title: 動画の題名
  series: CASEBOOK | CODEX
  kicker: 画面の上に出す短い文字（例：ユースケース解説）
  voice: 13            # VOICEVOXの話者のid
  speed: 1.2            # 話す速さ（標準 1.2）
  credits: [ ... ]     # 末尾に出す出典と表記
  scenes:
    - kind: cover | bullets | figure | table | code | prompt | steps | cta
      heading: 見出し
      ...種類ごとの項目（下の各関数を参照）
      say: ナレーション。文は「。」で区切る。1文ごとに字幕になる
"""
import json
import os
import re
import shutil
import subprocess
import sys
import wave
from html import escape
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from figures import find_browser
from figures import wrap as _jwrap  # noqa: E402

LANG = "ja"   # build() が台本の lang で設定する


def wrap(text, max_units):
    """折り返し。英語は単語の切れ目で折る。日本語は figures.wrap に任せる。"""
    if LANG != "en":
        return _jwrap(text, max_units)
    max_chars = max(4, int(max_units / 0.56))
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w) if cur else w
    if cur:
        lines.append(cur)
    return lines or [""]


# 画面と説明欄に出る、言語ごとの言葉
L = {
    "ja": {"agenda": "この動画の流れ", "sources": "出典", "verify": "要確認",
           "credit": lambda v: f"音声：{v['credit']}　案内役：{v['name']}",
           "transcript": "動画の全文です。", "chapters": "■ 章立て", "src_head": "■ 出典と表記",
           "foot": ["Satellite to Decision ｜ 地球観測データを、事業の意思決定へ。",
                    "どの衛星会社にも解析会社にも属さない立場で作っています。"],
           # 資格の案内（全動画の最後に入る）
           "intro_heading": "Satellite to Decision とは",
           # 冒頭の運営・監修メンバーの出身（2026-12-19。中身は _variables.yml の team）
           "team_heading": "運営・監修しているのは",
           "team_say": lambda orgs, text: ("はじめに、この動画を作っている Satellite to Decision について。"
                                           + "、".join(orgs[:-2]) + "と、" + "、".join(orgs[-2:]) + text + "。"),
           # 場面（patterns/persona.md）。決め台詞は「衛星を軸に。」、場面は読み手の困りごとの言い方で（2026-12-09）
           "intro_items": ["社内で聞ける人がいない：検定対策講座と練習問題", "研修がなく、ひとりで学ぶ：学ぶ順番と仕事の対応表", "名刺や履歴書に書きたい：検定の準備と独自資格", "担当業界の事例が少ない：業界ごとの活用事例"],
           "intro_sub": "講座はこちら（QRコードでも開けます）",
           "intro_say": ("衛星を軸に。この動画を作っている Satellite to Decision は、"
                         "衛星データのことを社内で聞ける人がいないとき、転職でひとりで学ぶとき、学んだことを名刺や履歴書で伝えたいとき、担当業界の事例を探すときのために、講座と練習問題、検定の対策と資格、業界ごとの活用事例を用意しています。"
                         "無料の講座のアドレスとQRコードは、画面のとおりです。"),
           "about_head": "■ Satellite to Decision について",
           "about_body": ["衛星を軸に。Satellite to Decision は、どの衛星会社にも解析会社にも属しません。",
                          "NASA・ESA・JAXA・ISRO・CSA、ゴールドマン・サックス、ブラックロックの出身メンバーや現メンバーが運営・監修しています（各機関・各社が運営・認定しているものではありません）。",
                          "こんな方のために作っています：",
                          "・衛星データのことを社内で聞ける人がいない方 → サテライトデータビジネス検定の対策講座（第1〜2章と10問力試しは無料） https://satellite-to-decision.com/",
                          "・宇宙業界への転職で、ひとりで学ぶ方 → 学ぶ順番と、今の経験と仕事の対応表 https://satellite-to-decision.com/career/",
                          "・名刺や履歴書に書いて、知識の水準を伝えたい方 → 検定の勉強法と、当社の独自資格（SD認定 衛星データビジネス活用／衛星データ解析実技。サテライトデータビジネス検定とは別のものです） https://satellite-to-decision.com/exam/",
                          "・担当業界の最新の活用事例が少ない方 → 業界ごとの活用事例と市場（市場を読む） https://satellite-to-decision.com/articles/",
                          "LINE で新しい記事（火曜・金曜の朝） https://line.me/R/ti/p/@690hrwei"],
           "about_site": "サイト：", "about_cert": "資格：", "summary_head": "■ この動画の内容",
           "cert_heading": "2つの資格が取得できます",
           "cert_sub": "資格の詳細と受験は、概要欄のリンクから",
           "cert_say": lambda a, b: (f"最後にお知らせです。Satellite to Decision では、{a}と{b}の2つの資格を取得できます。"
                                     "学んだことを形にしたい方は、概要欄のリンクから資格のページをご覧ください。ご視聴ありがとうございました。"),
           "cert_desc": lambda a, b: f"🎓 {a}・{b}の2つの資格を取得できます",
           "seo_suffix": "【衛星データ活用】", "seo_keys": ("衛星", "SAR", "Sentinel", "リモートセンシング", "検定", "宇宙"),
           # 読者は検定を受ける人と、宇宙業界への転職を考える人（patterns/persona.md）
           "tags": ["衛星データ", "サテライトデータビジネス検定", "衛星データ 入門", "衛星データ 独学", "宇宙業界 転職", "衛星データ 資格", "宇宙ビジネス", "宇宙業界", "衛星データ活用", "リモートセンシング", "SAR", "Sentinel", "衛星データ解析", "衛星データ解析エンジニア", "衛星データビジネス活用", "地球観測"]},
    "en": {"agenda": "In this video", "sources": "Sources", "verify": "To be verified",
           "credit": lambda v: f"Voice: {v['credit']} · Host: {v['name']}",
           "transcript": "Full transcript of the video.", "chapters": "Chapters", "src_head": "Sources and credits",
           "foot": ["Satellite to Decision | From Earth observation data to business decisions.",
                    "Made independently of any satellite operator or analytics company."],
           "intro_heading": "About Satellite to Decision",
           "team_heading": "Who runs Satellite to Decision",
           "team_say": lambda orgs, text: ("First, a word about who makes this video. Satellite to Decision is run and supervised by "
                                           "alumni and current members of " + ", ".join(orgs[:-1]) + " and " + orgs[-1] + "."),
           "intro_items": ["No one to teach you at work? Short steps and practice questions", "Changing careers into space? A self-study path", "Show what you can do: certifications as a yardstick"],
           "intro_sub": "Website (scan the QR code to open)",
           "intro_say": ("Satellites at the core. Satellite to Decision, which makes this video, is here "
                         "for people with no one to teach them at work, people changing careers into the space industry, and anyone who needs a yardstick to show what they can do. "
                         "The website address and QR code are on screen."),
           "about_head": "About Satellite to Decision",
           "about_body": ["Satellites at the core. Satellite to Decision is independent of any satellite operator or analytics company.",
                          "Run and supervised by alumni and current members of NASA, ESA, JAXA, ISRO, CSA, Goldman Sachs and BlackRock (not operated or endorsed by these organizations).",
                          "Made for:",
                          "- People with no one at work to teach them satellite data -> free introductory chapters and practice questions https://satellite-to-decision.com/en/",
                          "- People changing careers into the space industry -> a self-study path you can follow on your own",
                          "- Anyone who needs a yardstick to show what they can do -> certifications: Satellite Data Marketer / Satellite Data Analysis Engineer"],
           "about_site": "Website: ", "about_cert": "Certifications: ", "summary_head": "What this video covers",
           "cert_heading": "Two certifications you can earn",
           "cert_sub": "Details and exams - see the link in the description",
           "cert_say": lambda a, b: (f"One last thing. At Satellite to Decision you can earn two certifications - {a}, and {b}. "
                                     "If you want to turn what you learned into a credential, see the link in the description. Thanks for watching."),
           "cert_desc": lambda a, b: f"🎓 Earn two certifications: {a} and {b}",
           "seo_suffix": " | Satellite Data", "seo_keys": ("satellite", "SAR", "Sentinel", "remote sensing", "Earth observation", "space"),
           "tags": ["satellite data", "satellite data for beginners", "learn satellite data", "space industry career change", "satellite data certification", "earth observation", "remote sensing", "SAR", "Sentinel", "satellite data analysis", "satellite data analysis engineer", "satellite data marketer", "GIS"]},
}

W, H = 1920, 1080
NAVY, WHITE, ORANGE, SLATE, LINE, MIST, INK = "#0b1524", "#f2f5f7", "#ff6b2c", "#8ea0b8", "#1c2f4f", "#eef2f7", "#1a2433"
FONT = "'Noto Sans CJK JP','Noto Sans JP',sans-serif"
MONO = "'Noto Sans Mono CJK JP','DejaVu Sans Mono',monospace"
FPS = 12.5           # アバターの口の動きの刻み
AVATAR_X, AVATAR_Y, AVATAR_SIZE = 1560, 700, 340
BODY_TOP, BODY_BOTTOM, BODY_LEFT, BODY_RIGHT = 170, 900, 100, 1500   # 本文を置ける範囲（アバターと字幕を避ける）


# ---------------------------------------------------------------- スライド
def text(x, y, lines, size, fill=INK, weight="normal", lh=1.5, anchor="start", family=FONT):
    if isinstance(lines, str):
        lines = [lines]
    out = []
    for i, line in enumerate(lines):
        out.append(f'<text x="{x}" y="{y + i * size * lh:.0f}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" text-anchor="{anchor}" font-family="{family}" xml:space="preserve">{escape(line)}</text>')
    return "".join(out)


CURRENT = {}   # 今作っている場面の情報（目次と進み具合を描くために、build() が入れる）


def agenda_panel():
    """右側の目次。今の節を強調し、終わった節は薄くする。"""
    items, cur = CURRENT.get("agenda", []), CURRENT.get("agenda_pos")
    if not items:
        return ""
    x, y0 = 1560, 200
    out = [f'<rect x="{x}" y="{y0 - 50}" width="300" height="{H - 150 - (y0 - 50) - 40}" rx="14" fill="{MIST}"/>',
           text(x + 24, y0, L[LANG]["agenda"], 20, SLATE, "bold")]
    avail = H - 150 - 40 - y0 - 60
    # 項目が多いときは、文字を小さく・間を詰める。それでも入らなければ、今の節のまわりだけを見せる
    def layout(size, gap, max_lines):
        rows = []
        for label in items:
            lines = wrap(label, int(236 / (size * 0.95)))
            if len(lines) > max_lines:
                lines = lines[:max_lines]
                lines[-1] = lines[-1][:-1] + "…"
            rows.append(lines)
        return rows, sum(size * 1.25 * len(r) + gap for r in rows)
    shown = list(range(len(items)))
    for size, gap, max_lines in ((22, 20, 2), (20, 16, 2), (18, 13, 2), (17, 11, 1)):
        rows, total = layout(size, gap, max_lines)
        if total <= avail:
            break
    else:
        per = size * 1.25 + gap
        keep = max(3, int((avail - per) // per))   # 「…」の1行分を残す
        c = cur if cur is not None else 0
        start = max(0, min(c - keep // 3, len(items) - keep))
        shown = list(range(start, start + keep))
    y = y0 + 48
    if shown[0] > 0:
        out.append(text(x + 52, y, "…", size, SLATE))
        y += size * 1.25 + gap
    for i in shown:
        lines = rows[i]
        state = "now" if i == cur else ("done" if cur is not None and i < cur else "todo")
        if state == "now":
            out.append(f'<rect x="{x + 10}" y="{y - size - 4}" width="280" height="{size * 1.25 * len(lines) + 12:.0f}" rx="8" fill="{ORANGE}"/>')
            out.append(text(x + 28, y, lines, size, NAVY, "bold", lh=1.25))
        elif state == "done":
            out.append(f'<path d="M {x + 22} {y - size * 0.45:.0f} l 6 6 l 11 -12" stroke="{SLATE}" stroke-width="3" fill="none" stroke-linecap="round"/>')
            out.append(text(x + 52, y, lines, size, SLATE, lh=1.25))
        else:
            out.append(f'<circle cx="{x + 30}" cy="{y - size * 0.4:.0f}" r="4" fill="{SLATE}"/>')
            out.append(text(x + 52, y, lines, size, INK, lh=1.25))
        y += size * 1.25 * len(lines) + gap
    if shown[-1] < len(items) - 1:
        out.append(text(x + 52, y, "…", size, SLATE))
    return "".join(out)


def progress_bar():
    n, i = CURRENT.get("n", 0), CURRENT.get("i")
    if not n or i is None:
        return ""
    frac = (i + 1) / n
    return (f'<rect x="0" y="120" width="{W}" height="6" fill="{LINE}"/>'
            f'<rect x="0" y="120" width="{W * frac:.0f}" height="6" fill="{ORANGE}"/>'
            f'<text x="{W - 72}" y="{H - 165}" font-size="20" fill="{SLATE}" text-anchor="end" font-family="{MONO}">{i + 1} / {n}</text>')


def frame(kicker, heading, body, series="CASEBOOK", dark=False):
    """共通の枠。上に帯と進み具合、右に目次、下に字幕の帯。"""
    bg = NAVY if dark else "#ffffff"
    out = [f'<rect width="{W}" height="{H}" fill="{bg}"/>']
    if not dark:
        out.append(f'<rect width="{W}" height="120" fill="{NAVY}"/>')
        out.append(progress_bar())
        out.append(agenda_panel())
        out.append(f'<rect x="72" y="46" width="22" height="22" fill="{ORANGE}" transform="rotate(45 83 57)"/>')
        out.append(text(116, 68, series, 26, ORANGE, "600", family=MONO))
        out.append(text(116 + len(series) * 18 + 40, 68, kicker, 26, SLATE, "bold"))
        out.append(text(W - 72, 68, "Satellite to Decision", 26, WHITE, "bold", anchor="end"))
        if heading:
            out.append(text(100, 200, heading, 44, NAVY, "900"))
            out.append(f'<rect x="100" y="222" width="{min(1400, len(heading) * 46)}" height="4" fill="{NAVY}"/>')
    out.append(f'<rect x="0" y="{H - 150}" width="{W}" height="150" fill="{NAVY}"/>')
    out += body
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">{"".join(out)}</svg>')


def logo(x, y, scale):
    return (f'<g transform="translate({x},{y}) scale({scale})"><g transform="translate(-330,-390)">'
            f'<path d="M 492 452 C 610 412, 762 424, 815 522 C 850 592, 812 652, 772 698" fill="none" stroke="{WHITE}" stroke-width="47" stroke-linecap="round"/>'
            f'<circle cx="424" cy="485" r="52" fill="none" stroke="{WHITE}" stroke-width="47"/>'
            f'<rect x="684" y="746" width="160" height="160" fill="{ORANGE}" transform="rotate(45 764 826)"/></g></g>')


def slide_cover(s, ctx):
    lines = wrap(s.get("heading") or ctx["title"], 18)[:3]
    size = 84 if len(lines) <= 2 else 70
    body = [f'<circle cx="{W - 100}" cy="{H + 200}" r="700" fill="none" stroke="{LINE}" stroke-width="3"/>',
            f'<circle cx="{W - 100}" cy="{H + 200}" r="900" fill="none" stroke="{LINE}" stroke-width="3"/>',
            logo(200, 150, 0.3),
            f'<rect x="100" y="400" width="26" height="26" fill="{ORANGE}" transform="rotate(45 113 413)"/>',
            text(150, 424, ctx["series"] + "　" + ctx.get("kicker", "") + (f"　{ctx['number']:03d} / {ctx['total']}" if ctx.get("number") else ""), 32, SLATE, "bold", family=MONO),
            text(100, 530, lines, size, WHITE, "900", lh=1.3)]
    if s.get("sub"):
        body.append(text(100, 530 + size * 1.3 * len(lines) + 20, wrap(s["sub"], 34)[:2], 38, SLATE, "bold", lh=1.4))
    body.append(text(100, H - 200, "Satellite to Decision", 34, WHITE, "bold"))
    return frame("", "", body, ctx["series"], dark=True)


def slide_bullets(s, ctx):
    body, y = [], 300
    if s.get("lead"):
        body.append(text(100, y, wrap(s["lead"], 44)[:2], 32, "#4b5b70", lh=1.5))
        y += 110
    n = len(s.get("items", []))
    size = 40 if n <= 4 else 34
    for item in s.get("items", []):
        lines = wrap(item, int(1300 / (size * 0.95)))[:2]
        body.append(f'<rect x="104" y="{y - size + 8}" width="18" height="18" fill="{ORANGE}" transform="rotate(45 113 {y - size + 17})"/>')
        body.append(text(150, y, lines, size, INK, "bold" if s.get("bold") else "normal", lh=1.4))
        y += int(size * 1.4 * len(lines)) + 36
    return frame(ctx["kicker"], s.get("heading", ""), body, ctx["series"])


def slide_figure(s, ctx):
    path = ROOT / s["image"]
    png = path if path.suffix == ".png" else path.with_suffix(".png")
    if not png.exists():
        from figures import to_png
        to_png(path)
    img = Image.open(png)
    maxw, maxh = (BODY_RIGHT - BODY_LEFT), (BODY_BOTTOM - 280)
    scale = min(maxw / img.width, maxh / img.height, 1.0)
    w, h = int(img.width * scale), int(img.height * scale)
    x = BODY_LEFT + (maxw - w) // 2
    body = [f'<image x="{x}" y="270" width="{w}" height="{h}" xlink:href="{png.resolve().as_uri()}"/>']
    if s.get("caption"):
        body.append(text(BODY_LEFT + maxw // 2, 270 + h + 48, s["caption"], 28, "#4b5b70", "bold", anchor="middle"))
    return frame(ctx["kicker"], s.get("heading", ""), body, ctx["series"])


def slide_table(s, ctx):
    cols = s["columns"]
    rows = s["rows"]
    widths = s.get("widths") or [1 / len(cols)] * len(cols)
    total = BODY_RIGHT - BODY_LEFT
    xs, acc = [], BODY_LEFT
    for wdt in widths:
        xs.append(acc)
        acc += total * wdt
    size = 30 if len(rows) <= 5 else 26
    y = 290
    body = [f'<rect x="{BODY_LEFT}" y="{y - 46}" width="{total}" height="66" fill="{MIST}"/>']
    for x, c in zip(xs, cols):
        body.append(text(x + 18, y, c, size, NAVY, "bold"))
    y += 70
    for row in rows:
        cells = [wrap(str(c), int(total * wdt / (size * 0.95)) - 1)[:3] for c, wdt in zip(row, widths)]
        nlines = max(len(c) for c in cells)
        for x, c in zip(xs, cells):
            body.append(text(x + 18, y, c, size, INK, lh=1.35))
        y += int(size * 1.35 * nlines) + 26
        body.append(f'<rect x="{BODY_LEFT}" y="{y - size - 6}" width="{total}" height="2" fill="#d5dde8"/>')
    return frame(ctx["kicker"], s.get("heading", ""), body, ctx["series"])


def slide_code(s, ctx):
    lines = s["code"].rstrip("\n").split("\n")
    hl = set(s.get("highlight", []))
    size = 26 if len(lines) <= 16 else 22
    lh = size * 1.45
    y0 = 290
    boxw = 980 if s.get("notes") else BODY_RIGHT - BODY_LEFT
    body = [f'<rect x="{BODY_LEFT}" y="{y0 - 40}" width="{boxw}" height="{int(lh * len(lines)) + 50}" rx="12" fill="{NAVY}"/>']
    for i, line in enumerate(lines, 1):
        yy = y0 + (i - 1) * lh
        if i in hl:
            body.append(f'<rect x="{BODY_LEFT + 10}" y="{yy - size + 4}" width="{boxw - 20}" height="{lh}" rx="6" fill="{ORANGE}" opacity="0.28"/>')
            body.append(f'<rect x="{BODY_LEFT + 10}" y="{yy - size + 4}" width="8" height="{lh}" fill="{ORANGE}"/>')
        body.append(text(BODY_LEFT + 30, yy, f"{i:>2}  ", size, SLATE, family=MONO))
        body.append(text(BODY_LEFT + 30 + size * 2.4, yy, line, size, WHITE, family=MONO))
    if s.get("notes"):
        nx, ny = BODY_LEFT + boxw + 40, y0
        for note in s["notes"]:
            body.append(f'<rect x="{nx}" y="{ny - 30}" width="14" height="14" fill="{ORANGE}" transform="rotate(45 {nx + 7} {ny - 23})"/>')
            ls = wrap(note, 15)[:4]
            body.append(text(nx + 30, ny, ls, 28, INK, "bold", lh=1.35))
            ny += int(28 * 1.35 * len(ls)) + 36
    return frame(ctx["kicker"], s.get("heading", ""), body, ctx["series"])


def slide_prompt(s, ctx):
    """AIへの指示文を、吹き出しの形で見せる。"""
    ls = []
    for para in s["text"].strip().split("\n"):
        ls += wrap(para, 42) or [""]
    size = 30 if len(ls) <= 12 else 26
    hgt = int(size * 1.45 * len(ls)) + 70
    body = [f'<rect x="{BODY_LEFT}" y="260" width="1300" height="{hgt}" rx="18" fill="{MIST}" stroke="{SLATE}" stroke-width="2"/>',
            f'<rect x="{BODY_LEFT}" y="260" width="12" height="{hgt}" fill="{ORANGE}"/>',
            text(BODY_LEFT + 40, 300, s.get("label", "AIへの指示文"), 24, "#c2410c", "bold", family=MONO),
            text(BODY_LEFT + 40, 350, ls, size, INK, lh=1.45)]
    return frame(ctx["kicker"], s.get("heading", ""), body, ctx["series"])


def slide_steps(s, ctx):
    body, y = [], 300
    n = len(s["items"])
    size = 36 if n <= 5 else 30
    for i, item in enumerate(s["items"], 1):
        lines = wrap(item, int(1250 / (size * 0.95)))[:2]
        body.append(f'<circle cx="{BODY_LEFT + 30}" cy="{y - size * 0.35}" r="28" fill="{ORANGE}"/>')
        body.append(text(BODY_LEFT + 30, y - size * 0.35 + 11, str(i), 30, NAVY, "900", anchor="middle"))
        body.append(text(BODY_LEFT + 90, y, lines, size, INK, lh=1.4))
        y += int(size * 1.4 * len(lines)) + 34
    return frame(ctx["kicker"], s.get("heading", ""), body, ctx["series"])


def slide_cta(s, ctx):
    """締めの画面。呼びかけは1つだけ（action と url）。"""
    lines = wrap(s.get("heading", ""), 20)[:2]
    body = [f'<circle cx="{W - 100}" cy="{H + 200}" r="700" fill="none" stroke="{LINE}" stroke-width="3"/>',
            text(100, 300, lines, 64, WHITE, "900", lh=1.3)]
    y = 300 + 64 * 1.3 * len(lines) + 60
    if s.get("action"):
        al = wrap(s["action"], 30)[:2]
        bw = min(1400, int(44 * 0.98 * max(len(x) for x in al)) + 100)
        body.append(f'<rect x="100" y="{y - 56}" width="{bw}" height="{44 * 1.4 * len(al) + 36:.0f}" rx="18" fill="{ORANGE}"/>')
        body.append(text(150, y, al, 44, NAVY, "900", lh=1.4))
        y += 44 * 1.4 * len(al) + 70
    if s.get("url"):
        body.append(text(100, y, s["url"], 32, WHITE, "bold", family=MONO))
    if s.get("credits"):
        cy = H - 190 - 30 * len(s["credits"])
        body.append(text(100, cy, s["credits"], 22, SLATE, lh=1.4))
    return frame("", "", body, ctx["series"], dark=True)


# 動画の途中に1回入れる短い告知。種類は動画のidで回す（台本の promo: rfp|corporate|cert|market で固定、promo: false で外す）
SDB = "https://satellite-to-decision.com/"
# 説明欄のいちばん上（「もっと見る」を押す前に見える所）に置く、講座のサイトへのリンク（日本語の動画だけ。2026-12-10）。
# 台本の scene（patterns/persona.md の4つの場面）で行き先を変える。scene の無い台本は場面1。
# 場面4は台本の industry（sdb-course の data/industries.json の id）があれば、その業界のページへ（2026-12-11）。
# 台本の route: analysis は、解析の実務者向け（AIで解析のシリーズ）。行き先は解析エンジニア講座（2026-12-11）
TOP_LINKS = {
    1: ("▶ 無料で学ぶ：サテライトデータビジネス検定 対策講座の10問力試しと第1〜2章", "learn/#quiz"),
    2: ("▶ 宇宙業界で働きたい方へ：無料の「宇宙業界の仕事入門」と、今の経験と仕事の対応表", "career/"),
    3: ("▶ サテライトデータビジネス検定の試験情報と勉強法（対策講座の第1〜2章は無料）", "exam/"),
    4: ("▶ 担当業界の活用事例を探す：業界ごとの事例と市場（無料の事例集つき）", "articles/"),
    "analysis": ("▶ 衛星データ解析を、AIに書かせて人が確かめる：衛星データ解析エンジニア講座（当社の独自資格の講座）", "courses/analysis/"),
}
INDUSTRY_NAMES = {"agri": "農業・林業", "fish": "漁業・水産業", "mining": "鉱業・資源", "construction": "建設業", "manufacturing": "製造業",
                  "energy": "電気・ガス・水道", "transport": "運輸・物流", "retail": "卸売・小売業", "finance": "金融・保険業",
                  "realestate": "不動産業", "professional": "調査・測量・コンサルティング", "public": "国・自治体（公務）"}


def route_of(ctx):
    """行き先の種類：'analysis' か、場面の番号（1〜4。無い・不正なら 1）"""
    if ctx.get("route") == "analysis":
        return "analysis"
    try:
        n = int(ctx.get("scene") or 1)
    except (TypeError, ValueError):
        n = 1
    return n if n in (1, 2, 3, 4) else 1


def route_link(ctx, table):
    """table（TOP_LINKS か END_CARDS）から、この台本の行き先の (項目, パス) を返す。場面4は業界のページに寄せる"""
    r = route_of(ctx)
    item = table.get(r, table[1])
    path = item[1] if isinstance(item, tuple) else item["path"]
    ind = ctx.get("industry")
    if r == 4 and ind in INDUSTRY_NAMES:
        path = f"articles/industry/{ind}/"
    return item, path


# 場面1以外の動画でも、題名のすぐ下に10問力試しの入口を1つ置く（2026-12-13 佐藤さんの決定。全動画に力試しの行）。
# 力試しの行（utm_content=quiz）を先に、場面ごとの行き先（utm_content=top）を後に。場面1の動画は行き先が力試しなので1つだけ
QUIZ_LINK = "▶ まず無料の10問力試し（約5分・登録なし）：サテライトデータビジネス検定 対策講座"


def top_link(ctx, vid):
    """説明欄の題名のすぐ下に入れる行（案内と URL の組）。英語の動画と、台本の top_link: false では入れない"""
    if ctx.get("lang", "ja") != "ja" or ctx.get("top_link") is False:
        return []
    (label, _), path = route_link(ctx, TOP_LINKS)
    if route_of(ctx) == 4 and ctx.get("industry") in INDUSTRY_NAMES:
        label = f"▶ {INDUSTRY_NAMES[ctx['industry']]}の活用事例と市場：業界のページ（無料の事例集つき）"
    base, _, frag = path.partition("#")
    utm = f"?utm_source=youtube&utm_medium=video&utm_campaign={vid}"
    url = SDB + base + utm + "&utm_content=top" + (("#" + frag) if frag else "")
    if route_of(ctx) == 1:
        return [label, url]
    return [QUIZ_LINK, SDB + "learn/" + utm + "&utm_content=quiz#quiz", label, url]
PROMOS = {
    "ja": {
        "kicker": "お知らせ",
        # 3つの場面（patterns/persona.md）。動画の途中の告知は、この3つを回す
        "senpai": {"heading": "社内で聞ける人がいなくても", "lines": ["衛星を軸に。", "何から・どの順に学ぶかを、1ステップ5分の講座と練習問題で"], "url": SDB + "learn/#quiz",
                   "say": "ひとつお知らせです。社内に衛星データを教えられる先輩がいなくても大丈夫です。何から、どの順に学ぶかを、1ステップ5分の講座と練習問題にしました。まずは無料の10問力試しから。概要欄のリンクへどうぞ。"},
        "michi": {"heading": "転職で、ひとりで学ぶなら", "lines": ["社内研修の外でも、学ぶ順番はここに", "宇宙業界の仕事と、今の経験の対応表も"], "url": SDB + "career/",
                  "say": "ひとつお知らせです。宇宙業界への転職を考えていて、ひとりで学ぶしかない方へ。学ぶ順番と、今の経験が業界のどの仕事に当たるかの対応表をまとめました。概要欄のリンクからどうぞ。"},
        "monosashi": {"heading": "できることを、物差しで示す", "lines": ["サテライトデータビジネス検定の対策講座", "当社の独自資格：SD認定 衛星データビジネス活用／衛星データ解析実技"], "url": SDB + "exam/",
                      "say": "ひとつお知らせです。学んだことを名刺や履歴書で伝える物差しとして、サテライトデータビジネス検定があります。その対策講座と、検定とは別の、私たちの独自資格もあります。概要欄のリンクからどうぞ。"},
        "gyokai": {"heading": "担当業界の事例を探すなら", "lines": ["業界ごとの活用事例と市場", "農業・水産・建設・金融・自治体など"], "url": SDB + "articles/",
                   "say": "ひとつお知らせです。担当している業界で、衛星データがどう使われているかを探すなら、業界ごとの活用事例と市場をまとめたページがあります。概要欄のリンクからどうぞ。"},
        "rfp": {"heading": "RFPと相見積もりの支援", "lines": ["衛星データの導入を検討中の方へ", "RFP（提案依頼書）の作成と相見積もりを、どの事業者にも属さない立場で支援します"],
                "say": "ひとつお知らせです。衛星データの導入を検討中なら、RFPの作成と相見積もりを、どの衛星会社にも解析会社にも属さない立場で支援しています。概要欄のフォームからご相談ください。"},
        "corporate": {"heading": "法人プランと研修", "lines": ["法人向けに、社内研修と法人プランがあります", "市場レポート・事例・学習プログラムをチームで使えます"],
                      "say": "ひとつお知らせです。法人向けには、社内研修と法人プランをご用意しています。市場レポート、事例、学習プログラムをチームでお使いいただけます。概要欄のフォームからご相談ください。"},
        "cert": {"heading": "衛星データの独自資格", "lines": ["SD認定 衛星データビジネス活用（使う側・頼む側）", "SD認定 衛星データ解析実技（AIに書かせて、人が確かめる）"], "url": SDB + "courses/",
                 "say": "ひとつお知らせです。学んだことを形にするなら、私たちの独自資格、衛星データビジネス活用と、衛星データ解析実技があります。サテライトデータビジネス検定とは別のものです。詳しくは概要欄のリンクへ。"},
        "market": {"heading": "衛星データ 市場レポート", "lines": ["分野ごとの市場規模、プレイヤー、海外事例、普及の壁", "提案書にそのまま使える材料を、出典付きで"],
                   "say": "ひとつお知らせです。分野ごとの市場規模やプレイヤー、海外の事例は、衛星データ市場レポートに出典付きでまとめています。概要欄のリンクからどうぞ。"},
    },
    "en": {
        "kicker": "A quick note",
        "senpai": {"heading": "No one to teach you at work?", "lines": ["Satellites at the core.", "What to learn, in what order - short steps and practice questions"], "url": SDB + "en/learn/",
                   "say": "A quick note. If there is no one at work who can teach you satellite data, we put what to learn, and in what order, into short steps with practice questions. Start with the free chapters - see the link in the description."},
        "michi": {"heading": "Changing careers into space?", "lines": ["A self-study path outside company training", "Start with the free chapters"], "url": SDB + "en/",
                  "say": "A quick note. If you are moving into the space industry and have to learn on your own, here is a self-study path. See the link in the description."},
        "monosashi": {"heading": "A yardstick for what you can do", "lines": ["Certifications show what you have learned", "Satellite Data Marketer / Satellite Data Analysis Engineer"], "url": "",
                      "say": "A quick note. Certifications are a yardstick to show what you can do. More at the end of the video and in the description."},
        "rfp": {"heading": "Help with RFPs and competitive quotes", "lines": ["Considering satellite data for your organisation?", "We help you write the RFP and gather competitive quotes - independent of any vendor"],
                "say": "A quick note. If you are considering satellite data, we help you write the request for proposal and gather competitive quotes, independent of any satellite operator or analytics company. See the form in the description."},
        "corporate": {"heading": "Plans and training for organisations", "lines": ["In-house training and a corporate plan", "Market reports, use cases and training for your whole team"],
                      "say": "A quick note. For organisations we offer in-house training and a corporate plan, so your whole team can use the market reports, use cases and training. See the form in the description."},
        "cert": {"heading": "Satellite data certifications", "lines": ["Satellite Data Marketer - for those who use and commission", "Satellite Data Analysis Engineer - AI writes, you verify"],
                 "say": "A quick note. If you want to turn what you learn into a credential, there are two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. More at the end of the video and in the description."},
        "market": {"heading": "Satellite data market reports", "lines": ["Market size, players, overseas cases and barriers by sector", "Material you can use in a proposal, with sources"],
                   "say": "A quick note. Market size, players and overseas cases by sector are in our satellite data market reports, with sources. See the link in the description."},
    },
}


def slide_promo(s, ctx):
    """途中の短い告知。暗い画面に、見出しと2行。"""
    body = [f'<circle cx="{W - 100}" cy="{H + 200}" r="700" fill="none" stroke="{LINE}" stroke-width="3"/>',
            text(100, 250, s.get("kicker", ""), 28, ORANGE, "bold", family=MONO),
            text(100, 350, wrap(s["heading"], 22)[:2], 60, WHITE, "900", lh=1.25)]
    y = 350 + 60 * 1.25 * len(wrap(s["heading"], 22)[:2]) + 50
    for ln in s.get("lines", [])[:3]:
        lines = wrap(ln, 32)[:2]
        body.append(f'<rect x="100" y="{y - 34}" width="12" height="{38 * 1.35 * len(lines):.0f}" rx="4" fill="{ORANGE}"/>')
        body.append(text(136, y, lines, 38, WHITE, "bold", lh=1.35))
        y += 38 * 1.35 * len(lines) + 30
    if s.get("url"):
        body.append(text(100, y + 30, s["url"], 30, SLATE, "bold", family=MONO))
    return frame("", "", body, ctx["series"], dark=True)


def promo_scene(ctx, vid):
    """途中の告知の場面を作る。種類は台本の promo か、動画のidで回す。"""
    import hashlib
    kinds = ["senpai", "michi", "monosashi"]   # 3つの場面（patterns/persona.md）。古い種類は台本で指定したときだけ
    want = ctx.get("promo")
    if want in kinds + ["gyokai", "rfp", "corporate", "cert", "market"]:
        kind = want
    elif LANG == "ja" and route_of(ctx) == "analysis":
        kind = "cert"
    elif ctx.get("scene") in (1, 2, 3, 4) and (LANG == "ja" or ctx["scene"] != 4):   # 台本の場面に合わせる（2026-12-10。場面4は 2026-12-11）
        kind = (kinds + ["gyokai"])[ctx["scene"] - 1]
    else:
        kind = kinds[int(hashlib.md5(vid.encode()).hexdigest(), 16) % len(kinds)]
    v = yaml.safe_load((ROOT / "_variables.yml").read_text(encoding="utf-8"))
    url = v.get("site", {}).get("url_en" if LANG == "en" else "url", "")
    if PROMOS[LANG][kind].get("url"):
        url = PROMOS[LANG][kind]["url"]
    elif kind in ("cert", "monosashi"):
        url = v.get("cert", {}).get("url_en" if LANG == "en" else "url", url)
    elif kind in ("rfp", "corporate"):
        url = url.rstrip("/") + ("/en/register.html" if LANG == "en" else "/register.html") if url else ""
        url = url.replace("/en/en/", "/en/")
    elif kind == "market":
        url = url.rstrip("/") + ("/en/landscape/" if LANG == "en" else "/landscape/") if url else ""
        url = url.replace("/en/en/", "/en/")
    pr = PROMOS[LANG][kind]
    return {"kind": "promo", "kicker": PROMOS[LANG]["kicker"], "heading": pr["heading"], "lines": pr["lines"],
            "url": url.replace("https://", ""), "url_full": url, "say": pr["say"], "_kind": kind}

def yt_tag(url, vid, content):
    """講座のサイト（sdb-course）へのリンクに、どの動画のどこからかの印（utm）を付ける。QR は参照元が残らないので、印が無いと経路を数えられない（2026-12-11）"""
    if not url or not ("satellite-to-decision.com" in url or "sdb-course" in url) or "utm_" in url:
        return url
    base, _, frag = url.partition("#")
    return base + ("&" if "?" in base else "?") + f"utm_source=youtube&utm_medium=video&utm_campaign={vid}&utm_content={content}" + (("#" + frag) if frag else "")


def qr_data_uri(url, box=10):
    """QRコードを PNG にして data URI で返す（SVG の <image> に埋め込む）。"""
    import base64, io
    import qrcode
    img = qrcode.make(url, box_size=box, border=2)
    buf = io.BytesIO(); img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def slide_intro(s, ctx):
    """Satellite to Decision の紹介（冒頭）。提供しているものと、サイトのQRコードとアドレス。"""
    body = [f'<circle cx="{W - 100}" cy="{H + 200}" r="700" fill="none" stroke="{LINE}" stroke-width="3"/>',
            logo(1640, 150, 0.26),
            text(100, 300, wrap(s["heading"], 22)[:1], 60, WHITE, "900")]
    y = 400
    for it in s.get("items", [])[:3]:
        lines = wrap(it, 30)[:2]
        body.append(f'<rect x="100" y="{y - 36}" width="14" height="{40 * 1.35 * len(lines):.0f}" rx="4" fill="{ORANGE}"/>')
        body.append(text(140, y, lines, 40, WHITE, "bold", lh=1.35))
        y += 40 * 1.35 * len(lines) + 34
    if s.get("qr"):
        body.append(f'<rect x="1440" y="400" width="380" height="380" rx="20" fill="{WHITE}"/>')
        body.append(f'<image href="{s["qr"]}" x="1460" y="420" width="340" height="340"/>')
    if s.get("sub"):
        body.append(text(100, y + 20, wrap(s["sub"], 34)[:1], 30, SLATE, "bold"))
    if s.get("url"):
        body.append(text(100, y + 74, s["url"], 32, WHITE, "bold", family=MONO))
    return frame("", "", body, ctx["series"], dark=True)


def slide_team(s, ctx):
    """運営・監修メンバーの出身（冒頭。2026-12-19）。機関名を札で並べ、添え書きを必ず出す。"""
    body = [f'<circle cx="{W - 100}" cy="{H + 200}" r="700" fill="none" stroke="{LINE}" stroke-width="3"/>',
            logo(1640, 150, 0.26),
            text(100, 260, wrap(s["heading"], 22)[:1], 60, WHITE, "900")]
    x, y, h = 100, 340, 96
    for o in s.get("orgs", []):
        w = int(sum(26 if ord(c) < 0x3000 else 44 for c in o) + 80)
        if x + w > W - 100:
            x, y = 100, y + h + 24
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{WHITE}"/>')
        body.append(f'<rect x="{x}" y="{y}" width="12" height="{h}" rx="6" fill="{ORANGE}"/>')
        body.append(text(x + 46, y + h / 2 + 16, [o], 44, NAVY, "900"))
        x += w + 24
    y += h + 90
    body.append(text(100, y, wrap(s["text"], 34)[:2], 44, WHITE, "bold", lh=1.35))
    y += 44 * 1.35 * len(wrap(s["text"], 34)[:2]) + 30
    if s.get("regions"):
        body.append(text(100, y, [s["regions"]], 32, SLATE, "bold"))
        y += 60
    body.append(text(100, H - 90, [s["note"]], 28, SLATE))
    return frame("", "", body, ctx["series"], dark=True)


def slide_cert(s, ctx):
    """資格の案内（全動画の最後）。2つの資格を大きなカードで見せる。"""
    body = [f'<circle cx="{W - 100}" cy="{H + 200}" r="700" fill="none" stroke="{LINE}" stroke-width="3"/>',
            text(100, 230, wrap(s["heading"], 22)[:1], 64, WHITE, "900")]
    cards = s.get("items", [])[:2]
    cw, ch, gap, y0 = 800, 300, 60, 330
    for n, name in enumerate(cards):
        x = 100 + n * (cw + gap)
        body.append(f'<rect x="{x}" y="{y0}" width="{cw}" height="{ch}" rx="24" fill="{WHITE}"/>')
        body.append(f'<rect x="{x}" y="{y0}" width="16" height="{ch}" rx="8" fill="{ORANGE}"/>')
        nl = wrap(name, 14)[:2]
        body.append(text(x + 60, y0 + ch / 2 - 26 * (len(nl) - 1) + 18, nl, 52, NAVY, "900", lh=1.3))
    if s.get("sub"):
        body.append(text(100, y0 + ch + 90, wrap(s["sub"], 34)[:1], 34, SLATE, "bold"))
    if s.get("url"):
        body.append(text(100, y0 + ch + 150, s["url"], 30, WHITE, "bold", family=MONO))
    if s.get("qr"):
        body.append(f'<rect x="1500" y="{y0 + ch + 40}" width="260" height="260" rx="16" fill="{WHITE}"/>')
        body.append(f'<image href="{s["qr"]}" x="1515" y="{y0 + ch + 55}" width="230" height="230"/>')
    return frame("", "", body, ctx["series"], dark=True)


SLIDES = {"cover": slide_cover, "bullets": slide_bullets, "figure": slide_figure, "table": slide_table,
          "code": slide_code, "prompt": slide_prompt, "steps": slide_steps, "cta": slide_cta, "cert": slide_cert, "intro": slide_intro, "promo": slide_promo, "team": slide_team}



def team_scene(ctx):
    """運営・監修メンバーの出身の場面（表紙のすぐ後。2026-12-19）。中身は _variables.yml の team。"""
    t = yaml.safe_load((ROOT / "_variables.yml").read_text(encoding="utf-8")).get("team", {})
    en = LANG == "en"
    orgs = t.get("orgs_en" if en else "orgs", [])
    shown = ("Alumni and current members of these organizations run and supervise our courses" if en
             else "これらの機関・会社" + t.get("text", ""))
    return {"kind": "team", "heading": L[LANG]["team_heading"], "orgs": orgs, "text": shown,
            "regions": t.get("regions_en" if en else "regions", ""), "note": t.get("note_en" if en else "note", ""),
            "say": L[LANG]["team_say"](orgs, t.get("text", ""))}


def intro_scene(ctx, vid=""):
    """Satellite to Decision の紹介の場面。_variables.yml の site から URL を取る。"""
    v = yaml.safe_load((ROOT / "_variables.yml").read_text(encoding="utf-8")).get("site", {})
    # 日本語は講座のサイト（site.video_url。無ければ site.url）、英語はサイトの英語版
    # 英語は講座のサイトの英語版（site.video_url_en。2026-12-11 に旧サイトの英語版から変更）
    url = (v.get("video_url_en") or v.get("url_en", "")) if LANG == "en" else (v.get("video_url") or v.get("url", ""))
    return {"kind": "intro", "heading": L[LANG]["intro_heading"], "items": L[LANG]["intro_items"], "sub": L[LANG]["intro_sub"],
            "url": url.replace("https://", "").rstrip("/"), "url_full": url, "qr": qr_data_uri(yt_tag(url, vid, "qr-intro")) if url else "",
            "say": L[LANG]["intro_say"]}


# 動画の最後の案内（日本語）。台本の scene（patterns/persona.md の4つの場面）で行き先を変える（2026-12-10）。
# 場面1と、scene の無い台本は10問力試し、場面2は宇宙業界の仕事入門、場面3は検定の対策と独自資格、場面4は業界のページ（2026-12-11）、
# route: analysis は解析エンジニア講座。行き先はすべて講座のサイト。「非公式」は書かない（2026-12-10 佐藤さんの決定）
END_CARDS = {
    1: {"heading": "社内で聞ける人がいなくても", "items": ["無料の10問力試し（約5分）", "無料の第1〜2章"], "path": "learn/#quiz",
        "sub": "何から・どの順に学ぶかは、概要欄のリンクから",
        "say": "最後にお知らせです。衛星データのことを社内で聞ける人がいなくても、何から、どの順に学ぶかは講座にまとめてあります。まずは無料の10問力試しで、今の力を確かめてみてください。リンクは概要欄にあります。ご視聴ありがとうございました。",
        "desc": "▶ まず無料の10問力試し（約5分）。サテライトデータビジネス検定の対策講座、第1〜2章も無料"},
    2: {"heading": "転職で、ひとりで学ぶなら", "items": ["宇宙業界の仕事入門（無料）", "今の経験と仕事の対応表"], "path": "career/",
        "sub": "学ぶ順番は、概要欄のリンクから",
        "say": "最後にお知らせです。宇宙業界への転職を考えていて、ひとりで学ぶしかない方へ。業界の仕事の入門と、今の経験が業界のどの仕事に当たるかの対応表を、無料でまとめました。リンクは概要欄にあります。ご視聴ありがとうございました。",
        "desc": "▶ 宇宙業界で働きたい方へ：無料の「宇宙業界の仕事入門」と、今の経験と仕事の対応表"},
    3: {"heading": "名刺や履歴書に書けるように", "items": ["検定の試験情報と勉強法", "当社の独自資格（SD認定）"], "path": "exam/",
        "sub": "試験の情報と勉強法は、概要欄のリンクから",
        "say": "最後にお知らせです。学んだことを名刺や履歴書で伝える物差しとして、サテライトデータビジネス検定があります。試験の情報と勉強法、それに検定とは別の、私たちの独自資格は、概要欄のリンクからどうぞ。ご視聴ありがとうございました。",
        "desc": "▶ サテライトデータビジネス検定の試験情報と勉強法、当社の独自資格（SD認定。検定とは別のもの）の案内"},
    4: {"heading": "担当業界の事例を探すなら", "items": ["業界ごとの活用事例", "業界の市場と事業者"], "path": "articles/",
        "sub": "業界のページは、概要欄のリンクから",
        "say": "最後にお知らせです。担当している業界で、衛星データがどう使われているか。業界ごとの活用事例と市場を、講座のサイトにまとめています。リンクは概要欄にあります。ご視聴ありがとうございました。",
        "desc": "▶ 担当業界の活用事例を探す：業界ごとの事例と市場（無料の事例集つき）"},
    "analysis": {"heading": "解析を、AIと進めるなら", "items": ["衛星データ解析エンジニア講座", "当社の独自資格 SD認定 衛星データ解析実技"], "path": "courses/analysis/",
                 "sub": "講座と資格は、概要欄のリンクから",
                 "say": "最後にお知らせです。今日のように、AIにコードを書かせて人が確かめる進め方は、衛星データ解析エンジニア講座で順に学べます。修了の先には、私たちの独自資格もあります。リンクは概要欄にあります。ご視聴ありがとうございました。",
                 "desc": "▶ 衛星データ解析エンジニア講座（AIに書かせて、人が確かめる）と、当社の独自資格 SD認定 衛星データ解析実技"},
}


def scene_of(ctx):
    """最後の案内の種類（END_CARDS のキー）。route: analysis か、台本の scene（1〜4）。無い・不正なら 1。"""
    return route_of(ctx)


def cert_scene(ctx, vid=""):
    """動画の最後の案内の場面を作る。日本語は場面ごとの行き先（END_CARDS）、英語は _variables.yml の cert。"""
    v = yaml.safe_load((ROOT / "_variables.yml").read_text(encoding="utf-8")).get("cert", {})
    en = LANG == "en"
    a = v.get("analysis_en" if en else "analysis", "Satellite Data Analysis" if en else "衛星データ解析")
    b = v.get("business_en" if en else "business", "Satellite Data Business" if en else "衛星データビジネス")
    if not en:
        card, path = route_link(ctx, END_CARDS)
        if route_of(ctx) == 4 and ctx.get("industry") in INDUSTRY_NAMES:
            name = INDUSTRY_NAMES[ctx["industry"]]
            card = dict(card, items=[f"{name}の活用事例", f"{name}の市場と事業者"], desc=f"▶ {name}の活用事例と市場：業界のページ（無料の事例集つき）")
        url = SDB + path
        return {"kind": "cert", "heading": card["heading"], "items": card["items"], "sub": card["sub"],
                "url": url.replace("https://", ""), "url_full": url, "qr": qr_data_uri(yt_tag(url, vid, "qr-end"), 8),
                "say": card["say"], "_names": (a, b), "_desc": card["desc"]}
    url = v.get("url_en" if en else "url", "")
    return {"kind": "cert", "heading": L[LANG]["cert_heading"], "items": [a, b], "sub": L[LANG]["cert_sub"],
            "url": url.replace("https://", ""), "url_full": url, "qr": qr_data_uri(yt_tag(url, vid, "qr-end"), 8) if url else "",
            "say": L[LANG]["cert_say"](a, b), "_names": (a, b)}


def svg_to_png(svg, png):
    browser = find_browser()
    if not browser:
        raise RuntimeError("スライドを画像にするブラウザ（Chromium）が見つかりません。python -m playwright install chromium-headless-shell で入れてください")
    html = png.with_suffix(".html")
    html.write_text(f'<html><body style="margin:0">{svg}</body></html>', encoding="utf-8")
    png.unlink(missing_ok=True)
    res = subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                          f"--window-size={W},{H + 200}", f"--screenshot={png}", html.resolve().as_uri()],
                         capture_output=True, text=True, timeout=120)
    html.unlink()
    if not png.exists():
        # ブラウザが黙って終わったとき（snap の依存が壊れている等）、原因が分かるように出力を出す
        tail = (res.stderr or res.stdout or "").strip().splitlines()[-5:]
        raise RuntimeError(f"ブラウザが画像を書けませんでした：{browser}（終了コード {res.returncode}）\n" + "\n".join(tail))
    Image.open(png).crop((0, 0, W, H)).save(png)


# ---------------------------------------------------------------- アバター
def avatar_svg(mouth, blink):
    """案内役。ブランドの記号（紺の円、白い輪と軌道の線、オレンジのひし形）がそのまま顔になる。
    軌道の線が口で、0（閉じる）1（半開き）2（開く）。"""
    s = AVATAR_SIZE
    k = s / 340
    gap = {0: 0, 1: 10, 2: 22}[mouth] * k
    eyes = (f'<path d="M {92*k} {125*k} Q {110*k} {112*k} {128*k} {125*k}" stroke="{WHITE}" stroke-width="{12*k}" fill="none" stroke-linecap="round"/>'
            f'<path d="M {212*k} {125*k} Q {230*k} {112*k} {248*k} {125*k}" stroke="{WHITE}" stroke-width="{12*k}" fill="none" stroke-linecap="round"/>') if blink else (
            f'<circle cx="{110*k}" cy="{125*k}" r="{18*k}" fill="none" stroke="{WHITE}" stroke-width="{14*k}"/>'
            f'<circle cx="{230*k}" cy="{125*k}" r="{18*k}" fill="none" stroke="{WHITE}" stroke-width="{14*k}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" width="{s}" height="{s}">'
            f'<circle cx="{170*k}" cy="{170*k}" r="{160*k}" fill="{NAVY}"/>'
            f'<circle cx="{170*k}" cy="{170*k}" r="{160*k}" fill="none" stroke="{ORANGE}" stroke-width="{6*k}"/>'
            f'{eyes}'
            f'<path d="M {110*k} {205*k - gap} C {140*k} {235*k + gap}, {200*k} {235*k + gap}, {230*k} {205*k - gap}" fill="none" stroke="{WHITE}" stroke-width="{14*k}" stroke-linecap="round"/>'
            f'<rect x="{156*k}" y="{252*k}" width="{28*k}" height="{28*k}" fill="{ORANGE}" transform="rotate(45 {170*k} {266*k})"/></svg>')


def build_avatar_frames(workdir):
    browser = find_browser()
    out = {}
    for mouth in (0, 1, 2):
        for blink in (0, 1):
            png = workdir / f"avatar_{mouth}{blink}.png"
            html = png.with_suffix(".html")
            html.write_text(f'<html><body style="margin:0;background:transparent">{avatar_svg(mouth, blink)}</body></html>', encoding="utf-8")
            subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                            f"--window-size={AVATAR_SIZE},{AVATAR_SIZE + 200}", f"--screenshot={png}", html.resolve().as_uri()],
                           capture_output=True, timeout=60)
            html.unlink()
            Image.open(png).convert("RGBA").crop((0, 0, AVATAR_SIZE, AVATAR_SIZE)).save(png)
            out[(mouth, blink)] = png
    return out


def mouth_track(wav_path):
    """音の大きさから、口の開き具合（0〜2）を刻みごとに決める。"""
    with wave.open(str(wav_path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    hop = int(sr / FPS)
    rms = np.array([np.sqrt(np.mean(data[i:i + hop] ** 2)) if len(data[i:i + hop]) else 0 for i in range(0, len(data), hop)])
    ref = np.percentile(rms[rms > 0], 85) if (rms > 0).any() else 1
    track = []
    for i, r in enumerate(rms):
        level = 2 if r > ref * 0.55 else (1 if r > ref * 0.2 else 0)
        blink = 1 if (i % int(FPS * 3.7) == 0 and i > 0) else 0
        track.append((level, blink))
    return track


# ---------------------------------------------------------------- 音声と字幕
def split_sentences(say):
    if LANG == "en":
        parts = re.split(r"(?<=[.!?])\s+", say.replace("\n", " "))
    else:
        parts = re.split(r"(?<=[。！？])", say.replace("\n", ""))
    return [p.strip() for p in parts if p.strip()]


def pick_voice(ctx, vid):
    """台本の voice（名前）から声を決める。なければ、同じ言語の一覧から動画のidで1つ選ぶ。"""
    import hashlib
    roster = yaml.safe_load((ROOT / "video" / "voices.yaml").read_text(encoding="utf-8"))["voices"]
    lang = ctx.get("lang", "ja")
    want = ctx.get("voice")
    if want not in (None, "", "random"):
        for v in roster:
            if want == v.get("name") or want == v.get("id"):
                return v
    # 指定が無ければ、同じ言語でランダムの対象（random: false 以外）から、動画の id で1つ選ぶ
    same = [v for v in roster if v.get("lang", "ja") == lang and v.get("random", True) is not False] or roster
    return same[int(hashlib.md5(vid.encode()).hexdigest(), 16) % len(same)]


# 話す速さの標準（利用者の指定で 1.2 倍）。台本の speed で上書きできる
SPEED_DEFAULT = 1.1
# 日本語の読み替え（合成音声が英字と、読み方が2つ以上ある漢字を読み違えるので、読みに直してから渡す。字幕は元のまま）。
# 表は video/readings.yaml。台本の readings:（同じ形の一覧）があれば、その動画だけ先に当てる
_READINGS_CACHE = {}


def load_readings(extra=None):
    """読み替えの一覧を、(正規表現, 置き換え) の順で返す。台本の分 → 表の分の順。長い from から当てる"""
    key = id(extra) if extra else 0
    if key in _READINGS_CACHE:
        return _READINGS_CACHE[key]
    rows = []
    path = ROOT / "video" / "readings.yaml"
    table = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("readings", []) if path.exists() else []
    for src in (extra or [], table):
        part = []
        for r in src:
            if isinstance(r, dict) and "from" in r and "to" in r:
                part.append((str(r["from"]), str(r["to"]), bool(r.get("regex"))))
            elif isinstance(r, (list, tuple)) and len(r) >= 2:
                part.append((str(r[0]), str(r[1]), False))
        # 長い文字列から先に当てる（「真値」を「値」より先に）。正規表現は書いた順のまま、その後ろに
        plain = sorted([x for x in part if not x[2]], key=lambda x: -len(x[0]))
        rows += [(re.compile(re.escape(a)), b) for a, b, _ in plain]
        rows += [(re.compile(a), b) for a, b, _ in part if _]
    _READINGS_CACHE[key] = rows
    return rows


def speakable(text_, ctx=None):
    """合成音声に渡す文。日本語は英字と読み違えやすい漢字を読みに直す。英語はそのまま。"""
    if LANG != "ja":
        return text_
    out = text_
    for pat, rep in load_readings((ctx or {}).get("readings")):
        out = pat.sub(rep, out)
    return out


def sbv2_python():
    return os.environ.get("SBV2_PY", sys.executable)


def synth_batch(items, ctx):
    """Style-Bert-VITS2 は、モデルの読み込みに時間がかかるので、動画1本分の文をまとめて合成する。items は [(文, 出力wav), ...]"""
    voice = ctx["_voice"]
    todo = [(t, Path(w)) for t, w in items if not Path(w).exists()]
    if voice.get("engine") != "sbv2" or not todo:
        return
    speed = ctx.get("speed", SPEED_DEFAULT)
    jobs = Path(todo[0][1]).parent / "sbv2_jobs.json"
    jobs.write_text(json.dumps([{"text": speakable(t, ctx), "out": str(w), "speed": speed} for t, w in todo], ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sbv2_python(), str(ROOT / "scripts" / "sbv2_tts.py"), "batch", voice["name"], str(jobs)],
                       capture_output=True, text=True, timeout=7200)
    if r.returncode or not all(w.exists() for _, w in todo):
        print(r.stdout[-800:], r.stderr[-1500:])
        sys.exit("音声の合成（Style-Bert-VITS2）に失敗しました")


def synth(text_, out_wav, ctx):
    voice = ctx["_voice"]
    speed = ctx.get("speed", SPEED_DEFAULT)
    text_ = speakable(text_, ctx)
    if voice.get("engine") == "sbv2":
        r = subprocess.run([sbv2_python(), str(ROOT / "scripts" / "sbv2_tts.py"), "one", voice["name"], text_, str(out_wav), str(speed)],
                           capture_output=True, text=True, timeout=1800)
        if out_wav.exists():
            return
        print(r.stderr[-800:])
        sys.exit("音声の合成（Style-Bert-VITS2）に失敗しました")
    if voice.get("engine") == "piper":
        model = Path(os.environ.get("PIPER_VOICE_DIR", str(ROOT / "piper_voices"))) / (voice["model"] + ".onnx")
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "piper_say.py"), str(model), text_, str(out_wav), str(speed),
                            str(voice.get("noise", 0.75)), str(voice.get("noise_w", 0.9))],
                           capture_output=True, text=True, timeout=600)
        if out_wav.exists():
            return
        # 英語の声は VOICEVOX に回さない（id が無く、原因の分からない KeyError になっていた）
        print(r.stdout[-500:], r.stderr[-1500:])
        sys.exit("音声の合成（Piper）に失敗しました")
    vv = os.environ.get("VOICEVOX_PY")
    if vv:
        env = dict(os.environ)
        env["LD_LIBRARY_PATH"] = os.environ.get("VOICEVOX_LIB", "") + ":" + env.get("LD_LIBRARY_PATH", "")
        r = subprocess.run([vv, str(ROOT / "scripts" / "voicevox_tts.py"), str(voice["id"]), text_, str(out_wav), str(speed),
                            str(voice.get("pitch", 0)), str(voice.get("intonation", 1.15)), str(voice.get("pre", 0.08)), str(voice.get("post", 0.12))],
                           capture_output=True, text=True, env=env, timeout=600)
        if out_wav.exists():
            return
        print(r.stderr[-500:])
    import pyopenjtalk
    import scipy.io.wavfile as sw
    x, sr = pyopenjtalk.tts(text_, speed=speed)
    sw.write(str(out_wav), sr, x.astype(np.int16))


def sound_logo(out, sr):
    """2秒のサウンドロゴ「集中に切り替わる音」（2026-12-09 に佐藤さんが選んだ案5）。
    音がすっと下がって落ち着き（330→98Hz）、低い音（ソ、98Hz）に、1オクターブ上の鐘が重なって止まる。少し響きを付ける。"""
    n = int(sr * 2.0)
    t = np.arange(n) / sr

    def env(a, r, start, end):
        return np.clip((t - start) / a, 0, 1) * np.clip((end - t) / r, 0, 1) * (t >= start)

    f = 330 * np.exp(-t * 1.6) + 98 * (1 - np.exp(-t * 1.6))
    ph = 2 * np.pi * np.cumsum(f) / sr
    sweep = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * env(0.05, 0.4, 0, 1.1) * 0.6
    low = sum((np.sin(2 * np.pi * 98 * k * t) + np.sin(2 * np.pi * 98 * k * 1.002 * t)) / k ** 1.5 for k in range(1, 6))
    low = low * env(0.2, 0.5, 0.75, 1.75) * 0.6
    tt = np.clip(t - 0.8, 0, None)
    bell = (t >= 0.8) * np.exp(-tt * 2.5) * np.clip(tt / 0.004, 0, 1) * (
        np.sin(2 * np.pi * 196 * tt) + 0.5 * np.sin(2 * np.pi * 392 * tt) * np.exp(-tt * 3)
        + 0.25 * np.sin(2 * np.pi * 590 * tt) * np.exp(-tt * 5)) * 0.3
    x = sweep + low + bell
    wet = np.zeros_like(x)   # 短い響き（いくつかの遅れを重ねる）
    for d, g in ((0.029, 0.5), (0.037, 0.45), (0.041, 0.4), (0.053, 0.35), (0.067, 0.3)):
        k = int(sr * d)
        for j in range(1, 6):
            if k * j < n:
                wet[k * j:] += x[:-k * j] * g ** j
    x = x + 0.35 * wet / 5
    m = int(sr * 0.2)
    x[-m:] *= np.linspace(1, 0, m)
    x = (x / max(1e-6, np.abs(x).max()) * 0.5 * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())


def concat_wavs(wavs, gap, out):
    frames, sr, sw = [], None, None
    for p in wavs:
        with wave.open(str(p)) as w:
            sr, sw = w.getframerate(), w.getsampwidth()
            frames.append(w.readframes(w.getnframes()))
            frames.append(b"\x00" * int(sr * gap) * sw)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(sw)
        w.setframerate(sr)
        w.writeframes(b"".join(frames))


def wav_len(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def ass_time(t):
    h, m = divmod(t, 3600)
    m, s = divmod(m, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


# 字幕の帯は下の150px。2行なら52px、3行なら40pxの文字で収まる
SUB_FONT = {1: 52, 2: 52, 3: 40}


def ass_head(max_lines=2):
    size = SUB_FONT.get(max_lines, 40)
    margin = 40 if max_lines <= 2 else 24
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans CJK JP,{size},&H00F7F5F2,&H00FFFFFF,&H00241509,&H00000000,-1,0,0,0,100,100,0,0,1,1,0,2,100,100,{margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def subtitle_chunks(sent, units=30, max_lines=2):
    """1文を、字幕に収まる塊（max_lines 行以内）に分ける。切り捨てない。
    長い文は読点（英語はカンマ）で分け、それでも長ければ行の切れ目で分ける。"""
    if len(wrap(sent, units)) <= max_lines:
        return [sent]
    if LANG == "en":
        pieces, joiner = re.split(r"(?<=[,;:])\s+", sent), " "
    else:
        pieces, joiner = [p for p in re.split(r"(?<=、)", sent) if p], ""
    chunks, cur = [], ""
    for p in pieces:
        cand = (cur + joiner + p) if cur else p
        if cur and len(wrap(cand, units)) > max_lines:
            chunks.append(cur)
            cur = p
        else:
            cur = cand
    if cur:
        chunks.append(cur)
    out = []
    for c in chunks:
        ls = wrap(c, units)
        if len(ls) <= max_lines:
            out.append(c)
            continue
        # 読点で分けても長い塊は、ほぼ同じ長さの n 個に分ける（最後だけ1語、にならないように）
        n = -(-len(ls) // max_lines)
        tokens = c.split() if LANG == "en" else list(c)
        target = len(tokens) / n
        groups, cur = [], []
        for tk in tokens:
            cur.append(tk)
            if len(groups) < n - 1 and len(cur) >= target:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        out += [joiner.join(g) for g in groups]
    return out


def subtitle_events(a, b, sent, units=30, max_lines=2):
    """1文の音声の区間 (a, b) を、塊ごとの字幕の区間に分ける。長さは文字数の割合で配る"""
    chunks = subtitle_chunks(sent, units, max_lines)
    weights = [max(1, len(c)) for c in chunks]
    total, t, ev = sum(weights), a, []
    for c, w in zip(chunks, weights):
        d = (b - a) * w / total
        ev.append((t, t + d, c))
        t += d
    return ev



# ---------------------------------------------------------------- 組み立て
def build(vid, slides_only=False):
    vdir = ROOT / "video" / vid
    ctx = yaml.safe_load((vdir / "script.yaml").read_text(encoding="utf-8"))
    global LANG
    LANG = ctx.get("lang", "ja")
    ctx["_voice"] = pick_voice(ctx, vid)
    print(f"声：{ctx['_voice']['name']}（{ctx['_voice']['credit']}）")
    for s in ctx["scenes"]:
        if s["kind"] == "cta":
            s.setdefault("credits", [])
            s["credits"] = [c for c in s["credits"] if not any(k in c for k in ("VOICEVOX", "Piper", "Style-Bert-VITS2", "AivisSpeech"))] + [L[LANG]["credit"](ctx["_voice"])]
    work = vdir / "_work"
    work.mkdir(exist_ok=True)
    scenes = ctx["scenes"]
    # 資格の案内を、必ず最後に入れる（台本に無くても自動で足す。cert: false で外せる）
    # 運営・監修メンバーの出身を、表紙のすぐ後（表紙が無ければ先頭）に入れる（2026-12-19 佐藤さんの依頼。team: false で外せる）
    if ctx.get("team", True) and not any(sc["kind"] == "team" for sc in scenes):
        scenes.insert(1 if scenes and scenes[0]["kind"] == "cover" else 0, team_scene(ctx))
    if ctx.get("intro", True) and not any(sc["kind"] == "intro" for sc in scenes):
        pos = 0 if ctx.get("intro_first") else next((i + 1 for i, sc in enumerate(scenes[:2]) if sc["kind"] == "team"), 1 if scenes and scenes[0]["kind"] == "cover" else 0)
        scenes.insert(pos, intro_scene(ctx, vid))
    if ctx.get("promo", True) is not False and not any(sc["kind"] == "promo" for sc in scenes):
        mid = [i for i, sc in enumerate(scenes) if sc["kind"] not in ("cover", "cta", "cert", "intro", "team")]
        if len(mid) >= 4:   # 本編が短い動画には入れない
            scenes.insert(mid[len(mid) // 2] + 1, promo_scene(ctx, vid))
    if ctx.get("cert", True) and not any(sc["kind"] == "cert" for sc in scenes):
        for sc in scenes:   # 締めの「ご視聴ありがとうございました」は、資格の案内の側で言う（二重に言わない）
            if sc["kind"] == "cta" and sc.get("say"):
                sc["say"] = re.sub(r"\s*(ご視聴ありがとうございました[。！]?|Thanks for watching[.!]?)\s*$", "", sc["say"].strip())
        scenes.append(cert_scene(ctx, vid))
    body_idx = [i for i, sc in enumerate(scenes) if sc["kind"] not in ("cover", "cta", "cert", "intro", "promo", "team")]
    agenda = [sc.get("heading", "") for i, sc in enumerate(scenes) if i in body_idx]
    for i, s in enumerate(scenes):
        CURRENT.clear()
        CURRENT.update({"n": len(scenes), "i": i, "agenda": agenda,
                        "agenda_pos": body_idx.index(i) if i in body_idx else None})
        png = work / f"slide_{i:02d}.png"
        svg_to_png(SLIDES[s["kind"]](s, ctx), png)
    print(f"スライド {len(scenes)} 枚")
    if slides_only:
        return
    # 案内役の顔は、既定では出さない（口が動くだけの顔は学習の助けにならないため。台本に avatar: true で出せる）
    avatars = build_avatar_frames(work) if ctx.get("avatar") or any(sc.get("avatar") for sc in scenes) else None
    # Style-Bert-VITS2 の声は、全部の文をまとめて先に合成する（モデルの読み込みを1回で済ませる）
    vkey = ctx["_voice"].get("id", ctx["_voice"]["name"])
    synth_batch([(sent, work / f"s{i:02d}_{j:02d}_{vkey}.wav")
                 for i, sc in enumerate(scenes) for j, sent in enumerate(split_sentences(sc.get("say", "")))], ctx)
    parts, scene_starts, scene_lengths = [], [], []
    for i, s in enumerate(scenes):
        say = s.get("say", "")
        sentences = split_sentences(say)
        # 字幕の開始は、実際の音声に合わせる：冒頭（サウンドロゴ2秒か無音0.5秒）＋その後の間0.35秒
        lead_dur = 2.0 if i == 0 else 0.5
        wavs, times, t = [], [], lead_dur + 0.35
        for j, sent in enumerate(sentences):
            wv = work / f"s{i:02d}_{j:02d}_{ctx['_voice'].get('id', ctx['_voice']['name'])}.wav"
            if not wv.exists():
                synth(sent, wv, ctx)
            d = wav_len(wv)
            times.append((t, t + d, sent))
            t += d + 0.35
            wavs.append(wv)
        audio = work / f"audio_{i:02d}.wav"
        lead = work / "lead.wav"
        with wave.open(str(wavs[0])) as w0:
            sr0, sw0 = w0.getframerate(), w0.getsampwidth()
        if i == 0:
            sound_logo(lead, sr0)   # 最初の場面だけ、決まった音で始める
        else:
            with wave.open(str(lead), "wb") as w:
                w.setnchannels(1); w.setsampwidth(sw0); w.setframerate(sr0); w.writeframes(b"\x00" * int(sr0 * 0.5) * sw0)
        concat_wavs([lead] + wavs, 0.35, audio)
        scene_starts.append(sum(scene_lengths))
        scene_lengths.append(wav_len(audio) + 0.4)
        total = wav_len(audio) + 0.4
        # 字幕
        ass = work / f"sub_{i:02d}.ass"
        max_lines = int(s.get("sub_lines", ctx.get("sub_lines", 2)))   # 台本に sub_lines: 3 で3行（文字は小さくなる）
        ev = []
        for a, b, sent in times:
            segs = subtitle_events(a, b, sent, 30, max_lines)
            for k, (sa, sb, chunk) in enumerate(segs):
                tail = 0.3 if k == len(segs) - 1 else 0.0   # 最後の塊だけ、音声の後に少し残す
                joined = "\\N".join(wrap(chunk, 30)[:max_lines])
                ev.append(f"Dialogue: 0,{ass_time(sa)},{ass_time(sb + tail)},Sub,,0,0,0,,{joined}")
        ass.write_text(ass_head(max_lines) + "\n".join(ev) + "\n", encoding="utf-8")
        # アバターの口
        out = work / f"scene_{i:02d}.mp4"
        show_avatar = s.get("avatar", ctx.get("avatar", False)) and s["kind"] not in ("cover", "cta")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", f"slide_{i:02d}.png"]
        if show_avatar:
            track = mouth_track(audio)
            lst = work / f"avatar_{i:02d}.txt"
            lines = [f"file '{avatars[(level, blink)].name}'\nduration {1 / FPS:.4f}" for level, blink in track]
            lines.append(f"file '{avatars[(0, 0)].name}'\nduration 0.5")
            lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
            cmd += ["-f", "concat", "-safe", "0", "-i", lst.name, "-i", audio.name,
                    "-filter_complex", f"[0:v][1:v]overlay={AVATAR_X}:{AVATAR_Y}:shortest=1[a];[a]ass={ass.name}[v]", "-map", "[v]", "-map", "2:a"]
        else:
            cmd += ["-i", audio.name, "-filter_complex", f"[0:v]ass={ass.name}[v]", "-map", "[v]", "-map", "1:a"]
        cmd += ["-t", f"{total:.2f}",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-r", "25",
               "-c:a", "aac", "-b:a", "128k", out.name]
        r = subprocess.run(cmd, cwd=work, capture_output=True, text=True)
        if r.returncode:
            print(r.stderr[-800:])
            sys.exit(1)
        parts.append(out)
        print(f"  場面 {i + 1}/{len(scenes)}：{total:.0f}秒")
    lst = work / "all.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    final = vdir / f"{vid}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", str(final.resolve())],
                   cwd=work, check=True)
    write_companions(vid, vdir, ctx, scenes, scene_starts, body_idx, agenda, work)
    print(f"できました：{final.relative_to(ROOT)}（{wav_len_mp4(final):.0f}秒）")


def hms(t):
    m, sec = divmod(int(t), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def seo_title(ctx, vid):
    """YouTube 用の題名。検索されやすいように、キーワード（衛星／satellite など）を必ず含め、長さを抑える。
    台本の yt_title があればそれを使う。無ければ title を使い、キーワードが無ければ末尾に足す。"""
    t = (ctx.get("yt_title") or ctx["title"]).strip()
    keys = L[LANG]["seo_keys"]
    if ctx.get("series") != "EXAM" and not any(k.lower() in t.lower() for k in keys):   # 検定対策は検定の名前が検索の言葉
        t = t + L[LANG]["seo_suffix"]
    limit = 40 if LANG == "ja" else 70
    if len(t) > limit:
        print(f"注意：題名が長めです（{len(t)}字、目安 {limit}字以内）。検索結果で切れることがあります：{t}")
    return t[:100]


def write_companions(vid, vdir, ctx, scenes, starts, body_idx, agenda, work):
    """動画と一緒に使うもの：説明欄（章立て、リンク、表記）、全文、サムネイル。"""
    site = yaml.safe_load((ROOT / "_variables.yml").read_text(encoding="utf-8"))["site"]
    cta = next((sc for sc in scenes if sc["kind"] == "cta"), {})
    link = cta.get("url_full") or cta.get("url", "")
    if link and "utm_" not in link:
        base, _, frag = link.partition("#")
        link = ("https://" if not base.startswith("http") else "") + base + ("&" if "?" in base else "?") + f"utm_source=youtube&utm_medium=video&utm_campaign={vid}" + (("#" + frag) if frag else "")
    chapters = [f"{hms(starts[i])} {scenes[i].get('heading') or ctx['title']}" for i in range(len(scenes))]
    yt_title = seo_title(ctx, vid)
    cert = next((sc for sc in scenes if sc["kind"] == "cert"), None)
    desc = [yt_title, ""]
    if top_link(ctx, vid):
        desc += top_link(ctx, vid) + [""]
    if ctx.get("summary"):
        desc += [L[LANG]["summary_head"], ctx["summary"], ""]
    if cta.get("action"):
        desc += [f"▶ {cta['action']}", link, ""]
    # 台本の links:（[{label, url}]）。呼びかけのほかに、概要欄にだけ載せるリンク（無料の講座、本など）
    for lk in ctx.get("links") or []:
        u = lk.get("url", "")
        if u and "utm_" not in u:   # # より前に付ける（学習画面は #ch01/s1 の形で開くため）
            base, _, frag = u.partition("#")
            u = base + ("&" if "?" in base else "?") + f"utm_source=youtube&utm_medium=video&utm_campaign={vid}" + (("#" + frag) if frag else "")
        desc += [f"▶ {lk.get('label', '')}", u, ""]
    if cert:
        a, b = cert["_names"]
        cert_link = cert.get("url_full", "")
        if cert_link and "utm_" not in cert_link:
            cert_link += ("&" if "?" in cert_link else "?") + f"utm_source=youtube&utm_medium=video&utm_campaign={vid}&utm_content=cert"
        desc += [cert.get("_desc") or L[LANG]["cert_desc"](a, b), cert_link, ""]
    site_url = site.get("url_en", "") if LANG == "en" else (site.get("video_url") or site.get("url", ""))
    # 「について」の各行の講座のサイトのリンクにも印を付ける（about-1 から順に）
    about = [re.sub(r"https://(?:satellite-to-decision\.com|spacify-jp\.github\.io/sdb-course)/\S*", lambda m, i=i: yt_tag(m.group(0), vid, f"about-{i}"), ln)
             for i, ln in enumerate(L[LANG]["about_body"], 1)]
    desc += [L[LANG]["about_head"]] + about
    desc += [L[LANG]["about_site"] + site_url + ("&" if "?" in site_url else "?") + f"utm_source=youtube&utm_medium=video&utm_campaign={vid}&utm_content=about"]
    if cert and LANG == "en":
        desc += [L[LANG]["about_cert"] + cert.get("url_full", "")]
    desc += [""]
    desc += [L[LANG]["chapters"]] + chapters + [""]
    if cta.get("credits"):
        desc += [L[LANG]["src_head"]] + cta["credits"] + [""]
    desc += L[LANG]["foot"]
    (vdir / "description.txt").write_text("\n".join(desc) + "\n", encoding="utf-8")
    try:
        seo = yaml.safe_load((ROOT / "data" / "seo_keywords.yaml").read_text(encoding="utf-8")) or {}
        seo_tags = [("衛星データ " + w if LANG == "ja" else "satellite data " + w) for w in ((seo.get("video") or {}).get(LANG) or [])]
    except Exception:
        seo_tags = []
    tags = list(dict.fromkeys(list(ctx.get("tags") or []) + L[LANG]["tags"] + seo_tags + [t for t in (ctx.get("kicker"), ctx.get("series")) if t]))
    (vdir / "meta.json").write_text(json.dumps({"title": yt_title, "tags": tags[:30]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tr = [f"# {ctx['title']}", "", L[LANG]["transcript"], ""]
    for sc in scenes:
        if sc.get("heading") and sc["kind"] not in ("cover",):
            tr.append(f"## {sc['heading']}\n")
        tr.append(sc.get("say", "").strip() + "\n")
    (vdir / "transcript.md").write_text("\n".join(tr), encoding="utf-8")
    make_thumbnail(ctx, vdir)


def make_thumbnail(ctx, vdir):
    """サムネイル（thumbnail.png）。台本の thumb（10字以内の短い文）を大きく出す
    日本語の動画は、遊び心の型を動画ごとに変える（scripts/thumb_styles.py。2026-12-10）。英語の動画は今までどおり"""
    if ctx.get("lang", "ja") != "en":
        import thumb_styles
        svg, style = thumb_styles.make(ctx, vdir.name, W, H)
        svg_to_png(svg, vdir / "thumbnail.png")
        print(f"サムネイルの型：{style}")
        return
    thumb = ctx.get("thumb") or ctx["title"]
    lines = wrap(thumb, 10)[:2]
    size = 150 if len(lines) == 1 else 120
    body = [f'<rect width="{W}" height="{H}" fill="{NAVY}"/>',
            f'<circle cx="{W - 100}" cy="{H + 200}" r="700" fill="none" stroke="{LINE}" stroke-width="4"/>',
            f'<circle cx="{W - 100}" cy="{H + 200}" r="900" fill="none" stroke="{LINE}" stroke-width="4"/>',
            logo(1620, 230, 0.42),
            f'<rect x="100" y="150" width="14" height="{size * 1.25 * len(lines) + 40:.0f}" fill="{ORANGE}" transform="translate(0,{H/2 - size * 1.25 * len(lines) / 2 - 20 - 150})"/>',
            text(150, H / 2 - size * 1.25 * len(lines) / 2 + size * 0.85, lines, size, WHITE, "900", lh=1.25),
            text(100, H - 120, ctx["series"] + ("　" + ctx.get("kicker", "")) + (f"　{ctx['number']:03d}" if ctx.get("number") else ""), 36, ORANGE, "bold", family=MONO),
            text(W - 100, H - 120, "Satellite to Decision", 36, WHITE, "bold", anchor="end")]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">{"".join(body)}</svg>')
    svg_to_png(svg, vdir / "thumbnail.png")

def wav_len_mp4(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)], capture_output=True, text=True)
    return float(json.loads(r.stdout)["format"]["duration"])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    if "--thumb" in sys.argv:   # サムネイルだけ作り直す（投稿済みの動画の改善用）
        c = yaml.safe_load((ROOT / "video" / sys.argv[1] / "script.yaml").read_text(encoding="utf-8"))
        LANG = c.get("lang", "ja")
        make_thumbnail(c, ROOT / "video" / sys.argv[1])
        print("サムネイルを作り直しました")
    else:
        build(sys.argv[1], "--slides" in sys.argv)
