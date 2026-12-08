#!/usr/bin/env python3
"""YouTube の数字を集めて data/youtube/ に書く。GitHub Actions の yt-stats（毎日）から呼ばれる。

書くもの：
  data/youtube/stats.json     動画ごとの今の数字（再生数、高評価、コメント。鍵に分析の権限があれば、
                              視聴維持率、平均視聴時間、登録者の増減、視聴維持の曲線の要所も）、返信していないコメントの件数、
                              チャンネルごとの流入元と検索の言葉（直近28日）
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
    # 返信していないコメント（直近30日）。本文と書いた人は記録しない（公開リポジトリのため）。動画ごとの件数だけ
    try:
        since = (today - datetime.timedelta(days=30)).isoformat()
        unanswered = {}
        r = yt.commentThreads().list(part="snippet,replies", allThreadsRelatedToChannelId=chinfo["id"], maxResults=100,
                                     order="time").execute()
        for t in r.get("items", []):
            sn = t["snippet"]
            top = sn["topLevelComment"]["snippet"]
            if top.get("publishedAt", "")[:10] < since or top.get("authorChannelId", {}).get("value") == chinfo["id"]:
                continue
            replies = (t.get("replies") or {}).get("comments", [])
            if any(c["snippet"].get("authorChannelId", {}).get("value") == chinfo["id"] for c in replies):
                continue
            unanswered[sn.get("videoId", "")] = unanswered.get(sn.get("videoId", ""), 0) + 1
        for v in vids:
            v["unanswered_comments"] = unanswered.get(v["id"], 0)
        channels[ch]["unanswered_comments"] = sum(unanswered.values())
    except HttpError as e:
        # コメントの一覧には youtube.force-ssl の権限が要る。今の鍵に無ければ 403。そのときは videos[].comments（件数）で代える
        channels[ch]["unanswered_comments"] = f"取れない（HTTP {e.resp.status}）。videos[].comments の件数で代える"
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
        # サムネイルの表示回数とクリック率は、Analytics API の報告に無い（YouTube Studio でだけ見られる）
        channels[ch]["ctr"] = "API に無い（Studio で見る）"
        d28 = (today - datetime.timedelta(days=28)).isoformat()
        r = ya.reports().query(ids="channel==MINE", startDate=d28, endDate=today.isoformat(), dimensions="insightTrafficSourceType",
                               metrics="views,estimatedMinutesWatched", sort="-views").execute()
        channels[ch]["traffic_28d"] = [{"source": a, "views": b, "minutes": c} for a, b, c in r.get("rows", [])]
        r = ya.reports().query(ids="channel==MINE", startDate=d28, endDate=today.isoformat(),
                               metrics="views,subscribersGained,subscribersLost,averageViewPercentage").execute()
        if r.get("rows"):
            channels[ch]["last_28d"] = dict(zip([c["name"] for c in r["columnHeaders"]], r["rows"][0]))
        # 検索で見つけてもらった言葉（直近28日、上位25）。題名の言葉選びに使う
        try:
            r = ya.reports().query(ids="channel==MINE", startDate=d28, endDate=today.isoformat(),
                                   dimensions="insightTrafficSourceDetail", metrics="views",
                                   filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults=25).execute()
            channels[ch]["search_terms_28d"] = [{"term": a, "views": b} for a, b in r.get("rows", [])]
        except HttpError as e:
            channels[ch]["search_terms_28d"] = f"取れない（HTTP {e.resp.status}）"
        # 視聴維持の曲線（再生20回以上の動画）。冒頭（5%）・前半（25%）・中ほど（50%）・終わり（95%）で、
        # 見ている人の割合（audienceWatchRatio）と、同じ長さの動画との比べ（relativeRetentionPerformance、0.5 が平均）
        for v in vids:
            if v.get("views", 0) < 20:
                continue
            try:
                r = ya.reports().query(ids="channel==MINE", startDate=start, endDate=today.isoformat(),
                                       dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio,relativeRetentionPerformance",
                                       filters="video==" + v["id"]).execute()
                rows = r.get("rows", [])
                pts = {}
                for want in (0.05, 0.25, 0.5, 0.95):
                    if rows:
                        row = min(rows, key=lambda x: abs(x[0] - want))
                        pts[str(want)] = [round(row[1], 3), round(row[2], 3)]
                v["retention"] = pts
            except HttpError:
                pass
        channels[ch]["analytics"] = "取得"
    except HttpError as e:
        msg = ""
        try:
            msg = json.loads(e.content.decode())["error"]["message"][:200]
        except Exception:
            pass
        channels[ch]["analytics"] = f"取れない（HTTP {e.resp.status}）{msg}"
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
