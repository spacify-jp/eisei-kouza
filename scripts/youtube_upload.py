#!/usr/bin/env python3
"""できた動画をYouTubeに投稿する（既定は限定公開）。GitHub Actions から呼ばれる。

使い方：
  python scripts/youtube_upload.py <動画のid> [--privacy unlisted|private|public]
  python scripts/youtube_upload.py <動画のid> --short [--privacy public]   ショート（scripts/short.py が作った short.mp4）を投稿する

必要な環境変数：YT_CLIENT_ID、YT_CLIENT_SECRET、YT_REFRESH_TOKEN
投稿できたら、video/<id>/youtube.json に動画のidとURLを書く（ショートは short.json。サムネイルと再生リストは付けない）。
"""
import json
import os
import sys
from pathlib import Path

import google.oauth2.credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parent.parent
vid = sys.argv[1]
privacy = sys.argv[sys.argv.index("--privacy") + 1] if "--privacy" in sys.argv else "unlisted"
channel = sys.argv[sys.argv.index("--channel") + 1] if "--channel" in sys.argv else "ja"
suffix = "_EN" if channel == "en" else ""
short = "--short" in sys.argv
vdir = ROOT / "video" / vid
mp4 = vdir / ("short.mp4" if short else f"{vid}.mp4")
if not mp4.exists():
    sys.exit(f"動画がありません：{mp4}")

def env(name):
    v = os.environ.get(name, "").strip().strip('"').strip("'")
    if not v:
        sys.exit(f"環境変数 {name} が空です。GitHubのSecretsを確認してください")
    return v

cid = env("YT_CLIENT_ID" + suffix)
print(f"  投稿先チャンネル：{channel}　クライアントID：{cid[:16]}…{cid[-30:]}")
creds = google.oauth2.credentials.Credentials(
    None, refresh_token=env("YT_REFRESH_TOKEN" + suffix), token_uri="https://oauth2.googleapis.com/token",
    client_id=cid, client_secret=env("YT_CLIENT_SECRET" + suffix),
    scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"])
yt = build("youtube", "v3", credentials=creds)

desc_path = vdir / ("short_description.txt" if short else "description.txt")
description = desc_path.read_text(encoding="utf-8") if desc_path.exists() else ""
title = description.splitlines()[0] if description else vid
tags = []
meta_path = vdir / ("short_meta.json" if short else "meta.json")   # video.py（ショートは short.py）が作る。検索向けの題名とタグ
if meta_path.exists():
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    title = meta.get("title") or title
    tags = meta.get("tags") or []
body = {"snippet": {"title": title[:100], "description": description[:4900], "defaultLanguage": ("en" if channel == "en" else "ja"),
                    "defaultAudioLanguage": ("en" if channel == "en" else "ja"),
                    "tags": tags[:30],
                    "categoryId": "27"},   # 27 = 教育
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
req = yt.videos().insert(part="snippet,status", body=body,
                         media_body=MediaFileUpload(str(mp4), chunksize=8 * 1024 * 1024, resumable=True))
res = None
while res is None:
    status, res = req.next_chunk()
    if status:
        print(f"  {int(status.progress() * 100)}%")
yid = res["id"]
if short:   # ショートはサムネイルを選べず、再生リストにも入れない
    out = {"id": yid, "url": f"https://youtube.com/shorts/{yid}", "privacy": privacy, "title": title}
    (vdir / "short.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ショートを投稿しました（{privacy}）：{out['url']}")
    sys.exit(0)
thumb = vdir / "thumbnail.png"
if thumb.exists():
    try:
        yt.thumbnails().set(videoId=yid, media_body=MediaFileUpload(str(thumb), mimetype="image/png")).execute()
    except Exception as e:  # サムネイルの設定は、電話番号の確認が済んだチャンネルだけで使える
        detail = getattr(e, "content", b"")
        detail = detail.decode("utf-8", "replace")[:600] if isinstance(detail, bytes) else str(e)[:600]
        print(f"  サムネイルは設定できませんでした（{e.__class__.__name__}：{detail}）。scripts/youtube_thumbs.py（Actions の yt-thumbs）で付け直せます")
# 再生リスト（台本の playlist:）。無ければ作る。同じ playlist の投稿済みの動画で、まだ入っていないものも入れる。
# 失敗しても投稿は成功のまま（作った直後は 409 が返ることがあるので、少し待って試し直す）
import time
pl_name = ""
try:
    import yaml
    pl_name = ((yaml.safe_load((vdir / "script.yaml").read_text(encoding="utf-8")) or {}).get("playlist") or "").strip()
except Exception:
    pass
if pl_name:
    try:
        pid, tok = None, None
        while pid is None:
            r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=tok).execute()
            pid = next((p["id"] for p in r.get("items", []) if p["snippet"]["title"] == pl_name), None)
            tok = r.get("nextPageToken")
            if not tok:
                break
        if pid is None:
            pid = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": pl_name, "defaultLanguage": ("en" if channel == "en" else "ja")},
                                                                      "status": {"privacyStatus": "public"}}).execute()["id"]
            print(f"  再生リストを作りました：{pl_name}")
            time.sleep(10)
        have, tok = set(), None
        while True:
            r = yt.playlistItems().list(part="contentDetails", playlistId=pid, maxResults=50, pageToken=tok).execute()
            have |= {i["contentDetails"]["videoId"] for i in r.get("items", [])}
            tok = r.get("nextPageToken")
            if not tok:
                break
        want = []
        for sp in sorted((ROOT / "video").glob("*/script.yaml")):
            yj = sp.parent / "youtube.json"
            if sp.parent.name == vid or not yj.exists():
                continue
            try:
                if ((yaml.safe_load(sp.read_text(encoding="utf-8")) or {}).get("playlist") or "").strip() == pl_name:
                    want.append(json.loads(yj.read_text(encoding="utf-8"))["id"])
            except Exception:
                pass
        want.append(yid)
        for v in want:
            if v in have:
                continue
            for i in range(4):
                try:
                    yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": v}}}).execute()
                    print(f"  再生リストに入れました：{pl_name}（{v}）")
                    break
                except Exception as e:
                    if i == 3:
                        raise
                    time.sleep(15)
    except Exception as e:
        print(f"  再生リストに入れられませんでした（{e.__class__.__name__}: {str(e)[:200]}）")
out = {"id": yid, "url": f"https://youtu.be/{yid}", "privacy": privacy, "title": title}
(vdir / "youtube.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"投稿しました（{privacy}）：{out['url']}")
