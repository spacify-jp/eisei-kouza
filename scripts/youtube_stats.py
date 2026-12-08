#!/usr/bin/env python3
"""YouTube の数字を集めて data/youtube/ に書く。GitHub Actions の yt-stats（毎日）から呼ばれる。

書くもの：
  data/youtube/stats.json     動画ごとの今の数字（再生数、高評価、コメント。鍵に分析の権限があれば、
                              視聴維持率、平均視聴時間、登録者の増減、表示回数とクリック率も）と、チャンネルごとの流入元（直近28日）
  data/youtube/history.jsonl  日ごとの記録（動画ごとの再生数と、取れれば視聴維持率）。伸び方を見るため

分析（YouTube Analytics API）には、鍵に yt-analytics.readonly の権限が要る。無ければ、その部分は飛ばして
stats.json の analytics に "権限なし" と書く（docs/youtube-setup.md の手順4で鍵を作り直すと取れる）。
"""
import datetime
import json
import os
from pathlib import Path

import google.oauth2.credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "youtube"
OUT.mkdir(parents=True, exist_ok=True)
today = datetime.date.today()
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]


def creds_for(ch):
    suf = "_EN" if ch == "en" else ""
    if not os.environ.get("YT_REFRESH_TOKEN" + suf):
        return None
    return google.oauth2.credentials.Credentials(
        None, refresh_token=os.environ["YT_REFRESH_TOKEN" + suf], token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID" + suf], client_secret=os.environ["YT_CLIENT_SECRET" + suf])


posted = {}
for yj in sorted((ROOT / "video").glob("*/youtube.json")):
    vid = yj.parent.name
    info = json.loads(yj.read_text(encoding="utf-8"))
    posted[vid] = {"vid": vid, "id": info["id"], "title": info.get("title", ""), "channel": "en" if vid.endswith("-en") else "ja",
                   "kind": vid.split("-")[0]}

channels = {}
for ch in ("ja", "en"):
    cr = creds_for(ch)
    if not cr:
        continue
    yt = build("youtube", "v3", credentials=cr)
    vids = [v for v in posted.values() if v["channel"] == ch]
    byid = {v["id"]: v for v in vids}
    for i in range(0, len(vids), 50):
        r = yt.videos().list(part="statistics,snippet,contentDetails", id=",".join(v["id"] for v in vids[i:i + 50])).execute()
        for it in r.get("items", []):
            v, st = byid[it["id"]], it.get("statistics", {})
            v.update({"published": it["snippet"]["publishedAt"][:10], "yt_title": it["snippet"]["title"],
                      "duration": it["contentDetails"].get("duration", ""),
                      "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0))})
    chinfo = yt.channels().list(part="statistics,snippet", mine=True).execute()["items"][0]
    channels[ch] = {"name": chinfo["snippet"]["title"], "subscribers": int(chinfo["statistics"].get("subscriberCount", 0)),
                    "views": int(chinfo["statistics"].get("viewCount", 0)), "videos": int(chinfo["statistics"].get("videoCount", 0))}
    # 分析（権限があれば）
    try:
        ya = build("youtubeAnalytics", "v2", credentials=cr)
        start = "2025-01-01"
        for i in range(0, len(vids), 40):
            part = vids[i:i + 40]
            r = ya.reports().query(ids="channel==MINE", startDate=start, endDate=today.isoformat(), dimensions="video",
                                   metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost",
                                   filters="video==" + ",".join(v["id"] for v in part), maxResults=200).execute()
            cols = [c["name"] for c in r["columnHeaders"]]
            for row in r.get("rows", []):
                d = dict(zip(cols, row))
                byid[d["video"]].update({"minutes": d["estimatedMinutesWatched"], "avg_view_sec": d["averageViewDuration"],
                                         "avg_view_pct": round(d["averageViewPercentage"], 1),
                                         "subs_gained": d["subscribersGained"], "subs_lost": d["subscribersLost"]})
        # 表示回数とクリック率（API で取れないことがある。取れなければ飛ばす）
        # 動画を絞り込む形は 400 になるため、上位の動画の一覧（並べ替え・最大200本）の形で取る
        try:
            r = ya.reports().query(ids="channel==MINE", startDate=start, endDate=today.isoformat(), dimensions="video",
                                   metrics="videoThumbnailImpressions,videoThumbnailImpressionsClickRate",
                                   sort="-videoThumbnailImpressions", maxResults=200).execute()
            cols = [c["name"] for c in r["columnHeaders"]]
            for row in r.get("rows", []):
                d = dict(zip(cols, row))
                if d["video"] in byid:
                    byid[d["video"]].update({"impressions": d["videoThumbnailImpressions"],
                                             "ctr": d["videoThumbnailImpressionsClickRate"]})
            channels[ch]["ctr"] = "取得"
        except HttpError as e:
            msg = ""
            try:
                msg = json.loads(e.content.decode())["error"]["message"][:200]
            except Exception:
                pass
            channels[ch]["ctr"] = f"取れない（HTTP {e.resp.status}）{msg}"
        d28 = (today - datetime.timedelta(days=28)).isoformat()
        r = ya.reports().query(ids="channel==MINE", startDate=d28, endDate=today.isoformat(), dimensions="insightTrafficSourceType",
                               metrics="views,estimatedMinutesWatched", sort="-views").execute()
        channels[ch]["traffic_28d"] = [{"source": a, "views": b, "minutes": c} for a, b, c in r.get("rows", [])]
        r = ya.reports().query(ids="channel==MINE", startDate=d28, endDate=today.isoformat(),
                               metrics="views,subscribersGained,subscribersLost,averageViewPercentage").execute()
        if r.get("rows"):
            channels[ch]["last_28d"] = dict(zip([c["name"] for c in r["columnHeaders"]], r["rows"][0]))
        channels[ch]["analytics"] = "取得"
    except HttpError as e:
        channels[ch]["analytics"] = f"権限なし（HTTP {e.resp.status}）。鍵に yt-analytics.readonly が要る"
    except Exception as e:
        channels[ch]["analytics"] = f"取れない（{e.__class__.__name__}）"

(OUT / "stats.json").write_text(json.dumps({"date": today.isoformat(), "channels": channels,
                                            "videos": sorted(posted.values(), key=lambda v: -v.get("views", 0))},
                                           ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
with (OUT / "history.jsonl").open("a", encoding="utf-8") as f:
    f.write(json.dumps({"date": today.isoformat(),
                        "subs": {c: channels[c]["subscribers"] for c in channels},
                        "v": {v["vid"]: [v.get("views", 0), v.get("avg_view_pct")] for v in posted.values()}}, ensure_ascii=False) + "\n")
for c, x in channels.items():
    print(f"{c}: {x['name']} 登録者 {x['subscribers']}、分析：{x.get('analytics')}、クリック率：{x.get('ctr', '-')}")
print(f"動画 {len(posted)} 本")
