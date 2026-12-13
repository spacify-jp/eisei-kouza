"""投稿済みの日本語の動画の説明欄に、10問力試しの行を足す（2026-12-13 佐藤さんの決定。全動画に力試しの行）。

題名のすぐ下（「もっと見る」を押す前に見える所）の、場面ごとの行き先（utm_content=top）の前に、
video.py の QUIZ_LINK と learn/#quiz へのリンク（utm_content=quiz）の2行を入れる。ほかの行は変えない。
場面1の動画（行き先がもう力試し）と、力試しの行がある動画はとばす。

main に入ると yt-update が YouTube 側の説明を直す。1本につき API の枠を約100使う
（説明の更新50＋サムネイル50）ので、1回に --limit 本まで（再生の多い順）。

使い方: python scripts/desc_quiz_line.py [--limit 25] [--dry] [id ...]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from video import QUIZ_LINK, SDB  # noqa: E402


def add_quiz(vid, text):
    """直した説明文を返す。直すところが無ければ None"""
    lines = text.rstrip("\n").split("\n")
    if "utm_content=quiz" in text:
        return None   # 直し済み
    if not (len(lines) >= 4 and lines[1] == "" and lines[2].startswith("▶") and "utm_content=top" in lines[3]):
        return None   # 題名の下の行き先が無い（古い形）。desc_refresh.py で先に直す
    if "#quiz" in lines[3]:
        return None   # 場面1：行き先がもう力試し
    url = SDB + f"learn/?utm_source=youtube&utm_medium=video&utm_campaign={vid}&utm_content=quiz#quiz"
    return "\n".join(lines[:2] + [QUIZ_LINK, url] + lines[2:]) + "\n"


def main():
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else 25
    dry = "--dry" in args
    only = [a for a in args if not a.startswith("--") and not a.isdigit()]
    views = {v["vid"]: v.get("views") or 0 for v in json.loads((ROOT / "data/youtube/stats.json").read_text(encoding="utf-8"))["videos"]}
    todo = []
    for d in sorted((ROOT / "video").iterdir()):
        desc, yj = d / "description.txt", d / "youtube.json"
        if d.name.endswith("-en") or not (yj.exists() and desc.exists()) or (only and d.name not in only):
            continue
        new = add_quiz(d.name, desc.read_text(encoding="utf-8"))
        if new:
            todo.append((views.get(d.name, 0), d.name, desc, new))
    todo.sort(key=lambda x: (-x[0], x[1]))
    for _, name, desc, new in todo[:limit]:
        if not dry:
            desc.write_text(new, encoding="utf-8")
        print(f"{'下見' if dry else '直した'}: {name}")
    print(f"残り {max(0, len(todo) - limit)} 本")


if __name__ == "__main__":
    main()
