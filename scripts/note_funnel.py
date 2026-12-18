"""note の購買段階の記事（note-funnel/）の、次に書く記事・点検・本数。

決まりは patterns/outputs/note_funnel.md、設定と公開順は data/note/funnel.yaml。

  python scripts/note_funnel.py status            本数と段階、投稿を待つ本数
  python scripts/note_funnel.py next              今日書く記事（plan の番号・型・題名案）と、使った検索の言葉
  python scripts/note_funnel.py check <フォルダ>   1本ずつ点検（止める所があれば終わりのコードが1）
  python scripts/note_funnel.py ab                  形式の比べ（text と lp。同じ型・公開から7日以上）
  python scripts/note_funnel.py check --changed   main と比べて変わった記事を点検（check.yml）
  python scripts/note_funnel.py magazines         公開済みの記事を、マガジン（data/note/magazines.yaml）ごとに並べる

フォルダの名前は <3けたの番号>-<英字>。番号は plan の n と同じにする。
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FUNNEL = ROOT / "note-funnel"
CONF = ROOT / "data" / "note" / "funnel.yaml"
STATS = ROOT / "data" / "note" / "stats.json"
SCENES_DONE = 4  # 2026-12-11〜15 に Mac の手元の scenes から出した4本（立ち上げ期の本数に数える）
BANNERS_MIN = 4  # 末尾に Mac が付ける「試験情報」と冒頭の「書いている人」は数えない
NOTE_URL = re.compile(r"https://note\.com/s_to_decision/n/(n[0-9a-f]{10,14})")
BANNER = re.compile(r"（ここに\s*(ban-[\w\-]+\.png)｜(https://satellite-to-decision\.com/[^）\s]*)）")
STORIES = ROOT / "data" / "note" / "stories.md"
MAGAZINES = ROOT / "data" / "note" / "magazines.yaml"
TITLE_MAX = 45  # 2026-12-18：note の一覧・おすすめで2行に収まる目安
# 2026-12-18：note の中で読まれているタグ。記事ごとに1つは入れる（#衛星データ ＋ 場面 ＋ 分野 ＋ 広いタグ1つ）
BROAD_TAGS = ["宇宙", "宇宙ビジネス", "宇宙業界", "キャリア", "転職", "資格", "資格勉強", "勉強法", "独学", "DX", "仕事術", "防災", "農業", "GIS"]
NG = [
    ("非公式", "「非公式」は書かない（2026-12-10 の決定）"),
    ("運営団体とは関係", "注意書きは書かない（2026-12-10 の決定）"),
    ("マーケッター", "旧名「マーケッター」は使わない"),
    ("spacify-jp.github.io/eisei-kouza", "旧サイトへのリンクは使わない（404）"),
    ("560円", "前の料金は書かない"),
    ("年額4,000円", "前の料金は書かない"),
    ("合格できます", "合格を約束しない"),
    ("合格を保証", "合格を約束しない"),
    ("転職できます", "転職を約束しない"),
    ("年収が上がります", "年収を約束しない"),
    ("公式教材", "公式と読める書き方をしない"),
    ("公認", "公式・公認と読める書き方をしない"),
    ("監修を受け", "監修と読める書き方をしない"),
    ("（ここから有料）", "立ち上げ期・育成期は有料の記事を出さない（型12は販売期だけ・非公開のリポジトリで）"),
]


def conf():
    return yaml.safe_load(CONF.read_text(encoding="utf-8"))


def folders(manual=True):
    """記事のフォルダ。_manual/ の下は、佐藤さんが note の画面で手で公開する記事（Mac の自動投稿は拾わない）。
    番号は公開順の plan と共通なので、書いた本数には数える。"""
    if not FUNNEL.exists():
        return []
    pats = ["[0-9][0-9][0-9]-*"] + (["_manual/[0-9][0-9][0-9]-*"] if manual else [])
    return sorted((p for pat in pats for p in FUNNEL.glob(pat) if (p / "article.md").exists()), key=lambda p: p.name)


def title_of(p: Path) -> str:
    return (p / "article.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()


def published():
    """note に公開済みの記事（題名 → キー）。stats.json は毎朝 note-stats が作る。"""
    if not STATS.exists():
        return {}
    return {re.sub(r"\s", "", n.get("title", "")): n.get("key") for n in json.loads(STATS.read_text(encoding="utf-8")).get("notes", [])}


def status(c=None, quiet=False):
    c = c or conf()
    pub = published()
    fs = folders()
    waiting = [f for f in fs if re.sub(r"\s", "", title_of(f)) not in pub and f.parent.name != "_manual"]
    done = sum(1 for f in fs if re.sub(r"\s", "", title_of(f)) in pub)
    total = done + SCENES_DONE
    out = {"phase": c.get("phase"), "written": len(fs), "published": done, "waiting": len(waiting),
           "launch_count": total, "launch_until": c.get("launch_until", 30),
           "waiting_folders": [f.name for f in waiting]}
    if c.get("phase") == "launch" and total >= c.get("launch_until", 30):
        out["note"] = "立ち上げ期の本数に届きました。funnel.yaml の phase を grow にしてください"
    if not quiet:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def next_items():
    c = conf()
    st = status(c, quiet=True)
    room = c.get("per_day", 3) * c.get("buffer_days", 2) - st["waiting"]
    written = {int(f.name[:3]) for f in folders()}
    todo = [p for p in c.get("plan", []) if p["n"] not in written]
    used = []
    for f in folders():
        m = f / "meta.yaml"
        if m.exists():
            mm = yaml.safe_load(m.read_text(encoding="utf-8")) or {}
            used.append(f"{f.name}: type {mm.get('type')} / {mm.get('keyword') or mm.get('series') or ''}")
    n = max(0, min(room, c.get("per_day", 3)))
    # 形式の比べ：同じ型の中で、本数の少ない形式を当てる（同じなら lp）
    fmts = (c.get("ab") or {}).get("formats") or ["text"]
    cnt = {}
    for f in folders():
        mm = yaml.safe_load((f / "meta.yaml").read_text(encoding="utf-8")) if (f / "meta.yaml").exists() else {}
        mm = mm or {}
        cnt[(mm.get("type"), mm.get("format", "text"))] = cnt.get((mm.get("type"), mm.get("format", "text")), 0) + 1
    for it in todo[:n]:
        it["format"] = min(reversed(fmts), key=lambda fm: cnt.get((it["type"], fm), 0))
        cnt[(it["type"], it["format"])] = cnt.get((it["type"], it["format"]), 0) + 1
    out = {"phase": c.get("phase"), "waiting": st["waiting"], "write_now": n,
           "items": todo[:n], "plan_left": len(todo), "used": used}
    if n and len(todo) < n:
        out["note"] = (f"plan の残りが {len(todo)} 本です。段階 {c.get('phase')} の mix と slots に合わせて、"
                       "新しい案を plan の下に足してから書いてください（同じ題材・検索の言葉は使わない）")
    if not n:
        out["note"] = f"投稿を待つ記事が {st['waiting']} 本あります。今日は書きません"
    print(json.dumps(out, ensure_ascii=False, indent=1))


def check(folder: Path, c, pub_keys):
    stop, mark = [], []
    name = folder.name
    if not re.fullmatch(r"\d{3}-[a-z0-9\-]+", name):
        stop.append("フォルダの名前は <3けたの番号>-<英小文字と数字とハイフン>")
    art = folder / "article.md"
    meta_p = folder / "meta.yaml"
    if not art.exists():
        return ["article.md が無い"], mark
    text = art.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("# "):
        stop.append("1行目は「# 題名」")
    if not meta_p.exists():
        stop.append("meta.yaml が無い")
        return stop, mark
    meta = yaml.safe_load(meta_p.read_text(encoding="utf-8")) or {}
    types = c["types"]
    t = meta.get("type")
    if t not in types:
        stop.append(f"type が13種類の番号でない：{t}")
    else:
        if meta.get("stage") != types[t]["stage"]:
            stop.append(f"stage は {types[t]['stage']}（型{t}）")
        if meta.get("metric") != types[t]["metric"]:
            mark.append(f"metric は {types[t]['metric']} が決まり（型{t}）")
        allowed = {int(k) for k in c["mix"][c["phase"]].keys()}
        if t not in allowed:
            stop.append(f"いまの段階（{c['phase']}）では型{t}（{types[t]['name']}）は書かない")
        if t in (1, 4) and not meta.get("keyword"):
            stop.append("型1・4は keyword（検索の言葉）が要る")
        if t in (1, 4) and meta.get("keyword"):
            head = lines[0][2:40]
            if not any(w in head for w in str(meta["keyword"]).split()):
                mark.append("検索の言葉が題名の頭（40字）に入っていない")
        if t == 7 and not meta.get("series"):
            stop.append("型7は series（連載の名前）が要る")
        if t == 12:
            stop.append("販売の記事（型12）は、このリポジトリに置かない（非公開のリポジトリで）")
        if t == 14:
            sid = str(meta.get("story") or "")
            ids = re.findall(r"^### (S\d+)", STORIES.read_text(encoding="utf-8"), flags=re.M) if STORIES.exists() else []
            if not sid or sid not in ids or sid == "S0":
                stop.append("型14（体験と気づき）は meta.yaml の story に data/note/stories.md のネタの番号（S1 など）が要る。ネタに無い体験は書かない")
            for g in folders():
                if g.name != folder.name and (g / "meta.yaml").exists():
                    if str((yaml.safe_load((g / "meta.yaml").read_text(encoding="utf-8")) or {}).get("story") or "") == sid and sid:
                        stop.append(f"ネタ {sid} は {g.name} で使った（同じネタは2回使わない）")
    # 題名（2026-12-18）：一覧で選ばれる長さと、数字か具体物
    ttl = lines[0][2:].strip() if lines and lines[0].startswith("# ") else ""
    if len(ttl) > TITLE_MAX:
        mark.append(f"題名が長い（{len(ttl)}字。{TITLE_MAX}字まで。だれ向け・数字・得られるものを残して削る）")
    if ttl and not re.search(r"[0-9０-９一二三四五六七八九十]", ttl):
        mark.append("題名に数字が無い（本文にある数字か「3つ」などを入れると一覧で選ばれやすい）")
    # 題名の軸（2026-12-19 佐藤さんの決定）：「衛星データ」と「AI」がよく検索されるので、題名は「衛星データ」を軸に、できれば「衛星データ × AI」
    if ttl and "衛星データ" not in ttl:
        mark.append("題名に「衛星データ」が無い（題名は「衛星データ」を軸に。中身に AI があれば「衛星データ×AI」。通信・測位・検定名が主役で不自然なときだけ無くてよい）")
    if meta.get("tags") and not any(str(x).lstrip("#") in BROAD_TAGS for x in meta["tags"]):
        mark.append(f"広く読まれているタグが無い（{'・'.join(BROAD_TAGS[:8])} などから中身に合うものを1つ）")
    if meta.get("scene") not in (1, 2, 3, 4):
        stop.append("scene は 1〜4")
    # 次に読む記事
    if "## 次に読む記事" not in text:
        stop.append("「## 次に読む記事」の見出しが無い（出口のない記事を作らない）")
    else:
        part = text.split("## 次に読む記事", 1)[1].split("\n## ", 1)[0]
        m = NOTE_URL.search(part)
        if not m:
            stop.append("次に読む記事に note の URL（https://note.com/s_to_decision/n/…）が無い")
        elif pub_keys and m.group(1) not in pub_keys:
            stop.append(f"次に読む記事の {m.group(1)} は、公開済みの記事（stats.json）に無い")
    nx = meta.get("next") or {}
    if not nx.get("url"):
        stop.append("meta.yaml の next（title と url）が無い")
    # 形式（A/B）
    fmts = (c.get("ab") or {}).get("formats") or ["text", "lp"]
    fm = meta.get("format")
    if fm not in fmts:
        stop.append(f"meta.yaml の format は {' か '.join(fmts)}（next が決めた形式）")
    if fm == "lp":
        pans = [p for p in folder.glob("*.png") if p.stem != "thumbnail" and not p.stem.startswith(("ban-", "link"))]
        if len(pans) < 5:
            stop.append(f"LP の型は図（パネル）を5枚以上（今 {len(pans)} 枚。scripts/note_panels.py で panels.yaml から作る）")
        figs = meta.get("figures") or {}
        miss = [p.stem for p in pans if p.stem not in figs]
        if miss:
            stop.append(f"meta.yaml の figures に図の説明が無い：{', '.join(miss)}（図の在庫に載せるため）")
    # 本文の図（fig-*）は形式によらず図の在庫に載せる
    figs = meta.get("figures") or {}
    miss = [p.stem for p in folder.glob("fig-*.png") if p.stem not in figs]
    if miss:
        stop.append(f"meta.yaml の figures に図の説明が無い：{', '.join(miss)}（図の在庫に載せるため）")
    for img in re.findall(r"（ここに\s*([\w\-]+\.png)", text):
        if not img.startswith("ban-") and not (folder / img).exists():
            stop.append(f"画像が記事フォルダに無い：{img}")
    # 表と長い一覧（2026-12-15 佐藤さん「Noteの記事この表はひどいよ。がぞうにして」「こういうの画像とか図解を使って解説できない？」）
    lines = text.splitlines()
    if any(re.match(r"^\s*\|.*\|\s*$", l) for l in lines):
        stop.append("表（| … |）は note で記号のまま出る。scripts/note_panels.py の table か steps で図にする")
    run = 0
    for l in lines + [""]:
        if re.match(r"^\s*(\d+\.|[-*・])\s", l):
            run += 1
            continue
        if run >= 6:
            stop.append(f"文字だけの一覧が{run}行続く。scripts/note_panels.py の steps で図にし、本文では要点だけを書く")
        run = 0 if l.strip() else run
    # サイトへの導線：URL つきのバナーを多く（2026-12-15 佐藤さん「NoteはURL付与されたバナーを多用するようにして。仕組みにくわえて」）
    bans = BANNER.findall(text)
    if not bans:
        stop.append("サイトへの導線（（ここに ban-xxx.png｜https://satellite-to-decision.com/…））が本文に無い")
    if len(bans) < BANNERS_MIN:
        stop.append(f"URL つきのバナーは{BANNERS_MIN}枚以上（今 {len(bans)} 枚）。節の終わりごとに、その節の続きを学べるページへ（patterns/outputs/note_funnel.md の「バナー」）")
    if not any("/ai/" in u for _, u in bans):
        stop.append("「質問はありますか？」の節と「AIに聞く」のバナー（ban-ai.png｜https://satellite-to-decision.com/ai/?…）が無い")
    secs = re.split(r"^## ", text, flags=re.M)[1:]
    gap = 0
    for sec in secs:
        if sec.startswith(("次に読む記事", "Q&A", "よくある失敗", "まとめ")):
            continue
        gap = 0 if BANNER.search(sec) else gap + 1
        if gap >= 3:
            mark.append(f"バナーの無い節が3つ続く（「{sec.splitlines()[0]}」のあたり）。節の終わりにバナーを足す")
            gap = 0
    for img, url in bans:
        q = url.split("#", 1)[0]
        need = ["utm_source=note", "utm_medium=article", f"utm_campaign={name}", "utm_content="]
        miss = [k for k in need if k not in q]
        if miss:
            stop.append(f"導線の URL に {', '.join(miss)} が無い（# より前に付ける）：{url}")
    if meta.get("site") and meta["site"] not in c["sites"]:
        stop.append(f"site は funnel.yaml の sites の名前：{meta['site']}")
    for w, why in NG:
        if w in text:
            stop.append(f"「{w}」：{why}")
    body = re.sub(r"（ここに[^）]*）", "", text)
    n = len(re.sub(r"\s", "", body))
    lim = 8000 if t == 5 else 5000
    if n < 1500:
        mark.append(f"短い（{n}字。目安 2,000〜{lim:,}字）")
    if n > lim + 1500:
        mark.append(f"長い（{n}字。目安 2,000〜{lim:,}字）")
    if not (meta.get("tags") and 2 <= len(meta["tags"]) <= 5):
        mark.append("tags は3〜5個（#衛星データ ＋ 場面のタグ ＋ 分野）")
    if not re.search(r"練習問題|説明してみよう|自分の言葉で", text):
        mark.append("練習問題か「自分の言葉で説明してみよう」の問いが無い（8原則）")
    if "## 要確認" in text:
        stop.append("「要確認」の節は作らない（2026-12-13 の決定。確かめきれない所は書かない）")
    return stop, mark


def changed():
    base = os.environ.get("VERIFY_BASE", "origin/main")
    res = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=ROOT, capture_output=True, text=True)
    out = set()
    for n in res.stdout.split():
        parts = Path(n).parts
        if not n.startswith("note-funnel/") or len(parts) < 3:
            continue
        if parts[1] == "_manual" and len(parts) > 3:
            out.add(ROOT / "/".join(parts[:3]))
        elif not parts[1].startswith("_"):
            out.add(ROOT / "/".join(parts[:2]))
    return sorted(p for p in out if (p / "article.md").exists())


def ab():
    """形式の比べ：同じ型の中で、text と lp の見る数字を並べる（公開から min_days 日以上の記事だけ）。"""
    import statistics
    from datetime import datetime, timedelta, timezone
    c = conf(); a = c.get("ab") or {}
    md, me = a.get("min_days", 7), a.get("min_each", 3)
    notes = {re.sub(r"\s", "", n.get("title", "")): n for n in json.loads(STATS.read_text(encoding="utf-8")).get("notes", [])} if STATS.exists() else {}
    now = datetime.now(timezone.utc)
    rows = {}
    for f in folders():
        mm = yaml.safe_load((f / "meta.yaml").read_text(encoding="utf-8")) or {}
        n = notes.get(re.sub(r"\s", "", title_of(f)))
        if not n or not n.get("published"):
            continue
        if now - datetime.fromisoformat(n["published"]) < timedelta(days=md):
            continue
        metric = c["types"][mm.get("type")]["metric"]
        val = {"pv": n.get("pv_7d"), "likes": n.get("likes"), "likes_comments": (n.get("likes") or 0) + (n.get("comments") or 0)}.get(metric)
        rows.setdefault(mm.get("type"), {}).setdefault(mm.get("format", "text"), []).append((f.name, metric, val))
    out = []
    for t, by in sorted(rows.items()):
        line = {"type": t, "name": c["types"][t]["name"]}
        for fm, xs in by.items():
            vals = [v for _, _, v in xs if isinstance(v, (int, float))]
            line[fm] = {"n": len(xs), "metric": xs[0][1], "median": statistics.median(vals) if vals else None, "articles": [x[0] for x in xs]}
        ok = all(line.get(fm, {}).get("n", 0) >= me for fm in a.get("formats", []))
        line["verdict"] = "比べられる" if ok else f"まだ比べられない（各形式 {me} 本から）"
        if any(line.get(fm, {}).get("metric") in ("followers", "site_visits", "purchases", "retention") for fm in by):
            line["note"] = "この型の見る数字は記事ごとに取れない（フォロワー・サイトへの流入は note の改善の週の集計で見る。サイトへの流入は人だけ）"
        out.append(line)
    print(json.dumps({"min_days": md, "min_each": me, "by_type": out}, ensure_ascii=False, indent=1))


def magazines():
    """公開済みの記事を、data/note/magazines.yaml のマガジンに振り分ける（佐藤さんが note の画面で入れる一覧）。"""
    mags = (yaml.safe_load(MAGAZINES.read_text(encoding="utf-8")) or {}).get("magazines", []) if MAGAZINES.exists() else []
    notes = {re.sub(r"\s", "", n.get("title", "")): n for n in json.loads(STATS.read_text(encoding="utf-8")).get("notes", [])} if STATS.exists() else {}
    out = {m["name"]: [] for m in mags}
    for f in folders(manual=True):
        mm = yaml.safe_load((f / "meta.yaml").read_text(encoding="utf-8")) if (f / "meta.yaml").exists() else {}
        mm = mm or {}
        n = notes.get(re.sub(r"\s", "", title_of(f)))
        if not n:
            continue
        for m in mags:
            r = m.get("rule") or {}
            if (mm.get("series") and mm.get("series") == r.get("series")) or \
               (not r.get("series") and mm.get("scene") in (r.get("scenes") or []) and mm.get("type") not in (r.get("skip_types") or [])):
                out[m["name"]].append({"title": title_of(f), "url": f"https://note.com/s_to_decision/n/{n.get('key')}"})
    print(json.dumps(out, ensure_ascii=False, indent=1))


def main():
    a = sys.argv[1:]
    if a and a[0] == "magazines":
        magazines()
        return
    if a and a[0] == "ab":
        ab()
        return
    if not a or a[0] == "status":
        status()
        return
    if a[0] == "next":
        next_items()
        return
    if a[0] == "check":
        c = conf()
        pub_keys = set(published().values())
        targets = changed() if "--changed" in a else [Path(x) if Path(x).is_absolute() else ROOT / x for x in a[1:]]
        if not targets:
            print("点検する note-funnel の記事はありませんでした。")
            return
        bad = 0
        for f in targets:
            if not f.exists():
                continue
            stop, mark = check(f, c, pub_keys)
            bad += len(stop)
            print(f"## {f.relative_to(ROOT)}（{'止める' if stop else ('印あり' if mark else '問題なし')}）")
            for s in stop:
                print(f"- **止める**：{s}")
            for m in mark:
                print(f"- 印：{m}")
        sys.exit(1 if bad else 0)
    print(__doc__)


if __name__ == "__main__":
    main()
