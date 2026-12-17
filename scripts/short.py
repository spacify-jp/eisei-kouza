#!/usr/bin/env python3
"""ショート動画（縦 1080×1920・60秒前後）を、投稿済みの検定対策の動画の練習問題から作る（2026-12-18 佐藤さん「ショート動画を出そう」）。

使い方：
  python scripts/short.py <動画のid>            video/<id>/short.mp4 と short_description.txt・short_meta.json を作る
  python scripts/short.py <動画のid> --slides   縦の画面だけ作る（確認用。video/<id>/_short/short_NN.png）
  python scripts/short.py --todo [N]            ショートを作る候補（投稿済み・練習問題あり・short.json なし）を N 本まで出す

中身は台本の「練習問題」と「正解は〇」の場面から自動で取る。台本に書き足すものは無い。
変えたいときだけ、台本に short: を書く（q_say：問いの読み上げ、a_say：正解の読み上げ、end_say：締め）。
  1. 問い（4択を画面に出して読む）
  2. 正解（正しい選択肢に色を付け、理由を2文まで）
  3. 締め（解説の続きは本編で。本編の URL は説明欄）
声は本編と同じ（video.py の pick_voice。動画の id で決まる）。読みの直しは video/readings.yaml がそのまま効く。
投稿は youtube_upload.py <id> --short（ショートは video/<id>/short.json に記録する）。動かすのは .github/workflows/shorts.yml。
"""
import json
import re
import subprocess
import sys
import wave
from html import escape
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import video as V  # noqa: E402

SW, SH = 1080, 1920
NAVY, WHITE, ORANGE, SLATE, INK, MIST = V.NAVY, V.WHITE, V.ORANGE, V.SLATE, V.INK, V.MIST
FONT = V.FONT
SUB_UNITS = 17           # 字幕の1行の字数（全角）
TOP, BOTTOM = 230, 1330  # 本文を置く範囲（下は字幕と、ショートの画面の下の帯を避ける）


def scenes_of(ctx):
    """台本から、練習問題の場面と正解の場面を取る。無ければ None"""
    sc = ctx.get("scenes") or []
    q = next((s for s in sc if "練習問題" in str(s.get("heading", "")) and s.get("items")), None)
    a = next((s for s in sc if str(s.get("heading", "")).startswith("正解は")), None)
    if not q or not a:
        return None
    m = re.match(r"正解は\s*([ア-エ])", str(a.get("heading", "")))
    if not m:
        return None
    return q, a, m.group(1)


def spelled(text):
    """古い台本の読み仮名（ナサ・ジャクサなど）を、字幕のために元の英字の表記に戻す。
    声は video.py の speakable が readings.yaml でまた読みに直すので、読み方は変わらない"""
    for r in (yaml.safe_load((ROOT / "video" / "readings.yaml").read_text(encoding="utf-8")) or {}).get("readings", []):
        if isinstance(r, dict) and not r.get("regex") and re.fullmatch(r"[A-Za-z0-9-]+", str(r.get("from", ""))):
            # 前後がカタカナのときは別の言葉の一部（サテライトの「テラ」など）なので戻さない
            text = re.sub(r"(?<![ァ-ヶー])" + re.escape(str(r["to"])) + r"(?![ァ-ヶー])", str(r["from"]), text)
    return text


def says(ctx, q, a):
    """3つの場面の読み上げ"""
    over = ctx.get("short") or {}
    qs = str(q.get("say", "")).strip()
    qs = re.sub(r"^(ここで)?練習問題です。", "サテライトデータビジネス検定の練習問題です。", qs)
    qs = re.sub(r"(少し)?考えてみてください。?$", "", qs).strip() + "あなたはどれだと思いますか。"
    sents = V.split_sentences(str(a.get("say", "")))
    a_say = "".join(sents[:2])
    end = "くわしい解説と、ほかの選択肢がなぜ違うのかは、本編の動画で。説明欄のリンクから見られます。"
    return tuple(spelled(x) for x in (over.get("q_say") or qs, over.get("a_say") or a_say, over.get("end_say") or end))


def t(x, y, lines, size, fill=INK, weight="normal", lh=1.4, anchor="start"):
    return V.text(x, y, lines, size, fill, weight, lh=lh, anchor=anchor)


def head(ctx, label):
    """上の帯：シリーズと章の番号"""
    kick = re.sub(r"^.*｜", "", str(ctx.get("yt_title", ""))) or str(ctx.get("kicker", ""))
    return [f'<rect width="{SW}" height="{SH}" fill="#ffffff"/>',
            f'<rect width="{SW}" height="190" fill="{NAVY}"/>',
            t(60, 82, kick, 36, ORANGE, "bold"),
            t(60, 146, "Satellite to Decision", 30, WHITE, "bold"),
            f'<rect x="{SW - 300}" y="58" width="240" height="84" rx="42" fill="{ORANGE}"/>',
            t(SW - 180, 113, label, 38, NAVY, "900", anchor="middle"),
            f'<rect x="0" y="{BOTTOM + 40}" width="{SW}" height="{SH - BOTTOM - 40}" fill="{NAVY}"/>']


def keep_numbers(lines):
    """行の切れ目で数字（5,775 など）が割れないよう、行末の数字の切れ端を次の行へ送る"""
    out = list(lines)
    for i in range(len(out) - 1):
        m = re.search(r"[0-9][0-9,.]*$", out[i])
        if m and re.match(r"[0-9,.]", out[i + 1]) and m.start() > 0:
            out[i + 1] = out[i][m.start():] + out[i + 1]
            out[i] = out[i][:m.start()]
    return out


def choice_cards(items, y, right=None, dim=False):
    """選択肢のカード。right に正解の記号（ア〜エ）を渡すと、その札だけ色を付ける"""
    out, y0 = [], y
    for it in items:
        it = str(it).strip()
        mark, body = (it[0], it[1:].strip(" 　")) if it[:1] in "アイウエ" else ("", it)
        lines = keep_numbers(V.wrap(body, 17))[:3]
        h = 44 + 58 * len(lines)
        ok = right and mark == right
        bg = ORANGE if ok else (MIST if not dim else "#f4f6f8")
        fg = NAVY if ok or not dim else "#9aa6b5"
        out.append(f'<rect x="60" y="{y0}" width="{SW - 120}" height="{h}" rx="22" fill="{bg}"/>')
        out.append(t(100, y0 + 72, mark, 54, fg, "900"))
        out.append(t(180, y0 + 70, lines, 46, fg, "bold" if ok else "normal", lh=1.26))
        y0 += h + 22
    return out, y0


def slide_q(ctx, q):
    lead = str(q.get("lead") or q.get("heading", ""))
    lines = V.wrap("Q. " + lead, 19)[:4]
    body = head(ctx, "4択") + [t(60, TOP + 70, lines, 54, NAVY, "900", lh=1.3)]
    cards, _ = choice_cards(q["items"], TOP + 90 + 70 * len(lines))
    return svg(body + cards)


def slide_a(ctx, q, a, right):
    reasons = [str(x) for x in (a.get("items") or []) if str(x).startswith(right)]
    body = head(ctx, "正解") + [t(60, TOP + 80, f"正解は {right}", 76, ORANGE, "900")]
    cards, y = choice_cards(q["items"], TOP + 130, right=right, dim=True)
    body += cards
    if reasons:
        r = re.sub(r"^[ア-エ][：:　\s]*", "", reasons[0])
        body.append(t(60, min(y + 60, BOTTOM - 40), V.wrap(r, 21)[:2], 40, INK, "bold", lh=1.3))
    return svg(body)


def slide_end(ctx):
    num = re.sub(r"^.*｜", "", str(ctx.get("yt_title", "")))
    title = re.sub(r"｜.*$", "", str(ctx.get("yt_title", ctx.get("title", ""))))
    body = [f'<rect width="{SW}" height="{SH}" fill="{NAVY}"/>',
            t(SW / 2, 420, "解説の続きは", 64, WHITE, "900", anchor="middle"),
            t(SW / 2, 520, "本編の動画で", 84, ORANGE, "900", anchor="middle"),
            f'<rect x="80" y="640" width="{SW - 160}" height="360" rx="30" fill="#ffffff"/>',
            t(SW / 2, 730, num, 40, SLATE, "bold", anchor="middle"),
            t(SW / 2, 820, V.wrap(title, 18)[:2], 52, NAVY, "900", lh=1.3, anchor="middle"),
            t(SW / 2, 1110, "リンクは説明欄から", 46, WHITE, "bold", anchor="middle"),
            t(SW / 2, 1190, "第1〜2章は無料の講座でも読めます", 38, SLATE, "normal", anchor="middle")]
    return svg(body)


def svg(parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SW} {SH}" width="{SW}" height="{SH}" '
            f'font-family="{FONT}">{"".join(parts)}</svg>')


def to_png(svg_text, png):
    browser = V.find_browser()
    if not browser:
        raise RuntimeError("縦の画面を画像にするブラウザ（Chromium）が見つかりません")
    html = png.with_suffix(".html")
    html.write_text(f'<html><body style="margin:0">{svg_text}</body></html>', encoding="utf-8")
    png.unlink(missing_ok=True)
    subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={SW},{SH + 200}", f"--screenshot={png}", html.resolve().as_uri()],
                   capture_output=True, text=True, timeout=120)
    html.unlink()
    if not png.exists():
        raise RuntimeError(f"ブラウザが画像を書けませんでした：{png}")
    Image.open(png).crop((0, 0, SW, SH)).save(png)


def ass_head():
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {SW}
PlayResY: {SH}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans CJK JP,54,&H00F7F5F2,&H00FFFFFF,&H00241509,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,8,70,70,{BOTTOM + 80},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def description(vid, ctx, q, story=None):
    """説明欄と題名。本編の URL（youtube.json）と、無料の講座のそのステップ"""
    yj = json.loads((ROOT / "video" / vid / "youtube.json").read_text(encoding="utf-8"))
    cta = next((s for s in ctx["scenes"] if s.get("kind") == "cta"), {})
    step = V.yt_tag(cta.get("url_full") or "https://satellite-to-decision.com/learn/", vid, "short")
    quiz = V.yt_tag("https://satellite-to-decision.com/learn/#quiz", vid, "short-quiz")
    lead = str(q.get("lead") or "")
    num = re.sub(r"^.*｜", "", str(ctx.get("yt_title", "")))
    title = f"{lead}｜{num} #shorts"
    if story and story.get("title"):
        title = f"{story['title']} #shorts"
    if len(title) > 95:
        title = f"{lead[:95 - len(num) - 12]}…｜{num} #shorts"
    desc = [title, "",
            f"▶ 本編（解説の続き）：{yj.get('title', '')}", yj["url"], "",
            "▶ このステップの本文と出典（無料の講座。ログイン不要）", step, "",
            "▶ 自分の弱い科目は、無料の10問力試し（約5分）で", quiz, "",
            "#サテライトデータビジネス検定 #衛星データ #宇宙ビジネス #shorts"]
    tags = ["サテライトデータビジネス検定", "検定対策", "練習問題", "衛星データ", "宇宙ビジネス", "shorts"] + list(ctx.get("tags") or [])
    return title, "\n".join(desc) + "\n", list(dict.fromkeys(tags))[:30]


# ── 物語のショート（2026-12-18 佐藤さん「ショート動画はストーリーが大事」）────────────
# video/<id>/short.yaml に beats（1つの画面＝1つの区切り）を書くと、問題と正解の形ではなく、物語で作る。
# 投稿済みの台本（script.yaml）は触らない。事実は本編の台本にあることだけ。
#   title: 投稿の題名（#shorts は自動で付く）
#   beats:
#     - look: hook | era | num | quiz | count | reveal | text | end
#       kicker: 小さな見出し   big: 大きな文字（\n で改行）   sub: 下の小さな文字
#       from / to: num の前と後（例 650ドル → 4,400ドル）   say: 読み上げ（字幕にも出る）   nosub: true で字幕を出さない
def beats_of(vdir):
    p = vdir / "short.yaml"
    if not p.exists():
        return None
    doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return doc if doc.get("beats") else None


def big_lines(x):
    return [l for l in str(x or "").split("\n") if l]


def beat_svg(ctx, b, i, n):
    look = b.get("look", "text")
    dark = look in ("hook", "count", "reveal", "end", "text")
    bg, fg = (NAVY, WHITE) if dark else ("#ffffff", NAVY)
    if look == "reveal":
        bg = ORANGE
        fg = NAVY
    out = [f'<rect width="{SW}" height="{SH}" fill="{bg}"/>',
           f'<rect x="0" y="{BOTTOM + 40}" width="{SW}" height="{SH - BOTTOM - 40}" fill="{NAVY}"/>']
    # 進み具合の細い線（最後まで見たくなる）
    out.append(f'<rect x="0" y="0" width="{SW * (i + 1) / n:.0f}" height="14" fill="{ORANGE if look != "reveal" else NAVY}"/>')
    kick, big, sub = b.get("kicker", ""), big_lines(b.get("big")), b.get("sub", "")
    accent = NAVY if look == "reveal" else ORANGE
    if look == "count":
        out.append(t(SW / 2, 900, str(b.get("big", "")), 520, ORANGE, "900", anchor="middle"))
        if kick:
            out.append(t(SW / 2, 380, kick, 60, WHITE, "bold", anchor="middle"))
        return svg(out)
    if look == "num":
        out += [t(SW / 2, 380, kick, 58, SLATE, "bold", anchor="middle"),
                t(SW / 2, 600, str(b.get("from", "")), 120, "#9aa6b5", "900", anchor="middle"),
                f'<path d="M{SW / 2} 680 L{SW / 2} 860" stroke="{ORANGE}" stroke-width="26"/>',
                f'<path d="M{SW / 2 - 70} 830 L{SW / 2} 920 L{SW / 2 + 70} 830 Z" fill="{ORANGE}"/>',
                t(SW / 2, 1120, str(b.get("to", "")), 170, ORANGE, "900", anchor="middle")]
        if sub:
            out.append(t(SW / 2, 1260, sub, 50, NAVY, "bold", anchor="middle"))
        return svg(out)
    # 画面の幅いっぱいに大きく（半角の字は幅を約0.6字に数える）
    cap = {"reveal": 330, "end": 150}.get(look, 190)
    wid = max((sum(0.6 if ord(c) < 0x2000 else 1 for c in l) for l in big), default=1)
    size = int(min(cap, (SW - 90) / max(wid, 1)))
    lh = 1.22
    h = size * lh * len(big)
    y0 = (TOP + BOTTOM) / 2 - h / 2 + size * 0.85
    if kick:
        out.append(f'<rect x="{SW / 2 - (len(kick) * 31 + 50)}" y="{y0 - size - 130}" width="{len(kick) * 62 + 100}" height="96" rx="48" fill="{accent}"/>')
        out.append(t(SW / 2, y0 - size - 64, kick, 58, NAVY if look != "reveal" else WHITE, "900", anchor="middle"))
    for k, line in enumerate(big):
        col = fg
        if look in ("hook", "end", "quiz") and k == len(big) - 1:
            col = ORANGE if look != "quiz" else ORANGE
        out.append(t(SW / 2, y0 + k * size * lh, line, size, col, "900", anchor="middle"))
    if sub:
        out.append(t(SW / 2, y0 + h + 40, V.wrap(sub, 16)[:2], 60, SLATE if look not in ("reveal",) else NAVY, "bold", lh=1.3, anchor="middle"))
    return svg(out)


def story_parts(ctx, doc):
    bs = doc["beats"]
    return [(beat_svg(ctx, b, i, len(bs)), spelled(str(b.get("say", "")).strip()), bool(b.get("nosub"))) for i, b in enumerate(bs)]


def build(vid, slides_only=False):
    vdir = ROOT / "video" / vid
    ctx = yaml.safe_load((vdir / "script.yaml").read_text(encoding="utf-8"))
    V.LANG = ctx.get("lang", "ja")
    story = beats_of(vdir)
    got = scenes_of(ctx)
    if not got and not story:
        sys.exit(f"{vid}：練習問題と「正解は〇」の場面が見つかりません")
    q = got[0] if got else {}
    work = vdir / "_short"
    work.mkdir(exist_ok=True)
    if story:
        parts = story_parts(ctx, story)
    else:
        _, a, right = got
        q_say, a_say, end_say = says(ctx, q, a)
        parts = [(slide_q(ctx, q), q_say, False), (slide_a(ctx, q, a, right), a_say, False), (slide_end(ctx), end_say, False)]
    for i, (sv, _, _) in enumerate(parts):
        to_png(sv, work / f"short_{i:02d}.png")
    print(f"縦の画面 {len(parts)} 枚：{work.relative_to(ROOT)}")
    if slides_only:
        return
    ctx["_voice"] = V.pick_voice(ctx, vid)   # 本編と同じ声
    print(f"声：{ctx['_voice']['name']}")
    vkey = ctx["_voice"].get("id", ctx["_voice"]["name"])
    V.synth_batch([(s, work / f"s{i:02d}_{j:02d}_{vkey}.wav")
                   for i, (_, say, _) in enumerate(parts) for j, s in enumerate(V.split_sentences(say))], ctx)
    clips, total_all = [], 0.0
    for i, (_, say, nosub) in enumerate(parts):
        sents = V.split_sentences(say)
        wavs, times, tt = [], [], 0.25
        for j, s in enumerate(sents):
            wv = work / f"s{i:02d}_{j:02d}_{vkey}.wav"
            if not wv.exists():
                V.synth(s, wv, ctx)
            d = V.wav_len(wv)
            times.append((tt, tt + d, s))
            tt += d + (0.1 if story else 0.2)
            wavs.append(wv)
        with wave.open(str(wavs[0])) as w0:
            sr, sw = w0.getframerate(), w0.getsampwidth()
        lead = work / "lead.wav"
        with wave.open(str(lead), "wb") as w:
            w.setnchannels(1); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(b"\x00" * int(sr * 0.05) * sw)
        audio = work / f"audio_{i:02d}.wav"
        V.concat_wavs([lead] + wavs, 0.1 if story else 0.2, audio)
        total = V.wav_len(audio) + (1.2 if i == len(parts) - 1 else (0.1 if story else 0.3))
        ev = []
        for x, y, s in ([] if nosub else times):
            for k, (sa, sb, chunk) in enumerate(V.subtitle_events(x, y, s, SUB_UNITS, 2)):
                joined = "\\N".join(V.wrap(chunk, SUB_UNITS)[:2])
                ev.append(f"Dialogue: 0,{V.ass_time(sa)},{V.ass_time(sb + (0.2 if k == 0 else 0))},Sub,,0,0,0,,{joined}")
        ass = work / f"sub_{i:02d}.ass"
        ass.write_text(ass_head() + "\n".join(ev) + "\n", encoding="utf-8")
        out = work / f"clip_{i:02d}.mp4"
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", f"short_{i:02d}.png",
                            "-i", audio.name, "-filter_complex", f"[0:v]ass={ass.name}[v]", "-map", "[v]", "-map", "1:a",
                            "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-r", "30",
                            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", out.name], cwd=work, capture_output=True, text=True)
        if r.returncode:
            print(r.stderr[-800:])
            sys.exit(1)
        clips.append(out)
        total_all += total
        print(f"  場面 {i + 1}/{len(parts)}：{total:.0f}秒")
    lst = work / "all.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in clips), encoding="utf-8")
    final = vdir / "short.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", str(final.resolve())],
                   cwd=work, check=True)
    if total_all > 178:
        sys.exit(f"{vid}：ショートが長すぎます（{total_all:.0f}秒。YouTube のショートは3分まで）。台本の short: で読み上げを短くしてください")
    title, desc, tags = description(vid, ctx, q, story)
    (vdir / "short_description.txt").write_text(desc, encoding="utf-8")
    (vdir / "short_meta.json").write_text(json.dumps({"title": title, "tags": tags}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"できました：{final.relative_to(ROOT)}（{total_all:.0f}秒）{'　※60秒を超えています' if total_all > 60 else ''}")


def todo(n=2):
    """ショートを作る候補：検定対策（exam-*）で、本編を投稿済み、練習問題があり、short.json が無いもの。番号の順"""
    out = []
    for p in sorted((ROOT / "video").glob("exam-*/script.yaml")):
        d = p.parent
        if not (d / "youtube.json").exists() or (d / "short.json").exists():
            continue
        try:
            ctx = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        if ctx.get("short") is False or not scenes_of(ctx):
            continue
        out.append(d.name)
    return out[:n]


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args[0] == "--todo":
        print(" ".join(todo(int(args[1]) if len(args) > 1 else 2)))
    else:
        build(args[0], slides_only="--slides" in args)
