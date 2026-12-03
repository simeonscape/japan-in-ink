"""Save the channel's views and likes: python scripts/stats.py

Run by the "Channel stats" workflow (.github/workflows/stats.yml) every 2 hours.
It only reads from YouTube (3 quota units a run) with the same secrets as the
uploader (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN), so no new keys.

stats.json        the latest numbers: channel totals plus views, likes and
                  comments for every Short, newest first, each matched to its
                  episodes/<slot> folder through upload.json.
stats_history.json one snapshot per UTC day (the day's last run wins), so the
                  daily, weekly and monthly summaries can compare days:
                  days[date].per_video[id] = [views, likes, comments].

Both files hold only numbers that are already public on YouTube.
"""
import glob
import json
import os
from datetime import datetime, timezone

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS = os.path.join(ROOT, "stats.json")
HISTORY = os.path.join(ROOT, "stats_history.json")


def client():
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
                        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def episodes_by_video():
    """video id -> (episode folder name, title) from episodes/*/upload.json."""
    out = {}
    for up in glob.glob(os.path.join(ROOT, "episodes", "*", "upload.json")):
        d = os.path.dirname(up)
        try:
            vid = json.load(open(up))["id"]
            title = json.load(open(os.path.join(d, "episode.json"))).get("title", "")
        except (OSError, KeyError, ValueError):
            continue
        out[vid] = (os.path.basename(d), title)
    return out


def upload_ids(yt, playlist):
    ids, token = [], None
    while True:
        resp = yt.playlistItems().list(part="contentDetails", playlistId=playlist,
                                       maxResults=50, pageToken=token).execute()
        ids += [i["contentDetails"]["videoId"] for i in resp["items"]]
        token = resp.get("nextPageToken")
        if not token:
            return ids


def main():
    yt = client()
    ch = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()["items"][0]
    st = ch["statistics"]
    ids = upload_ids(yt, ch["contentDetails"]["relatedPlaylists"]["uploads"])
    eps = episodes_by_video()

    videos = []
    for start in range(0, len(ids), 50):
        resp = yt.videos().list(part="snippet,statistics,status", id=",".join(ids[start:start + 50])).execute()
        for v in resp["items"]:
            s = v.get("statistics", {})
            slot, _ = eps.get(v["id"], (None, None))
            videos.append({
                "id": v["id"],
                "title": v["snippet"]["title"],
                "published": v["snippet"]["publishedAt"],
                "episode": slot,
                "url": f"https://youtube.com/shorts/{v['id']}",
                "privacy": v["status"]["privacyStatus"],
                "views": int(s.get("viewCount", 0)),
                "likes": int(s.get("likeCount", 0)),
                "comments": int(s.get("commentCount", 0)),
            })
    videos.sort(key=lambda v: v["published"], reverse=True)

    now = datetime.now(timezone.utc)
    # YouTube's channel-wide view counter lags days behind, so also add up the Shorts.
    per_short = sum(v["views"] for v in videos)
    data = {
        "updated": now.isoformat(timespec="seconds"),
        "channel": {
            "id": ch["id"],
            "title": ch["snippet"]["title"],
            "url": f"https://www.youtube.com/channel/{ch['id']}",
            "subscribers": int(st.get("subscriberCount", 0)),
            "views": max(per_short, int(st.get("viewCount", 0))),
            "views_youtube_counter": int(st.get("viewCount", 0)),
            "likes": sum(v["likes"] for v in videos),
            "videos": len(videos),
        },
        "videos": videos,
    }
    with open(STATS, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    history = json.load(open(HISTORY)) if os.path.exists(HISTORY) else {"days": {}}
    history["days"][now.date().isoformat()] = {
        "at": data["updated"],
        "subscribers": data["channel"]["subscribers"],
        "views": data["channel"]["views"],
        "likes": data["channel"]["likes"],
        "per_video": {v["id"]: [v["views"], v["likes"], v["comments"]] for v in videos},
    }
    with open(HISTORY, "w") as f:
        json.dump(history, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        f.write("\n")

    c = data["channel"]
    print(f"{c['title']}: {c['subscribers']} subscribers, {c['views']} views, {c['likes']} likes, {c['videos']} Shorts")
    for v in videos[:10]:
        print(f"  {v['episode'] or '-':16} {v['views']:>7} views {v['likes']:>5} likes  {v['title']}")


if __name__ == "__main__":
    main()
