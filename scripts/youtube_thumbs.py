#!/usr/bin/env python3
"""投稿済みの動画に、サムネイル（video/<id>/thumbnail.png）を付け直す。GitHub Actions の yt-thumbs から呼ばれる。

使い方：
  python scripts/youtube_thumbs.py --channel ja <動画のid> ...   指定した動画
  python scripts/youtube_thumbs.py --channel ja --all            そのチャンネルの投稿済みの動画すべて

必要な環境変数：YT_CLIENT_ID、YT_CLIENT_SECRET、YT_REFRESH_TOKEN（英語は *_EN）
"""
import json
import os
import sys
from pathlib import Path

import google.oauth2.credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
channel = args[args.index("--channel") + 1] if "--channel" in args else "ja"
suffix = "_EN" if channel == "en" else ""
ids = [a for a in args if not a.startswith("--") and a != channel]
if "--all" in args:
    ids = [p.parent.name for p in sorted((ROOT / "video").glob("*/youtube.json"))
           if p.parent.name.endswith("-en") == (channel == "en")]

creds = google.oauth2.credentials.Credentials(
    None, refresh_token=os.environ["YT_REFRESH_TOKEN" + suffix], token_uri="https://oauth2.googleapis.com/token",
    client_id=os.environ["YT_CLIENT_ID" + suffix], client_secret=os.environ["YT_CLIENT_SECRET" + suffix],
    scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"])
yt = build("youtube", "v3", credentials=creds)
ok = ng = 0
for vid in ids:
    vdir = ROOT / "video" / vid
    yj, th = vdir / "youtube.json", vdir / "thumbnail.png"
    if not yj.exists() or not th.exists():
        print(f"とばす（youtube.json か thumbnail.png が無い）：{vid}")
        continue
    yid = json.loads(yj.read_text(encoding="utf-8"))["id"]
    try:
        yt.thumbnails().set(videoId=yid, media_body=MediaFileUpload(str(th), mimetype="image/png")).execute()
        ok += 1
        print(f"付けました：{vid}（{yid}）")
    except HttpError as e:
        ng += 1
        print(f"付けられませんでした：{vid}（{yid}）HTTP {e.resp.status}：{e.content.decode('utf-8', 'replace')[:600]}")
print(f"付けた {ok} 本、付けられなかった {ng} 本")
sys.exit(1 if ng and not ok else 0)
