#!/usr/bin/env python3
"""動画の台本（video/<id>/script.yaml）の点検。patterns/outputs/video.md の決まりのうち、機械で引っかけられるものを見る。

使い方：
  python scripts/verify_script.py video/<id>/script.yaml ...   指定した台本
  python scripts/verify_script.py --changed                     origin/main から変わった台本
  python scripts/verify_script.py                               未投稿の日本語の台本すべて

「止める」が1つでもあれば終了コード1（プルリクエストの点検で止まる）。「印」は直すのが望ましいが止めない。
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

# 言い換えの決まり（左を書かない。右に直す）。日本語の台本だけ
BANNED = [
    (re.compile(r"(使う|同じ|別の|2つの|つの|の)帯(の組|の番号|の取り違え|を読|が違|の幅|の表|と分類|と基準|、基準|を変え|を選|がない|の指数|で暗い|は同じ)|(使う|別の|2つの|同じ)帯(?![域状])"),
     "波長の「帯」は「帯域」と書く（帯状の意味なら「帯状」「帯の形」と書く）"),
    (re.compile(r"短波赤外"), "「短波長赤外」に統一"),
    (re.compile(r"一律にずれ"), "ずらしの誤りは「一律」ではなく「0に向かって縮む」。数字は実際の値で計算して置く"),
    (re.compile(r"非公式|主催者とは関係|運営団体とは関係"), "「非公式」「主催者とは関係ありません」の注意書きは入れない（2026-12-10 佐藤さんの決定。12/14「つぎから非公式ですって言ってなければいい」）。公式・公認と読める書き方もしない"),
]
# 図解の決まり（patterns/outputs/video.md の「図解の設計」）。2026-12-09 より前からある台本は対象外（video/figure_exempt.txt）
FIG_MIN = {"exam": 2, "lecture": 3, "usecase": 3, "codex": 2, "report": 2}
EXEMPT = ROOT / "video" / "figure_exempt.txt"


def figure_check(path, doc):
    vid = path.parent.name
    if EXEMPT.exists() and vid in EXEMPT.read_text(encoding="utf-8").split():
        return [], []
    stop, mark = [], []
    kind = vid.split("-")[0]
    need = FIG_MIN.get(kind, 2)
    scenes = doc.get("scenes", []) or []
    figs = [s for s in scenes if s.get("kind") == "figure"]
    plan = doc.get("figure_plan") or []
    if not plan:
        stop.append("figure_plan（何を図解するか）がありません。台本の最初に、図解する中身を1行ずつ書く")
    if len(figs) < need:
        stop.append(f"図の場面が {len(figs)} 枚です。この種類（{kind}）は {need} 枚以上（figure_plan の中身を figures/{vid}.yaml に図にする）")
    for i, s in enumerate(figs):
        img = str(s.get("image", ""))
        m = re.match(r"figures/([^/]+)/([^/.]+)", img)
        if not m:
            stop.append(f"図の場面の image の形が違います：{img}（figures/<図のファイル名>/<図のid>.svg）")
            continue
        spec = ROOT / "figures" / f"{m.group(1)}.yaml"
        if not spec.exists():
            stop.append(f"図の定義がありません：figures/{m.group(1)}.yaml")
            continue
        defs = {f.get("id"): f for f in (yaml.safe_load(spec.read_text(encoding="utf-8")) or {}).get("figures", [])}
        if m.group(2) not in defs:
            stop.append(f"figures/{m.group(1)}.yaml に id「{m.group(2)}」の図がありません")
            continue
        a_stop, a_mark = art_check_fig(defs[m.group(2)], posted=(path.parent / "youtube.json").exists())
        stop += a_stop
        mark += a_mark
    return stop, mark


def art_check_fig(f, posted=False):
    """絵の決まり（2026-12-10 佐藤さん「箱と矢印だけの図は禁止。ちゃんと絵を描く。アイコンも多用する」）。
    まだ投稿していない動画の図は、type: illust（scripts/illust.py）で、1枚の絵の面に絵の部品を3つ以上置く"""
    if posted:
        return [], []
    stop, mark = [], []
    fid, t = f.get("id"), f.get("type")
    if t != "illust":
        stop.append(f"図「{fid}」は type: {t}（箱と矢印・左右の箱の図）です。動画の図は type: illust で絵を描く（scripts/illust.py の先頭、patterns/outputs/video.md の「絵を描く」）")
        return stop, mark
    import illust
    for k, p in enumerate(f.get("panels") or []):
        arts = [d for d in (p.get("art") or []) if d.get("a") in illust.ART]
        kinds = {d.get("a") for d in arts}
        if len(arts) < 3 or len(kinds) < 2:
            stop.append(f"図「{fid}」の{k + 1}枚目の絵が少ない（絵の部品 {len(arts)} 個・{len(kinds)} 種類）。人・衛星・建物・道具などを3つ以上、2種類以上置く")
        texts = [d for d in (p.get("art") or []) if d.get("a") in ("label", "say", "big")]
        if len(texts) > 3:
            mark.append(f"図「{fid}」の{k + 1}枚目は文字の札が多い（{len(texts)}個）。文字は2つまでにし、絵で見せる")
    return stop, mark


# 本文の用語が混在していないか（章の中心の用語は1つに決めて通す）
MIXED = [
    (("NDVI",), ("植生の指数", "植生指数")),
    (("NDWI", "MNDWI"), ("水の指数",)),
    (("NBR", "dNBR"), ("焼け跡の指数",)),
]


# 字幕は say をそのまま出す（声だけ video/readings.yaml で読みに直す）。say に読み仮名（ナサ、ジーピーエス）を書くと、
# 字幕が読み仮名になる（2026-12-16 佐藤さん「読み方をそのまま字幕に書いてどうするの？ここはJAXAって書かないとダメでしょ？」）。
# 略語は元の表記（NASA、GPS、SAR）で書き、読みが無ければ readings.yaml に足す
_LETTERS = "ダブリュー|エックス|エイチ|ジェー|キュー|アール|ディー|ティー|エー|ビー|シー|イー|エフ|ジー|アイ|ケー|エル|エム|エヌ|オー|ピー|エス|ユー|ブイ|ワイ|ゼット"
_SPELLED = re.compile(r"(?<![ァ-ヶー・])(?:%s)(?:・?(?:%s))+(?:ワン|ツー|スリー)?(?![ァ-ヶー])" % (_LETTERS, _LETTERS))
_NUMBERED = re.compile(r"(?<![ァ-ヶー・])[ァ-ヶー]{2,}(?:ワン|ツー|スリー)(?:エー|ビー|シー|ディー)?(?:(?=ロケット|号|衛星)|(?![ァ-ヶー]))")


def reading_words():
    """readings.yaml の略語（大文字の英字）の読み → 元の表記。say にこの読みが単独で出たら止める"""
    path = ROOT / "video" / "readings.yaml"
    rows = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("readings", []) if path.exists() else []
    out = {}
    for r in rows:
        if not isinstance(r, dict) or r.get("regex"):
            continue
        a, b = str(r.get("from", "")), str(r.get("to", ""))
        # 略語・型番（大文字が2つ以上か、数字を含む。Xバンドのような英字と日本語の組も）だけ。Terra、Landsat のような
        # カタカナで書くのがふつうの名前と、HAND（ハンド）は見ない
        latin = re.findall(r"[A-Z]", a)
        abbr = len(latin) >= 2 or (re.search(r"[0-9０-９σ]", a) and a != b) or (latin and re.search(r"[^\x00-\x7f]", a))
        if abbr and re.fullmatch(r"[ァ-ヶー・ ]+", b) and a not in ("HAND",):
            out[b.replace(" ", "")] = a
    return out


def kana_spellings(say, words=None):
    """say の中の、英字の略語を読み仮名で書いた所（ナサ、ジーピーエス、センチネルワン）を [(読み, 元の表記の候補)] で返す"""
    words = reading_words() if words is None else words
    found = []
    for k in sorted(words, key=len, reverse=True):
        for m in re.finditer(r"(?<![ァ-ヶー・])%s(?![ァ-ヶー])" % re.escape(k), say):
            found.append((m.group(0), words[k]))
        say = re.sub(r"(?<![ァ-ヶー・])%s(?![ァ-ヶー])" % re.escape(k), "＃", say)
    for m in _SPELLED.finditer(say):
        found.append((m.group(0), "英字"))
    say = _SPELLED.sub("＃", say)
    for m in _NUMBERED.finditer(say):
        found.append((m.group(0), "数字（1、2）"))
    return found


LEN_MARK, LEN_STOP = 2300, 2600   # 5分前後（2026-12-18）


def scripts_to_check():
    out = []
    for p in sorted((ROOT / "video").glob("*/script.yaml")):
        if (p.parent / "youtube.json").exists() or p.parent.name.endswith("-en"):
            continue
        out.append(p)
    return out


def changed():
    base = os.environ.get("VERIFY_BASE", "origin/main")
    res = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=ROOT, capture_output=True, text=True)
    names = {ROOT / n for n in res.stdout.split()}
    return [p for p in sorted((ROOT / "video").glob("*/script.yaml")) if p in names]


def overlap(items, say):
    """画面の箇条書きが、ナレーションにそのまま読まれている割合（0〜1）。"""
    if not items or not say:
        return 0.0
    hit = 0
    for it in items:
        core = re.sub(r"[（(].*?[）)]", "", str(it)).strip("。 ")
        core = re.sub(r"[、。・「」]", "", core)
        if len(core) >= 12 and re.sub(r"[、。・「」\s]", "", say).find(core[:max(12, int(len(core) * 0.8))]) >= 0:
            hit += 1
    return hit / len(items)


def check(path):
    stop, mark = [], []
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"YAML が読めません：{e}"], []
    fstop, fmark = figure_check(path, doc)
    if doc.get("lang", "ja") != "ja":
        return fstop, fmark
    stop += fstop
    mark += fmark
    scenes = doc.get("scenes", [])
    if not scenes:
        return ["scenes がありません"], []
    text_all = "\n".join(str(s.get("say", "")) + "\n" + "\n".join(map(str, s.get("items", []) or [])) for s in scenes)
    heads = [s.get("heading", "") for s in scenes]

    # 1. 決まりに反する語
    for pat, why in BANNED:
        for i, s in enumerate(scenes):
            blob = str(s.get("say", "")) + "\n" + "\n".join(map(str, s.get("items", []) or [])) + "\n" + "\n".join("\n".join(map(str, r)) for r in (s.get("rows") or [])) + "\n" + "\n".join(map(str, s.get("credits", []) or []))
            m = pat.search(blob)
            if m:
                ctx = blob[max(0, m.start() - 10):m.end() + 10].replace("\n", " ")
                stop.append(f"場面{i + 1}「{s.get('heading', '')}」：{why}（…{ctx}…）")
                break

    # 2. 用語の混在
    for abbrs, longs in MIXED:
        a = sum(text_all.count(x) for x in abbrs)
        l = sum(text_all.count(x) for x in longs)
        if a and l and min(a, l) >= 3:
            mark.append(f"用語が混在：{'/'.join(abbrs)}（{a}回）と{'/'.join(longs)}（{l}回）。初出で説明して1つに統一する")

    # 3. できるようになること：章の用語（英字の略語か、章の題の語）と数字
    for i, s in enumerate(scenes):
        if "できるようになること" in str(s.get("heading", "")):
            items = s.get("items", []) or []
            has_term = any(re.search(r"[A-Z][A-Za-z0-9]{2,}|σ0|dB", str(it)) for it in items)
            has_num = any(re.search(r"\d", str(it)) for it in items)
            if not has_term:
                mark.append("「できるようになること」に章の用語（NDVI、InSAR、SCL、σ0 など）が無い")
            if not has_num:
                mark.append("「できるようになること」に具体の数字（目安、画素の大きさ、何本 など）が無い")
            for it in items:
                if len(str(it)) > 75:
                    mark.append(f"「できるようになること」の項目が長い（{len(str(it))}字。2行＝75字以内）：{str(it)[:30]}…")

    # 4. 具体例：しくみ・理由の場面に「たとえば」が無い
    for i, s in enumerate(scenes):
        h = str(s.get("heading", ""))
        if any(k in h for k in ("しくみ", "なぜ", "理由")) and not re.search(r"たとえば|例えば|計算してみ|具体的に", str(s.get("say", ""))):
            mark.append(f"場面{i + 1}「{h}」：具体例（「たとえば」）が無い")

    # 5. 画面の箇条書きをナレーションが丸読みしていないか
    for i, s in enumerate(scenes):
        if s.get("kind") in ("bullets", "steps") and s.get("items"):
            r = overlap(s["items"], str(s.get("say", "")))
            if r >= 0.8 and len(s["items"]) >= 3:
                mark.append(f"場面{i + 1}「{s.get('heading', '')}」：画面の箇条書きをナレーションがほぼそのまま読んでいる（{int(r * 100)}%）。画面は要点、ナレーションは理由と例に分ける")

    # 6. コードの場面：擬似コードと明示しているか
    for i, s in enumerate(scenes):
        if s.get("kind") == "code" and "宿題" not in str(s.get("heading", "")):
            blob = str(s.get("heading", "")) + str(s.get("code", "")) + str(s.get("say", ""))
            if "擬似コード" not in blob:
                mark.append(f"場面{i + 1}「{s.get('heading', '')}」：「説明用の擬似コード」と明示する（実在の関数に見える）")

    # 7. 表紙：結論を先に短く
    cover = scenes[0] if scenes[0].get("kind") == "cover" else None
    if cover:
        say = str(cover.get("say", ""))
        first_ans = re.search(r"答えは[、，](.{0,200}?)[。]", say)
        if first_ans and len(first_ans.group(1)) > 60:
            mark.append(f"表紙：「答えは…」の1文が長い（{len(first_ans.group(1))}字）。結論を短く言い、作業は分けて後から")

    # 8. 作例の数字に計算の根拠（credits）があるか
    cta = next((s for s in scenes if s.get("kind") == "cta"), None)
    creds = "\n".join(map(str, (cta or {}).get("credits", []) or []))
    if re.search(r"作例|例として置いた", creds) is None and re.search(r"たとえば.*\d", text_all):
        mark.append("作例の数字がありますが、締めの credits に「作例」「例として置いた値」と計算の根拠が書かれていません")

    # 9. 字幕に読み仮名が出ないか（say は字幕にそのまま出る）。投稿済みの台本は直さないので見ない
    if not (path.parent / "youtube.json").exists():
        words = reading_words()
        for i, s in enumerate(scenes):
            hits = kana_spellings(str(s.get("say", "")), words)
            if hits:
                shown = "、".join(f"{a}→{b}" for a, b in hits[:5])
                stop.append(f"場面{i + 1}「{s.get('heading', '')}」：say に読み仮名が書かれています（{shown}）。say は字幕にそのまま出るので、元の表記（NASA、GPS、センチネル1 など）で書き、読みは video/readings.yaml か台本の readings: に足す")

    # 10. 長さ（2026-12-18 佐藤さん「講義は5分くらいにしよう」）。講義は1本5分前後で、長い章は「その1」「その2」に分ける。
    #     ナレーションの字数で見る（exam の台本の約2,000〜2,300字が約5〜6分）。事例・転職・検定対策は印だけ。投稿済みの台本は見ない
    if not (path.parent / "youtube.json").exists() and path.parent.name.startswith(("lecture-", "usecase-", "career-", "exam-")):
        n = sum(len(str(s.get("say", ""))) for s in scenes)
        if path.parent.name.startswith("lecture-") and n > LEN_STOP:
            stop.append(f"講義のナレーションが長い（{n}字）。1本5分前後（{LEN_STOP}字まで）にする。場面を絞るか、「その1」「その2」の2本に分ける")
        elif n > LEN_MARK:
            mark.append(f"ナレーションがやや長い（{n}字）。5分前後（{LEN_MARK}字まで）が目安")

    return stop, mark


def art_only(paths):
    """動画を作る前の「絵の点検」（video ワークフローが1本ごとに呼ぶ）。箱だけの図が残っていたら終了コード1"""
    bad = 0
    for p in paths:
        doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if doc.get("lang", "ja") != "ja":
            continue
        stop, _ = figure_check(p, doc)
        stop = [x for x in stop if x.startswith("図「")]
        for x in stop:
            print(f"::error::{p.parent.name}：{x}")
        bad += len(stop)
    sys.exit(1 if bad else 0)


def main():
    if "--art" in sys.argv:
        return art_only([ROOT / a for a in sys.argv[1:] if not a.startswith("--")])
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        targets = [ROOT / a for a in args]
    elif "--changed" in sys.argv:
        targets = changed()
    else:
        targets = scripts_to_check()
    lines, n_stop, n_mark = ["# 台本の点検結果", ""], 0, 0
    if not targets:
        lines.append("点検する台本はありませんでした。")
    for p in targets:
        stop, mark = check(p)
        n_stop += len(stop)
        n_mark += len(mark)
        state = "止める" if stop else ("印あり" if mark else "問題なし")
        lines += [f"## {p.relative_to(ROOT).as_posix()}（{state}）", ""]
        lines += [f"- **止める**：{x}" for x in stop] + [f"- 印：{x}" for x in mark] + [""]
    lines.insert(2, f"台本 {len(targets)} 本、止める {n_stop} 件、印 {n_mark} 件\n")
    report = "\n".join(lines)
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(report + "\n")
    sys.exit(1 if n_stop else 0)


if __name__ == "__main__":
    main()
