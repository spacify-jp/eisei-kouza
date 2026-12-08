#!/usr/bin/env python3
"""投稿済みの動画の題名・説明・サムネイルを、リポジトリの今の中身に合わせて直す（アナリティクスを見た改善の反映用）。
GitHub Actions の yt-update から呼ばれる。

使い方：
  python scripts/youtube_update.py <動画のid> ...

- 題名：台本の yt_title（無ければ title）。video.py と同じ決まり（seo_title）で作る
- 説明：video/<id>/description.txt。1行目は題名に置き換えてから送る（ファイルも直す）
- サムネイル：video/<id>/thumbnail.png（ワークフローが video.py --thumb で作り直してから呼ぶ）
- 直した記録を data/youtube/changes.jsonl に1行ずつ足す（あとで、直す前と後の数字を比べるため）
必要な環境変数：YT_CLIENT_ID、YT_CLIENT_SECRET、YT_REFRESH_TOKEN（英語は *_EN）
"""
import datetime
import json
import os
import sys
from pathlib import Path

import yaml
import google.oauth2.credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import video  # noqa: E402  seo_title を使う

clients = {}


def yt_for(ch):
    if ch not in clients:
        suf = "_EN" if ch == "en" else ""
        creds = google.oauth2.credentials.Credentials(
            None, refresh_token=os.environ["YT_REFRESH_TOKEN" + suf], token_uri="https://oauth2.googleapis.com/token",
            client_id=os.environ["YT_CLIENT_ID" + suf], client_secret=os.environ["YT_CLIENT_SECRET" + suf],
            scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"])
        clients[ch] = build("youtube", "v3", credentials=creds)
    return clients[ch]


log = ROOT / "data" / "youtube" / "changes.jsonl"
log.parent.mkdir(parents=True, exist_ok=True)
bad = 0
for vid in sys.argv[1:]:
    vdir = ROOT / "video" / vid
    yj = vdir / "youtube.json"
    if not yj.exists():
        print(f"とばす（未投稿）：{vid}")
        continue
    info = json.loads(yj.read_text(encoding="utf-8"))
    ctx = yaml.safe_load((vdir / "script.yaml").read_text(encoding="utf-8"))
    video.LANG = ctx.get("lang", "ja")
    ch = "en" if vid.endswith("-en") else "ja"
    yt = yt_for(ch)
    title = video.seo_title(ctx, vid)
    desc_p = vdir / "description.txt"
    desc = desc_p.read_text(encoding="utf-8").splitlines() if desc_p.exists() else []
    if desc:
        desc[0] = title
        desc_p.write_text("\n".join(desc) + "\n", encoding="utf-8")
    try:
        cur = yt.videos().list(part="snippet", id=info["id"]).execute()["items"][0]["snippet"]
        before = {"title": cur["title"]}
        new = {k: cur[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in cur}
        new["title"] = title[:100]
        if desc:
            new["description"] = "\n".join(desc)[:4900]
        changed = new["title"] != cur["title"] or new.get("description") != cur.get("description")
        if changed:
            yt.videos().update(part="snippet", body={"id": info["id"], "snippet": new}).execute()
        th = vdir / "thumbnail.png"
        if th.exists():
            yt.thumbnails().set(videoId=info["id"], media_body=MediaFileUpload(str(th), mimetype="image/png")).execute()
        info["title"] = title
        yj.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"date": datetime.date.today().isoformat(), "vid": vid, "id": info["id"], "before_title": before["title"],
                                "title": title, "thumb": ctx.get("thumb", ""), "snippet_changed": changed}, ensure_ascii=False) + "\n")
        print(f"直しました：{vid}（{info['id']}）{before['title']} → {title}")
    except HttpError as e:
        bad += 1
        print(f"直せませんでした：{vid} HTTP {e.resp.status}：{e.content.decode('utf-8', 'replace')[:400]}")
sys.exit(1 if bad else 0)
