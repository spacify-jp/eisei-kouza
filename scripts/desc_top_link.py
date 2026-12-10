"""投稿済みの日本語の動画の説明欄（video/<id>/description.txt）の題名のすぐ下に、講座のサイトへのリンクを入れる（2026-12-10）。

これから作る動画は video.py の write_companions が同じ2行を入れる（TOP_LINKS・top_link）。ここは投稿済みの分を直すためのもの。
main に入ると yt-update が YouTube 側の説明を直す（1本につき API の枠を約100使うので、1回に --limit 本まで。再生の多い順。2026-12-10 に投稿済みの47本を直した）。
使い方: python scripts/desc_top_link.py [--limit 40] [--dry]
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from video import top_link  # noqa: E402


def main():
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else 40
    dry = "--dry" in args
    views = {v["vid"]: v.get("views") or 0 for v in json.loads((ROOT / "data/youtube/stats.json").read_text(encoding="utf-8"))["videos"]}
    todo = []
    for d in sorted((ROOT / "video").iterdir()):
        desc, sp = d / "description.txt", d / "script.yaml"
        if not (d / "youtube.json").exists() or not desc.exists() or not sp.exists():
            continue
        text = desc.read_text(encoding="utf-8")
        if "utm_content=top" in text:
            continue
        ctx = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
        lines = top_link(ctx, d.name)
        if lines:
            todo.append((views.get(d.name, 0), d.name, desc, text, lines))
    todo.sort(key=lambda x: (-x[0], x[1]))
    for _, name, desc, text, lines in todo[:limit]:
        head, _, rest = text.partition("\n")
        new = head + "\n\n" + "\n".join(lines) + "\n" + (rest if rest.startswith("\n") else "\n" + rest)
        if not dry:
            desc.write_text(new, encoding="utf-8")
        print(f"{'下見' if dry else '直した'}: {name}（{lines[1].split('?')[0]}）")
    print(f"残り {max(0, len(todo) - limit)} 本")


if __name__ == "__main__":
    main()
