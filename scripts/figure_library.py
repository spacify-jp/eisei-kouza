#!/usr/bin/env python3
"""図の在庫（data/figure_library.json）を作る。動画・講座・記事のために作った図を、X や note で使い回すための目録。

使い方：
  python scripts/figure_library.py          目録を作り直す
  python scripts/figure_library.py 宇宙条約   目録から言葉で探す（alt・題・使われた場所）

目録の1件：
  ref      図の場所。X の下書きの image には「eisei-kouza:<ref>」と書く
           figures/<名前>/<id>  … figures/<名前>.yaml の図（SVG。X の投稿のときに PNG にする）
           note/<記事>/<名前>.png … note の記事の図（PNG がリポジトリにある）
  type     図の型（cards、flow、split、bar など。patterns/figures.md）
  alt      図の内容の文。X の画像の代わりの文（alt）にそのまま使える
  used_by  使われた動画・講座の章・記事
新しく図を作る前に、ここから探す（クレジットの節約。patterns/outputs/video.md の「図解の設計」）。
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "figure_library.json"


def usage_index():
    """図の場所 → 使っている動画・ページ。"""
    idx = {}
    for p in (ROOT / "video").glob("*/script.yaml"):
        for m in re.finditer(r"image:\s*(figures/[^/\s]+/[^.\s]+)", p.read_text(encoding="utf-8")):
            idx.setdefault(m.group(1), set()).add(f"video/{p.parent.name}")
    for folder in ("learn", "casebook", "landscape"):
        for p in (ROOT / folder).rglob("*.qmd"):
            for m in re.finditer(r"figures/([^/\s)]+)/([^.\s)]+)\.svg", p.read_text(encoding="utf-8")):
                idx.setdefault(f"figures/{m.group(1)}/{m.group(2)}", set()).add(p.relative_to(ROOT).as_posix())
    return idx


def build():
    use = usage_index()
    items = []
    for f in sorted((ROOT / "figures").glob("*.yaml")):
        doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        for fig in doc.get("figures", []):
            if fig.get("type") == "thumbnail":
                continue
            ref = f"figures/{f.stem}/{fig['id']}"
            items.append({"ref": ref, "type": fig.get("type", ""), "alt": fig.get("alt", "") or fig.get("title", ""),
                          "used_by": sorted(use.get(ref, []))})
    for d in sorted(p for p in (ROOT / "note").glob("*") if p.is_dir()):
        art = d / "article.md"
        title = ""
        if art.exists():
            m = re.search(r"^#\s+(.+)$", art.read_text(encoding="utf-8"), re.M)
            title = m.group(1).strip() if m else ""
        alts = {}
        spec = d / "figures.yaml"
        if spec.exists():
            for fig in (yaml.safe_load(spec.read_text(encoding="utf-8")) or {}).get("figures", []):
                alts[fig["id"]] = fig.get("alt", "") or fig.get("title", "")
        for png in sorted(d.glob("*.png")):
            if png.stem in ("thumbnail",) or png.stem.startswith("link"):
                continue
            items.append({"ref": png.relative_to(ROOT).as_posix(), "type": "note",
                          "alt": alts.get(png.stem) or f"{title}（{png.stem}）", "used_by": [f"note/{d.name}"]})
    # note の購買段階の記事（note-funnel/。手で公開する記事は _manual/ の下）の図。説明は meta.yaml の figures
    fun = ROOT / "note-funnel"
    for d in sorted([*fun.glob("[0-9][0-9][0-9]-*"), *fun.glob("_manual/[0-9][0-9][0-9]-*")]):
        meta = yaml.safe_load((d / "meta.yaml").read_text(encoding="utf-8")) if (d / "meta.yaml").exists() else {}
        figs = (meta or {}).get("figures") or {}
        for png in sorted(d.glob("*.png")):
            if png.stem == "thumbnail" or png.stem.startswith(("ban-", "link")):
                continue
            f = figs.get(png.stem) or {}
            items.append({"ref": png.relative_to(ROOT).as_posix(), "type": "note-funnel",
                          "kind": f.get("kind", ""), "alt": f.get("alt") or png.stem,
                          "photo": f.get("photo", ""), "used_by": [d.relative_to(ROOT).as_posix()]})
    # 生成AIの写真（文字なし）。講座・動画・X で背景や挿絵に使える。「イメージ（生成AI）」と添える
    ph = fun / "_photos" / "photos.yaml"
    if ph.exists():
        for it in (yaml.safe_load(ph.read_text(encoding="utf-8")) or {}).get("photos", []):
            items.append({"ref": f"note-funnel/_photos/{it['file']}", "type": "ai-photo", "kind": "生成AIの写真（文字なし）",
                          "alt": it.get("alt", ""), "used_by": [u.strip() for u in str(it.get("used_by", "")).split(",") if u.strip()]})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"how": "X の下書きの image に「eisei-kouza:<ref>」と書く。alt は画像の代わりの文に使える。"
                                      "新しく図を作る前にここから探す（scripts/figure_library.py <言葉> で検索）",
                               "count": len(items), "items": items}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"図の在庫：{len(items)} 件 → {OUT.relative_to(ROOT)}")


def search(words):
    lib = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"items": []}
    for it in lib["items"]:
        blob = it["ref"] + it["alt"] + it.get("kind", "") + " ".join(it["used_by"])
        if all(w in blob for w in words):
            print(f"eisei-kouza:{it['ref']}\t{it['type']}\t{it['alt'][:60]}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        search(sys.argv[1:])
    else:
        build()
