#!/usr/bin/env python3
"""note の記事の冒頭（最初の段落のすぐ後）に、講座のサイトへのバナー（ここをタップ！）を1枚入れる（2026-12-10）。

佐藤さんの依頼「note に講座へのリンクを積極的に貼る」。記事の最後のバナー（noteready）に加えて、最初の画面で目に入る所に置く。
- 行き先は記事の場面（同じフォルダの sns.md の1行目 `scene: N`。無ければ 1）で選ぶ：
  場面1 → 10問力試し（ban-sdb-quiz）、場面2 → 宇宙業界の仕事入門（ban-sdb-career）、場面3 → 試験情報と勉強法（ban-sdb-exam）
- 入れる位置より前に講座のサイトの URL がもうあれば、何もしない（二重に入れない）。位置は最初の段落の後（無ければ2つ目の「## 」の前）
- 対象は full.md（ユースケース集・市場レポートの note 版。notefull が作るときにも呼ぶ）か、無ければ article.md（時事解説）
- バナーの画像は design/note/banners/ から写す
- 2026-12-10 から、投稿のときに Mac の投稿の仕組み（run_queue.py の add_author）が、このバナーを「この記事を書いている人」（紹介文＋ban-author.png）に入れ替える。場面ごとのバナーは記事の最後に残る

使い方: python scripts/note_course_link.py <noteのフォルダ名> [...]
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SDB = "https://spacify-jp.github.io/sdb-course/"
BANNERS = ROOT / "design" / "note" / "banners"
# 場面 → (バナー, 行き先)
DEST = {1: ("ban-sdb-quiz", "learn/#quiz"), 2: ("ban-sdb-career", "career/intro/"), 3: ("ban-sdb-exam", "exam/")}


def scene_of(folder):
    sns = folder / "sns.md"
    if sns.exists():
        m = re.search(r"scene:\s*([123])", sns.read_text(encoding="utf-8").split("\n", 1)[0])
        if m:
            return int(m.group(1))
    return 1


def course_url(path, folder_name, content):
    base, _, frag = path.partition("#")
    return (SDB + base + f"?utm_source=note&utm_medium=article&utm_campaign={folder_name}&utm_content={content}"
            + (("#" + frag) if frag else ""))


def insert(folder):
    """冒頭にバナーを入れる。入れたら True"""
    src = folder / "full.md" if (folder / "full.md").exists() else folder / "article.md"
    if not src.exists():
        return False
    lines = src.read_text(encoding="utf-8").splitlines()
    h2 = [i for i, l in enumerate(lines) if l.startswith("## ")] + [len(lines)]
    # 最初の段落（題名・下書きのメモ・空行・画像の印を飛ばした、最初の文の行）が「## 」より前にあれば、そのすぐ後。
    # 無ければ（ユースケース集の「この記事で分かること」から始まる形）、2つ目の「## 」の前
    at = next((i for i, l in enumerate(lines[:h2[0]]) if l.strip() and not l.startswith(("# ", "（"))), None)
    if at is not None:
        pos = at + 1
    elif len(h2) > 2:
        pos = h2[1]
    else:
        return False
    if any(SDB in l for l in lines[:pos]):
        return False
    name, path = DEST[scene_of(folder)]
    mark = f"（ここに {name}.png｜{course_url(path, folder.name, 'top')}）"
    lines[pos:pos] = ["", mark, ""]
    src.write_text(re.sub(r"\n{3,}", "\n\n", "\n".join(lines)) + "\n", encoding="utf-8")
    if (BANNERS / f"{name}.png").exists():
        shutil.copy(BANNERS / f"{name}.png", folder / f"{name}.png")
    return True


def main(names):
    for n in names:
        folder = ROOT / "note" / n
        print(f"{n}: {'冒頭に講座のバナーを入れた' if insert(folder) else 'そのまま（もう入っている／対象の本文が無い）'}")


if __name__ == "__main__":
    main(sys.argv[1:])
