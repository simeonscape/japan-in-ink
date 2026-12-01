"""Upload episodes/<date>/out/episode.mp4 to YouTube. python scripts/upload.py episodes/<date> [--privacy public|unlisted|private]
Needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Costs 1,600 of the 10,000 daily quota units."""
import argparse, json, os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
ap = argparse.ArgumentParser(); ap.add_argument("dir"); ap.add_argument("--privacy", default=os.environ.get("YT_PRIVACY", "public")); a = ap.parse_args()
ep = json.load(open(os.path.join(a.dir, "episode.json")))
video = os.path.join(a.dir, "out", "episode.mp4")
if not os.path.exists(video): sys.exit(f"missing {video}")
creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
                    client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
tags = [h.lstrip("#") for h in ep.get("hashtags", ["#shorts"])]
desc = ep.get("description", "").strip()
if "#shorts" not in desc.lower(): desc += "\n\n#shorts"
body = {"snippet": {"title": ep["title"][:100], "description": desc, "tags": tags, "categoryId": "27"},  # 27 = Education
        "status": {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False}}
req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(video, mimetype="video/mp4", resumable=True))
resp = None
while resp is None:
    _, resp = req.next_chunk()
vid = resp["id"]; status = resp.get("status", {}).get("privacyStatus")
url = f"https://youtube.com/shorts/{vid}"
print(url, status)
if a.privacy == "public" and status != "public":
    print("WARNING: YouTube kept the upload", status, "- the Google Cloud project is not audited yet (see docs/YOUTUBE_SETUP.md step 9).")
comment = (ep.get("first_comment") or "").strip(); commented = False
if comment:  # needs the youtube.force-ssl scope on the refresh token; a failure here never fails the upload
    try:
        yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": comment}}}}).execute()
        commented = True; print("first comment posted")
    except Exception as e:
        print("WARNING: first comment not posted:", str(e)[:300])
with open(os.path.join(a.dir, "upload.json"), "w") as f: json.dump({"id": vid, "url": url, "privacy": status, "first_comment": commented}, f)
gh = os.environ.get("GITHUB_OUTPUT")
if gh:
    with open(gh, "a") as f: f.write(f"url={url}\nprivacy={status}\n")
