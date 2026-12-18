"""投稿済みの日本語の動画の説明欄（video/<id>/description.txt）を、今の決まりに合わせて直す（2026-12-11）。

直すこと：
- 場面（scene）・業界（industry）・行き先（route）を下の対応表で決め、題名のすぐ下のリンクを場面ごとの行き先にする（video.py の top_link。投稿済みの台本は書き換えない）
- 「非公式」の注意書きを外す（2026-12-10 佐藤さんの決定。sdb-course と同じ）
- 資格の行を、当社の独自資格（SD認定。旧名「衛星データマーケッター」は 2026-12-10 に「衛星データビジネス活用」へ改名）の案内にし、行き先を講座のサイトにする。
  動画の声と画面の旧名は直せないので、「動画の中の資格名は旧名」と1行添える
- 「Satellite to Decision について」を、今の4つの場面の案内に入れ替える（video.py の about_body）。サイトは講座のサイト
- 旧アドレス（ssskobj-dev.github.io）を今のアドレス（spacify-jp.github.io）に直す
main に入ると yt-update が YouTube 側の説明を直す（1本につき API の枠を約100使うので、1回に --limit 本まで。再生の多い順）。

使い方: python scripts/desc_refresh.py [--limit 25] [--dry] [id ...]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from video import L, SDB, top_link  # noqa: E402

# 投稿済みの日本語の動画の行き先（2026-12-11 の分析。共有のドキュメント「YouTube動画（日本語）の分析」）
#   検定対策は場面1、農業の講義と活用事例は場面4（業界のページ）、AIで解析は解析エンジニア講座
INDUSTRY = {
    "usecase-aquaculture-ocean-data": "fish",
    "usecase-cems-earthquake-damage-grading": "public",
    "usecase-chusankan-patrol": "agri",
    "usecase-climate-detectives-school": "public",
    "usecase-coastal-tsm-blue-carbon": "fish",
    "usecase-container-terminal-night-light": "transport",
    "usecase-dark-sky-viirs-light-pollution": "public",
    "usecase-flood-depth-roads": "public",
    "usecase-forest-biomass-satellite-hokkaido": "agri",
    "usecase-forest-road-damage-estimate": "agri",
    "usecase-frontex-copernicus-border-surveillance": "public",
}


def plan(vid):
    """この動画の台本に書く {scene, industry, route}"""
    if vid.startswith("exam-"):
        return {"scene": 1}
    if vid.startswith("lecture-codex-"):
        return {"route": "analysis"}
    if vid.startswith("lecture-agri-"):
        return {"scene": 4, "industry": "agri"}
    if vid in INDUSTRY:
        return {"scene": 4, "industry": INDUSTRY[vid]}
    return None


def set_script_keys(sp, keys):
    """台本の先頭のキー（series: の行の後）に scene・industry・route を書く。ほかの行は変えない"""
    text = sp.read_text(encoding="utf-8")
    lines = text.split("\n")
    out, done = [], False
    for ln in lines:
        if re.match(r"^(scene|industry|route):", ln):
            continue   # 古い値は消して、下で書き直す
        out.append(ln)
        if not done and re.match(r"^series:", ln):
            for k in ("scene", "industry", "route"):
                if k in keys:
                    out.append(f"{k}: {keys[k]}")
            done = True
    if not done:
        raise SystemExit(f"{sp}: series: の行が無い")
    new = "\n".join(out)
    if new != text:
        sp.write_text(new, encoding="utf-8")


CERT_LINE = "🎓 当社の独自資格（SD認定 衛星データビジネス活用／衛星データ解析実技 基礎級。サテライトデータビジネス検定とは別のものです）"
OLD_NAME_NOTE = "※ 動画の中の資格名「衛星データマーケッター」は旧名です（2026年12月に「衛星データビジネス活用」へ改名しました）"


def refresh(vid, text, ctx):
    utm = f"utm_source=youtube&utm_medium=video&utm_campaign={vid}"
    lines = text.rstrip("\n").split("\n")
    title, rest = lines[0], lines[1:]
    # 1. 題名のすぐ下のリンク（前の版の2行を外して、今の行き先に）
    if len(rest) >= 5 and rest[0] == "" and rest[1].startswith("▶") and "utm_content=quiz" in rest[2] and "utm_content=top" in rest[4]:
        rest = rest[5:]   # 力試しの行つき（2026-12-13 から）
    elif len(rest) >= 3 and rest[0] == "" and rest[1].startswith("▶") and "utm_content=top" in rest[2]:
        rest = rest[3:]
    body = "\n".join(rest)
    # 2. 資格の行
    had_old = "マーケッター" in text
    body = re.sub(r"🎓 [^\n]*資格を取得できます\n[^\n]*", CERT_LINE + "\n" + SDB + "courses/?" + utm + "&utm_content=cert"
                  + ("\n" + OLD_NAME_NOTE if had_old else ""), body)
    # 3. Satellite to Decision について（「■ 章立て」の前の空行まで）
    about = [L["ja"]["about_head"]] + L["ja"]["about_body"] + [L["ja"]["about_site"] + SDB + "?" + utm + "&utm_content=about"]
    body = re.sub(r"■ Satellite to Decision について\n.*?(?=\n\n■ )", lambda m: "\n".join(about), body, flags=re.S)
    # 4. 「非公式」の注意書き
    body = re.sub(r"\n[^\n]*非公式[^\n]*主催者とは関係ありません[^\n]*", "", body)
    for a, b in (("対策講座（非公式）", "対策講座"), ("の非公式の対策講座", "の対策講座"), ("非公式の対策講座", "対策講座"),
                 ("（非公式の対策講座。第1〜2章は無料）", "（対策講座の第1〜2章は無料）")):
        body = body.replace(a, b)
    # 5. 旧アドレス
    body = body.replace("https://ssskobj-dev.github.io/", "https://spacify-jp.github.io/")
    head = [title, ""] + top_link(ctx, vid)
    return "\n".join(head) + "\n" + (body if body.startswith("\n") else "\n" + body) + "\n"


def main():
    import yaml
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else 25
    dry = "--dry" in args
    only = [a for a in args if not a.startswith("--") and not a.isdigit()]
    views = {v["vid"]: v.get("views") or 0 for v in json.loads((ROOT / "data/youtube/stats.json").read_text(encoding="utf-8"))["videos"]}
    todo = []
    for d in sorted((ROOT / "video").iterdir()):
        desc, sp, yj = d / "description.txt", d / "script.yaml", d / "youtube.json"
        if not (yj.exists() and desc.exists() and sp.exists()) or (only and d.name not in only):
            continue
        keys = plan(d.name)
        if keys is None:
            continue
        text = desc.read_text(encoding="utf-8")
        if "utm_content=cert" in text and CERT_LINE in text and "非公式" not in text and "ssskobj-dev" not in text:
            continue   # 直し済み
        todo.append((views.get(d.name, 0), d.name, sp, desc, text, keys))
    todo.sort(key=lambda x: (-x[0], x[1]))
    for _, name, sp, desc, text, keys in todo[:limit]:
        ctx = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
        ctx = {k: v for k, v in ctx.items() if k not in ("scene", "industry", "route")}
        ctx.update(keys)
        new = refresh(name, text, ctx)
        left = [w for w in ("非公式", "ssskobj-dev") if w in new]
        if not dry:
            desc.write_text(new, encoding="utf-8")
        print(f"{'下見' if dry else '直した'}: {name} {keys}{'  残り: ' + ','.join(left) if left else ''}")
    print(f"残り {max(0, len(todo) - limit)} 本")


if __name__ == "__main__":
    main()
