#!/usr/bin/env python3
"""note の記事の図解（リッチ版）を作る。

使い方: python scripts/note_figs.py <noteのフォルダ名>

- note/<フォルダ>/figures.html の <section id="..."> を1枚ずつ PNG にする（倍率2）。
  見た目の共通部品は design/note/base.css（figures.html から ../../design/note/base.css で読む）。
- 記事（article.md か full.md）の「（ここに 名前.png）」「（ここに 名前.png｜URL）」の画像が、全部そろっているかを確かめる。
  ban-*.png（記事の最後のバナー）は design/note/banners/ から写す。
- thumbnail.png（見出し画像）は 1280×670 で作る。
はみ出し・足りない画像があれば止める（終了コード 1）。
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = re.compile(r"（ここに ([\w.-]+)\.png(?:｜(https?://\S+?))?）")
BANNERS = ROOT / "design" / "note" / "banners"


def main(name):
    folder = ROOT / "note" / name
    html = folder / "figures.html"
    if not html.exists():
        sys.exit(f"{html} がありません")
    npm_root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    r = subprocess.run(["node", str(ROOT / "scripts" / "render_html_figs.js"), str(html), str(folder)],
                       env={**__import__("os").environ, "NODE_PATH": npm_root})
    bad = r.returncode != 0
    src = folder / "full.md" if (folder / "full.md").exists() else folder / "article.md"
    need = [m.group(1) for m in MARK.finditer(src.read_text(encoding="utf-8"))] if src.exists() else []
    for n in need:
        if n.startswith("ban-") and (BANNERS / f"{n}.png").exists():
            shutil.copy(BANNERS / f"{n}.png", folder / f"{n}.png")
        if not (folder / f"{n}.png").exists():
            print(f"足りない画像: {n}.png（figures.html に <section id=\"{n}\"> を作る）")
            bad = True
    if not (folder / "thumbnail.png").exists():
        print("見出し画像 thumbnail.png がありません（figures.html に <section id=\"thumbnail\">、1280×670）")
        bad = True
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
