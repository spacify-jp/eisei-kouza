"""一覧ページ（時事解説、ユースケース集、市場レポートの入口）と、左のメニューの表示名を作る。
scripts/build.py の nav から呼ばれる。見た目は design/site.scss の「一覧のカード」の節。

決めごと：絞り込み（フィルター）は有料版の機能なので付けない。代わりに、テーマや月でまとめて並べ、
ページの上の札（チップ）から、その場所へ飛べるようにする。"""
import html
import re

# テーマの短い名前と色（札に使う。白い文字が読める濃さにする）
THEMES = {
    "農業・食料": ("農業", "#3f8f3a"), "インフラ・建設": ("インフラ", "#2f5d94"), "防災": ("防災", "#d9480f"),
    "都市・行政": ("都市", "#6741d9"), "環境・水": ("環境", "#0b7285"), "水産・海洋": ("海洋", "#1864ab"),
    "生活・文化・その他": ("生活", "#a61e4d"), "林業・カーボン": ("森林", "#2b8a3e"),
    "エネルギー・資源": ("エネルギー", "#b35c00"), "保険・金融": ("金融", "#5f3dc4"),
    "公衆衛生・人道支援": ("衛生", "#c92a2a"), "安全保障・物流": ("安保", "#495057"),
}
STAGE_CLASS = {"商用": "c", "実証": "p", "研究": "r"}
REGION = {"国内": "国内", "海外": "海外", "両方": "国内・海外"}

# 時事解説の札：発表元と話題を、題名の言葉から拾う（先に書いたものを優先）
NEWS_ORG = [("JAXA", "JAXA"), ("ESA", "ESA"), ("NASA", "NASA"), ("国交省", "国交省"), ("国土交通省", "国交省"),
            ("農水省", "農水省"), ("農林水産省", "農水省"), ("内閣府", "内閣府"), ("経産省", "経産省"),
            ("経済産業省", "経産省"), ("環境省", "環境省"), ("総務省", "総務省"), ("文科省", "文科省"),
            ("防衛省", "防衛省"), ("デジタル庁", "デジタル庁"), ("気象庁", "気象庁"), ("国土地理院", "地理院"),
            ("林野庁", "林野庁"), ("水産庁", "水産庁"), ("コペルニクス", "Copernicus"), ("Copernicus", "Copernicus"),
            ("Sentinel", "Sentinel"), ("Landsat", "Landsat"), ("だいち", "だいち"), ("ALOS", "だいち"),
            ("みちびき", "みちびき"), ("PLATEAU", "PLATEAU"), ("宇宙戦略基金", "宇宙戦略基金"), ("EU", "EU")]
NEWS_TOPIC = [("SAR", "SAR"), ("レーダー", "SAR"), ("生成AI", "AI"), ("AI", "AI"), ("測位", "測位"),
              ("浸水", "防災"), ("災害", "防災"), ("防災", "防災"), ("農地", "農業"), ("農業", "農業"), ("作物", "農業"),
              ("森林", "森林"), ("地盤", "インフラ"), ("インフラ", "インフラ"), ("港湾", "インフラ"), ("海", "海洋"),
              ("船", "海洋"), ("温度", "環境"), ("気候", "環境"), ("公募", "調達・予算"), ("予算", "調達・予算"),
              ("調達", "調達・予算"), ("基金", "調達・予算"), ("方針", "制度"), ("答申", "制度"), ("制度", "制度")]
TOPIC_THEME = {"防災": "防災", "農業": "農業・食料", "森林": "林業・カーボン", "インフラ": "インフラ・建設",
               "海洋": "水産・海洋", "環境": "環境・水"}

esc = html.escape


def split_title(title):
    """長い題名を、見出し（前半）と補足（後半）に分ける。"""
    for sep in ("──", "——", "―――", "―"):
        if sep in title:
            a, b = title.split(sep, 1)
            return a.strip(), b.strip()
    m = re.match(r"^(.{8,}?[。：])(.+)$", title)
    if m:
        return m.group(1).rstrip("。："), m.group(2).strip()
    return title, ""


def clip(text, n):
    return text if len(text) <= n else text[: n - 1].rstrip("、。 ") + "…"


def news_tags(title):
    org = next((label for key, label in NEWS_ORG if key in title), None)
    topic = next((label for key, label in NEWS_TOPIC if key in title), None)
    return org, topic


def sensors(data):
    out = []
    if "SAR" in data or "レーダ" in data:
        out.append("SAR")
    if "光学" in data or "マルチスペクトル" in data or "熱赤外" in data:
        out.append("光学")
    if "測位" in data or "GNSS" in data:
        out.append("測位")
    return out


def theme_tag(theme, small=False):
    short, color = THEMES.get(theme, (theme, "#495057"))
    return f'<span class="s2d-tag{" s2d-tag-s" if small else ""}" style="background:{color}">{esc(short)}</span>'


def card(href, img, tags, title, sub="", date="", big=False):
    pic = (f'<span class="s2d-lc-img"><img src="{esc(img)}" alt="" loading="lazy" width="640" height="335"></span>'
           if img else '<span class="s2d-lc-img s2d-lc-noimg"></span>')
    meta = f'<span class="s2d-lc-date">{esc(date)}</span>' if date else ""
    return (f'<a class="s2d-lc{" s2d-lc-big" if big else ""}" href="{esc(href)}">{pic}'
            f'<span class="s2d-lc-body"><span class="s2d-lc-tags">{meta}{"".join(tags)}</span>'
            f'<span class="s2d-lc-title">{esc(title)}</span>'
            + (f'<span class="s2d-lc-sub">{esc(sub)}</span>' if sub else "") + "</span></a>")


def wrap(parts):
    return "```{=html}\n" + "\n".join(parts) + "\n```\n"


def jdate(d):
    y, m, day = str(d).split("-")
    return f"{int(y)}年{int(m)}月{int(day)}日"


# ---------- 時事解説 ----------
def news_index(items):
    """items: [{slug, date, title, thumb(bool)}]（新しい順）"""
    out = ['<div class="s2d-list">']
    months = {}
    for it in items:
        months.setdefault(str(it["date"])[:7], []).append(it)
    out.append('<nav class="s2d-chips" aria-label="月から探す">' + "".join(
        f'<a href="#m-{k}">{int(k[:4])}年{int(k[5:])}月<b>{len(v)}</b></a>' for k, v in months.items()) + "</nav>")
    first = True
    for k, group in months.items():
        out.append(f'<h2 class="s2d-sec" id="m-{k}">{int(k[:4])}年{int(k[5:])}月<span>{len(group)}本</span></h2>')
        out.append('<div class="s2d-grid">')
        for it in group:
            head, rest = split_title(it["title"])
            org, topic = news_tags(it["title"])
            tags = ([f'<span class="s2d-tag s2d-tag-org">{esc(org)}</span>'] if org else []) + \
                   ([theme_tag(TOPIC_THEME[topic]) if topic in TOPIC_THEME
                     else f'<span class="s2d-tag s2d-tag-line">{esc(topic)}</span>'] if topic else [])
            img = f"../note/{it['slug']}/thumbnail.png" if it["thumb"] else ""
            out.append(card(f"{it['slug']}.html", img, tags, head, rest, jdate(it["date"]), big=first))
            first = False
        out.append("</div>")
    out.append("</div>")
    return wrap(out)


def news_sidebar(items):
    """月ごとにまとめ、表示名を短くして、札を付ける。"""
    months, contents = {}, []
    for it in items:
        months.setdefault(str(it["date"])[:7], []).append(it)
    for k, group in months.items():
        rows = []
        for it in group:
            head, _ = split_title(it["title"])
            org, topic = news_tags(it["title"])
            tag = org or topic
            label = (f'<span class="s2d-tag s2d-tag-s s2d-tag-org">{esc(tag)}</span>' if tag else "") + esc(clip(head, 26))
            rows.append({"text": label, "href": f"news/{it['slug']}.qmd"})
        contents.append({"section": f'{int(k[:4])}年{int(k[5:])}月 <span class="s2d-n">{len(group)}</span>', "contents": rows})
    return contents


# ---------- ユースケース集 ----------
def case_tags(u, with_theme=False):
    tags = [theme_tag(u.get("theme", "その他"))] if with_theme else []
    st = u.get("stage", "")
    if st:
        tags.append(f'<span class="s2d-tag s2d-st-{STAGE_CLASS.get(st, "r")}">{esc(st)}</span>')
    tags += [f'<span class="s2d-tag s2d-tag-line">{esc(s)}</span>' for s in sensors(u.get("data", ""))]
    if u.get("region") in ("海外", "両方"):
        tags.append(f'<span class="s2d-tag s2d-tag-line">{esc(REGION[u["region"]])}</span>')
    return tags


def casebook_index(cases):
    """cases: usecases.yaml の行に、title・subtitle・date・thumb を足したもの。"""
    n = len(cases)
    by_theme = {}
    for u in cases:
        by_theme.setdefault(u.get("theme", "その他"), []).append(u)
    stage = {s: len([u for u in cases if u.get("stage") == s]) for s in ("商用", "実証", "研究")}
    out = ['<div class="s2d-list">',
           '<div class="s2d-stats">'
           f'<span><b>{n}</b>件の事例</span><span><b>{len(by_theme)}</b>テーマ</span>'
           f'<span class="s2d-legend"><span class="s2d-tag s2d-st-c">商用</span>{stage["商用"]}件　'
           f'<span class="s2d-tag s2d-st-p">実証</span>{stage["実証"]}件　'
           f'<span class="s2d-tag s2d-st-r">研究</span>{stage["研究"]}件</span></div>',
           '<nav class="s2d-chips" aria-label="テーマから探す">' + "".join(
               f'<a href="#t-{i}"><i style="background:{THEMES.get(k, (k, "#495057"))[1]}"></i>{esc(k)}<b>{len(v)}</b></a>'
               for i, (k, v) in enumerate(by_theme.items(), 1)) + "</nav>"]
    newest = sorted(cases, key=lambda u: str(u.get("date", "")), reverse=True)[:3]
    out.append('<h2 class="s2d-sec">新着<span>最近公開した3件</span></h2><div class="s2d-grid">')
    out += [card(f"{u['slug']}.html", u["thumb"], case_tags(u, True), u["title"], u.get("subtitle", ""), jdate(u["date"]) if u.get("date") else "")
            for u in newest]
    out.append("</div>")
    for i, (k, group) in enumerate(by_theme.items(), 1):
        color = THEMES.get(k, (k, "#495057"))[1]
        out.append(f'<h2 class="s2d-sec" id="t-{i}"><i style="background:{color}"></i>{esc(k)}<span>{len(group)}件</span></h2>')
        out.append('<div class="s2d-grid">')
        out += [card(f"{u['slug']}.html", u["thumb"], case_tags(u), u["title"], u.get("subtitle", "")) for u in group]
        out.append("</div>")
    out.append("</div>")
    return wrap(out)


def casebook_sidebar(cases):
    by_theme, contents = {}, []
    for u in cases:
        by_theme.setdefault(u.get("theme", "その他"), []).append(u)
    for k, group in by_theme.items():
        color = THEMES.get(k, (k, "#495057"))[1]
        rows = []
        for u in group:
            st = u.get("stage", "")
            head, _ = split_title(u["title"])
            label = (f'<span class="s2d-tag s2d-tag-s s2d-st-{STAGE_CLASS.get(st, "r")}">{esc(st)}</span>' if st else "") + esc(clip(head, 24))
            rows.append({"text": label, "href": f"casebook/{u['slug']}.qmd"})
        contents.append({"section": f'<i class="s2d-dot" style="background:{color}"></i>{esc(k)} <span class="s2d-n">{len(group)}</span>',
                         "contents": rows})
    return contents


# ---------- 市場レポート ----------
def landscape_index(topics, angles, published):
    """published: {(テーマid, 切り口): 題名}。切り口のカードと、テーマ × 切り口の表を出す。"""
    keys = list(angles)
    out = ['<div class="s2d-list">',
           f'<div class="s2d-stats"><span><b>{len(topics)}</b>テーマ</span><span><b>{len(keys)}</b>つの切り口</span>'
           f'<span><b>{len(published)}</b>本を公開</span></div>',
           '<h2 class="s2d-sec">テーマから読む<span>公開済みの切り口に色が付きます</span></h2>', '<div class="s2d-topics">']
    for t in topics:
        done = [k for k in keys if (t["id"], k) in published]
        pct = round(100 * len(done) / len(keys))
        cells = "".join(
            (f'<a class="on" href="{t["id"]}/{k}.html" title="{esc(published[(t["id"], k)])}"><b>{i}</b>{esc(angles[k]["name"])}</a>'
             if (t["id"], k) in published else f'<span><b>{i}</b>{esc(angles[k]["name"])}</span>')
            for i, k in enumerate(keys, 1))
        out.append(f'<section class="s2d-topic"><header><h3>{esc(t["name"])}</h3>'
                   f'<span class="s2d-prog"><i style="width:{pct}%"></i></span><em>{len(done)} / {len(keys)} 本</em></header>'
                   + (f'<p>{esc(t["memo"])}</p>' if t.get("memo") else "")
                   + f'<div class="s2d-angles">{cells}</div></section>')
    out.append("</div>")
    out.append('<h2 class="s2d-sec">8つの切り口<span>1つのテーマを、この順で1本ずつ書きます</span></h2>')
    out.append('<div class="s2d-grid s2d-grid-q">')
    for i, k in enumerate(keys, 1):
        links = "".join(f'<a href="{t["id"]}/{k}.html">{esc(t["name"])}</a>' for t in topics if (t["id"], k) in published)
        out.append(f'<div class="s2d-q"><b>{i}</b><strong>{esc(angles[k]["name"])}</strong>'
                   f'<p>{esc(angles[k].get("question", ""))}</p>'
                   + (f'<div class="s2d-q-links">{links}</div>' if links else '<div class="s2d-q-links"><span>準備中</span></div>')
                   + "</div>")
    out.append("</div></div>")
    return wrap(out)
