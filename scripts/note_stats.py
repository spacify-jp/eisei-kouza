#!/usr/bin/env python3
"""note の数字を集めて data/note/ に書く（毎朝、GitHub Actions の note-stats が動かす）。

公開されている数字（ログイン不要）：記事ごとのスキ・コメント・題名・公開日・ハッシュタグ、フォロワー数。
閲覧数（pv）はログインが要るので、利用者の Mac の投稿スクリプトが data/note/pv.json に書く（あれば合わせる）。
2026-12-13：note のプレミアムで、Mac の note_dashboard.py がダッシュボードの数字も pv.json に入れる。
  notes{key: 全期間の閲覧}（前からの形）に加えて、detail[key].{all,d28,d7}.{pv,imp,likes,comments,sales}、
  periods.{all,d28,d7}.total、referrers.{all,d28,d7}（note の流入元）、sales.{this_month_yen,unpaid_yen}、membership.plans。
  記事ごとに pv_7d・pv_28d・sales を、全体に periods（期間の合計）・sales（売上）・referrers・membership を載せる。
  どれも無ければ載せない（null）。前の形の pv.json でもそのまま動く。

出力：
  data/note/stats.json    いまの数字（記事ごと。folder は note/ のフォルダ名。post.md・full.md・article.md の題名と updates.json から突き合わせる）
  data/note/history.jsonl 1日1行の控え（前と後を比べるため）
"""
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "note"
CREATOR = "s_to_decision"
UA = "Mozilla/5.0 (compatible; s2d-note-stats/1.0)"
JST = timezone(timedelta(hours=9))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def norm(t):
    return re.sub(r"\s|【図解版】", "", t or "")


def folders_by_title():
    """note/<フォルダ>/post.md の1行目（題名）→ フォルダ名。題名を直した記事は updates.json の key で引く。"""
    m = {}
    for d in (ROOT / "note").iterdir():
        for name in ("post.md", "full.md", "article.md"):
            p = d / name
            if p.exists():
                first = p.read_text(encoding="utf-8").split("\n", 1)[0]
                m.setdefault(norm(first.lstrip("# ")), d.name)
    by_key = {}
    up = OUT / "updates.json"
    if up.exists():
        for u in json.loads(up.read_text(encoding="utf-8")):
            if u.get("note_key") and u.get("folder"):
                by_key[u["note_key"]] = u["folder"]
    return m, by_key


def series(folder):
    if not folder:
        return "不明"
    if folder.startswith("usecase-"):
        return "ユースケース"
    if folder.startswith("report-"):
        return "市場レポート"
    if re.match(r"\d{4}-\d{2}-\d{2}-", folder):
        return "時事解説"
    return "その他"


def period(detail, key, span, field):
    """pv.json の detail[key][span][field]。無い・形が違うときは None"""
    v = ((detail.get(key) or {}).get(span) or {}) if isinstance(detail, dict) else {}
    v = v.get(field) if isinstance(v, dict) else None
    return v if isinstance(v, (int, float)) else None


def totals(periods):
    """periods.{all,d28,d7}.total → {all: {pv, imp, ...}, ...}。total が数だけなら閲覧（pv）とみなす"""
    if not isinstance(periods, dict):
        return None
    out = {}
    for span in ("all", "d28", "d7"):
        t = (periods.get(span) or {}).get("total") if isinstance(periods.get(span), dict) else None
        if isinstance(t, (int, float)):
            t = {"pv": t}
        if isinstance(t, dict):
            out[span] = {k: v for k, v in t.items() if isinstance(v, (int, float))}
    return out or None


def main():
    creator = get(f"https://note.com/api/v2/creators/{CREATOR}")["data"]
    notes, page = [], 1
    while page < 40:
        d = get(f"https://note.com/api/v2/creators/{CREATOR}/contents?kind=note&page={page}")["data"]
        notes += d.get("contents", [])
        if d.get("isLastPage"):
            break
        page += 1
        time.sleep(1)
    pvj = {}
    pvf = OUT / "pv.json"
    if pvf.exists():
        pvj = json.loads(pvf.read_text(encoding="utf-8")) or {}
    pv = pvj.get("notes") or {}
    detail = pvj.get("detail") or {}
    by_title, by_key = folders_by_title()
    rows = []
    for n in notes:
        key = n.get("key")
        folder = by_key.get(key) or by_title.get(norm(n.get("name")))
        rows.append({
            "key": key,
            "title": n.get("name"),
            "folder": folder,
            "series": series(folder),
            "published": n.get("publishAt"),
            "likes": n.get("likeCount", 0),
            "comments": n.get("commentCount", 0),
            "pv": pv.get(key),
            "pv_7d": period(detail, key, "d7", "pv"),
            "pv_28d": period(detail, key, "d28", "pv"),
            "sales": period(detail, key, "all", "sales"),
            "hashtags": [h.get("hashtag", {}).get("name") for h in n.get("hashtags") or []],
            "images": n.get("imageCount"),
        })
    now = datetime.now(JST).strftime("%Y-%m-%d")
    stats = {"updated": now, "creator": CREATOR, "followers": creator.get("followerCount"),
             "note_count": creator.get("noteCount"), "pv_source": "pv.json" if pv else "なし（Mac の投稿スクリプトが入れる）",
             "pv_updated": pvj.get("updated"),
             "periods": totals(pvj.get("periods")),
             "sales": pvj.get("sales") if isinstance(pvj.get("sales"), dict) else None,
             "referrers": pvj.get("referrers") if isinstance(pvj.get("referrers"), dict) else None,
             "membership": pvj.get("membership") if isinstance(pvj.get("membership"), dict) else None,
             "notes": rows}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    hist = OUT / "history.jsonl"
    lines = hist.read_text(encoding="utf-8").splitlines() if hist.exists() else []
    lines = [l for l in lines if not l.startswith(f'{{"date": "{now}"')]
    lines.append(json.dumps({"date": now, "followers": stats["followers"],
                             "notes": {r["key"]: [r["likes"], r["comments"], r["pv"]] for r in rows}},
                            ensure_ascii=False))
    hist.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"note の数字：記事 {len(rows)} 本、フォロワー {stats['followers']}、閲覧数 {'あり' if pv else 'なし'}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # 取れない日は、前の数字を残して終わる
        print("取れませんでした:", e)
        sys.exit(1)
