#!/usr/bin/env python3
"""note の「LP の型」の図（縦長のパネル、幅1080）を、記事フォルダの panels.yaml から作る。

使い方：
  python scripts/note_panels.py note-funnel/<フォルダ>        panels.yaml → <名前>.png（thumbnail と ban-cta も）

決まりは patterns/outputs/note_funnel.md の「画像の作り方：LP の型」。1枚に1つのこと：
小見出し（kicker）→ 見出し（h）→ 2〜3行（t。**太字**）→ 図か写真。説明は本文の文字にも書く。

panels.yaml の形：
  thumbnail: {kicker: 衛星データの基本用語, h: "空間分解能<br>とは", sub: "…", photo: s2d-xxx.jpg}
  panels:
    - {name: p01, bg: white|pale|navy, kicker: …, h: …, t: …,
       checks: [..],                       # チェックリスト（こんなこと、ありませんか）
       photo: s2d-xxx.jpg, photo_h: 520,   # 写真（記事フォルダか note-funnel/_photos/。生成AIなら自動で注記）
       pair: [{photo: a.jpg, t: 見出し, d: 説明}, {…}],   # 2つの対比
       cards: [{tag: "1", t: 見出し, d: 説明}],
       bars: [{name: …, sub: …, label: "幅 25km", value: 25}],   # 棒の長さは value の比
       nums: [{tag: 低軌道, num: "30cm〜100km", note: …}],
       quiz: {choices: [ア…, イ…], answer: "答えは エ", why: …},
       svg: "<svg …>",                     # 手で描く図（模式図と書く）
       steps: [{t: 項目, d: 説明, hl: true, badge: 札, mark: "✕"}],  # 番号つきの一覧を図に（hl＝強調、mark＝番号の代わりの印。cols: 1|2）
       table: {head: [..], rows: [[..]], hl: [行の番号]},   # 表は note で崩れるので、必ずこれで図にする
       src: 出典, note: 注記}
  cta: {name: ban-cta-ch02, kicker: 無料・登録なし, h: …, t: …, btn: "第2章を無料で読む"}
"""
import base64, html, json, os, re, subprocess, sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "note-funnel" / "_photos"
NAVY, BLUE, GOLD, PALE, INK = "#12314f", "#1f5f99", "#e0a21b", "#eef3f8", "#1c2833"
CSS = f"""*{{margin:0;box-sizing:border-box}} body{{font-family:'Noto Sans CJK JP','Hiragino Sans',sans-serif;color:{INK};background:#fff}}
.p{{width:1080px;padding:72px 72px 64px;background:#fff;position:relative}} .p.pale{{background:{PALE}}} .p.navy{{background:{NAVY};color:#fff}}
.k{{display:inline-block;font-weight:900;font-size:30px;color:{BLUE};letter-spacing:.08em;border-bottom:4px solid {GOLD};padding-bottom:6px}} .navy .k{{color:{GOLD}}}
.h{{font-weight:900;font-size:72px;line-height:1.32;color:{NAVY};margin-top:22px}} .navy .h{{color:#fff}}
.t{{font-size:38px;line-height:1.75;margin-top:26px;font-weight:500}} .t b{{color:{BLUE};font-weight:900}} .navy .t b{{color:{GOLD}}}
.ph{{position:relative;margin-top:40px}} .ph img{{width:100%;border-radius:18px;display:block;object-fit:cover}}
.ai{{position:absolute;right:16px;bottom:16px;font-size:22px;background:rgba(18,49,79,.85);color:#fff;padding:4px 14px;border-radius:999px}}
.note{{font-size:24px;color:#5b6b7a;margin-top:18px;line-height:1.6}} .navy .note{{color:#b9c6d4}}
.chk{{margin-top:34px}} .chk div{{display:flex;gap:22px;align-items:flex-start;font-size:38px;line-height:1.6;font-weight:700;padding:22px 0;border-bottom:2px solid #d5dee8}}
.chk i{{flex:none;width:52px;height:52px;border:5px solid {BLUE};border-radius:8px;position:relative;margin-top:4px}}
.chk i:after{{content:"";position:absolute;left:12px;top:-6px;width:16px;height:34px;border:solid {GOLD};border-width:0 8px 8px 0;transform:rotate(40deg)}}
.row{{display:flex;gap:28px;margin-top:36px}} .row>div{{flex:1}}
.card{{background:#fff;color:{INK};border-radius:18px;padding:30px;box-shadow:0 4px 18px rgba(18,49,79,.12);margin-top:22px}}
.card .ct{{font-weight:900;font-size:40px;color:{NAVY}}} .card .cd{{font-size:32px;line-height:1.6;margin-top:10px}} .card .cd b{{color:{BLUE}}}
.tag{{display:inline-block;background:{GOLD};color:{NAVY};font-weight:900;font-size:28px;padding:4px 16px;border-radius:6px;margin-right:12px}}
.num{{font-weight:900;font-size:58px;margin-top:14px;color:{BLUE}}} .navy .num{{color:{GOLD}}}
.bar .bn{{font-weight:900;font-size:36px;color:{NAVY}}} .navy .bar .bn{{color:#fff}} .bar .bs{{font-weight:700;font-size:30px;color:#5b6b7a;margin-left:16px}}
.bar .bb{{display:flex;align-items:center;gap:16px;margin-top:10px}} .bar .bb div{{height:44px;background:{BLUE};border-radius:8px}} .bar .bb b{{font-size:34px;color:{BLUE}}}
.btn{{display:block;text-align:center;background:{GOLD};color:{NAVY};font-weight:900;font-size:46px;padding:30px;border-radius:999px;margin-top:44px}}
.st{{display:grid;gap:20px;margin-top:36px}} .st.c2{{grid-template-columns:1fr 1fr}}
.st>div{{display:flex;gap:20px;align-items:flex-start;background:#fff;border:3px solid #d5dee8;border-radius:18px;padding:24px 26px}}
.pale .st>div{{border-color:#fff}} .st>div.hl{{border:5px solid {GOLD};background:#fffaf0}}
.st .n{{flex:none;width:64px;height:64px;border-radius:50%;background:{NAVY};color:#fff;font-weight:900;font-size:36px;display:flex;align-items:center;justify-content:center}}
.st .hl .n{{background:{GOLD};color:{NAVY}}} .st .tt{{font-weight:900;font-size:36px;line-height:1.45;color:{NAVY}}} .st .dd{{font-size:28px;line-height:1.55;margin-top:6px;color:#36506b}}
.st .bd{{display:inline-block;background:{GOLD};color:{NAVY};font-size:22px;font-weight:900;padding:2px 12px;border-radius:6px;margin-left:10px;vertical-align:middle}}
table.tb{{width:100%;border-collapse:separate;border-spacing:0;margin-top:36px;font-size:34px;line-height:1.55;border-radius:18px;overflow:hidden;border:3px solid {NAVY}}}
.tb th{{background:{NAVY};color:#fff;font-weight:900;padding:20px 22px;text-align:left}} .tb td{{padding:20px 22px;border-top:2px solid #d5dee8;background:#fff;vertical-align:top}}
.tb tr:nth-child(even) td{{background:{PALE}}} .tb td:first-child{{font-weight:900;color:{NAVY}}} .tb tr.hl td{{background:#fff4d6}} .tb td b{{color:{BLUE}}}
.src{{font-size:22px;color:#6b7b8a;margin-top:26px;line-height:1.6}} .navy .src{{color:#9fb0c2}}
"""


def md(s):
    s = html.escape(str(s or ""), quote=False).replace("&lt;br&gt;", "<br>")
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def uri(folder, name):
    for d in (folder, PHOTOS):
        p = d / name
        if p.exists():
            kind = "png" if p.suffix == ".png" else "jpeg"
            return f"data:image/{kind};base64," + base64.b64encode(p.read_bytes()).decode(), d == PHOTOS
    raise SystemExit(f"写真が見つかりません：{name}（記事フォルダか note-funnel/_photos/ に置く）")


def photo(folder, name, h=520, pos="center"):
    src, ai = uri(folder, name)
    return (f'<div class="ph"><img style="height:{h}px;object-position:{pos}" src="{src}">'
            + ('<span class="ai">イメージ（生成AI）</span>' if ai or name.startswith("s2d-") else "") + "</div>")


def panel(folder, p):
    out = [f'<div class="p {p.get("bg", "white")}">']
    if p.get("kicker"): out.append(f'<span class="k">{md(p["kicker"])}</span>')
    if p.get("h"): out.append(f'<div class="h">{md(p["h"])}</div>')
    if p.get("t"): out.append(f'<div class="t">{md(p["t"])}</div>')
    if p.get("checks"):
        out.append('<div class="chk">' + "".join(f"<div><i></i>{md(c)}</div>" for c in p["checks"]) + "</div>")
    if p.get("photo"): out.append(photo(folder, p["photo"], p.get("photo_h", 520), p.get("photo_pos", "center")))
    if p.get("svg"): out.append(f'<div style="margin-top:36px">{p["svg"]}</div>')
    if p.get("pair"):
        out.append('<div class="row">' + "".join(
            f'<div>{photo(folder, x["photo"], 420) if x.get("photo") else ""}<div class="card"><div class="ct">{md(x.get("t"))}</div><div class="cd">{md(x.get("d"))}</div></div></div>'
            for x in p["pair"]) + "</div>")
    if p.get("nums"):
        out.append('<div class="row">' + "".join(
            f'<div><span class="tag">{md(x.get("tag"))}</span><div class="num">{md(x.get("num"))}</div><div class="note">{md(x.get("note"))}</div></div>'
            for x in p["nums"]) + "</div>")
    if p.get("bars"):
        mx = max(float(b["value"]) for b in p["bars"]) or 1
        out.append("".join(
            f'<div class="bar" style="margin-top:30px"><div class="bn">{md(b["name"])}<span class="bs">{md(b.get("sub"))}</span></div>'
            f'<div class="bb"><div style="width:{max(24, int(700 * float(b["value"]) / mx))}px"></div><b>{md(b.get("label"))}</b></div></div>'
            for b in p["bars"]))
    if p.get("cards"):
        out.append("".join(
            f'<div class="card"><div class="ct">{("<span class=tag>" + md(c["tag"]) + "</span>") if c.get("tag") else ""}{md(c.get("t"))}</div><div class="cd">{md(c.get("d"))}</div></div>'
            for c in p["cards"]))
    if p.get("quiz"):
        q = p["quiz"]
        out.append('<div class="t" style="font-size:36px">' + "<br>".join(md(c) for c in q.get("choices", [])) + "</div>")
        out.append(f'<div class="card" style="background:{PALE};box-shadow:none"><div class="ct">{md(q.get("answer"))}</div><div class="cd">{md(q.get("why"))}</div></div>')
    if p.get("steps"):
        cols = "c2" if p.get("cols", 1) == 2 else ""
        out.append(f'<div class="st {cols}">' + "".join(
            f'<div class="{"hl" if x.get("hl") else ""}"><span class="n">{x.get("mark", i + 1)}</span><div>'
            f'<div class="tt">{md(x.get("t"))}{("<span class=bd>" + md(x["badge"]) + "</span>") if x.get("badge") else ""}</div>'
            f'{("<div class=dd>" + md(x["d"]) + "</div>") if x.get("d") else ""}</div></div>'
            for i, x in enumerate(p["steps"])) + "</div>")
    if p.get("table"):
        tb, hl = p["table"], set(p["table"].get("hl") or [])
        w = tb.get("widths")
        cg = "<colgroup>" + "".join(f'<col style="width:{x}">' for x in w) + "</colgroup>" if w else ""
        out.append(f'<table class="tb">{cg}<tr>' + "".join(f"<th>{md(h)}</th>" for h in tb.get("head", [])) + "</tr>" + "".join(
            f'<tr class="{"hl" if i + 1 in hl else ""}">' + "".join(f"<td>{md(c)}</td>" for c in r) + "</tr>"
            for i, r in enumerate(tb.get("rows", []))) + "</table>")
    if p.get("note"): out.append(f'<div class="note">{md(p["note"])}</div>')
    if p.get("src"): out.append(f'<div class="src">出典：{md(p["src"])}</div>')
    out.append("</div>")
    return "".join(out)


def thumb(folder, t):
    src, ai = uri(folder, t["photo"]) if t.get("photo") else ("", False)
    img = f'<img src="{src}" style="position:absolute;right:0;top:0;width:640px;height:670px;object-fit:cover">' if src else ""
    lab = '<span class="ai">イメージ（生成AI）</span>' if src and (ai or t["photo"].startswith("s2d-")) else ""
    return (f'<div class="p" style="width:1280px;height:670px;padding:0;overflow:hidden">{img}'
            f'<div style="position:absolute;left:64px;top:80px;width:560px"><span class="k">{md(t.get("kicker"))}</span>'
            f'<div class="h" style="font-size:{t.get("fs", 80)}px">{md(t.get("h"))}</div><div class="t" style="font-size:36px">{md(t.get("sub"))}</div></div>'
            f'<div style="position:absolute;left:64px;bottom:40px;font-size:24px;font-weight:700;color:#6b7b8a;letter-spacing:.08em">Satellite to Decision</div>{lab}</div>')


def cta(c):
    return (f'<div class="p navy"><span class="k">{md(c.get("kicker"))}</span><div class="h">{md(c.get("h"))}</div>'
            f'<div class="t">{md(c.get("t"))}</div><span class="btn">ここをタップ！ {md(c.get("btn"))} →</span></div>')


def main(folder: Path):
    spec = yaml.safe_load((folder / "panels.yaml").read_text(encoding="utf-8"))
    jobs, tmp = [], folder / ".panels"
    tmp.mkdir(exist_ok=True)
    items = [(p["name"], panel(folder, p), 1080) for p in spec.get("panels", [])]
    if spec.get("thumbnail"): items.append(("thumbnail", thumb(folder, spec["thumbnail"]), 1280))
    if spec.get("cta"): items.append((spec["cta"].get("name", "ban-cta"), cta(spec["cta"]), 1080))
    for name, body, w in items:
        hp = tmp / f"{name}.html"
        hp.write_text(f"<meta charset=utf-8><style>{CSS}</style>{body}", encoding="utf-8")
        jobs.append({"html": str(hp.resolve()), "out": str((folder / f"{name}.png").resolve()), "w": w})
    js = tmp / "render.js"
    js.write_text("const {chromium}=require('playwright');const jobs=" + json.dumps(jobs) +
                  ";(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:800}});"
                  "for(const j of jobs){await p.setViewportSize({width:j.w,height:800});await p.goto('file://'+j.html);await p.waitForTimeout(150);"
                  "const el=await p.$('.p');await el.screenshot({path:j.out});console.log('ok',j.out)}await b.close()})();")
    env = {**os.environ}
    for d in ("/opt/node22/lib/node_modules", "/usr/local/lib/node_modules", "/usr/lib/node_modules"):
        if Path(d).exists():
            env["NODE_PATH"] = d
            break
    subprocess.run(["node", str(js)], check=True, env=env)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(Path(sys.argv[1]))
