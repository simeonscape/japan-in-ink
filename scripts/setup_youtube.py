"""One-time, on your own computer: sign in to the Stick Through Time channel and print the 3 values for GitHub secrets.
  pip install google-auth-oauthlib
  python scripts/setup_youtube.py path/to/client_secret.json
A browser opens: pick the Google account, then the Stick Through Time channel (not your personal one)."""
import json, sys
from google_auth_oauthlib.flow import InstalledAppFlow
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]
path = sys.argv[1] if len(sys.argv) > 1 else "client_secret.json"
flow = InstalledAppFlow.from_client_secrets_file(path, SCOPES)
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
info = json.load(open(path))["installed"]
print("\nAdd these three as GitHub repository secrets:\n")
print("YT_CLIENT_ID     =", info["client_id"])
print("YT_CLIENT_SECRET =", info["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
