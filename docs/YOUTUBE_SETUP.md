# Connect the daily automation to YouTube, step by step

About 30 minutes of clicking, done once. You need: the Stick Through Time channel, a computer with Python, this repo on GitHub.

## Before you start: one Google project or two?

YouTube gives each Google Cloud project 10,000 API units a day. One upload costs 1,600.

- **If your clipper's Google project is already audited** (its uploads go public), reuse it: skip to step 5 and only make a new sign-in for the new channel. The clipper uses about 8,250 units a day, so 8,250 + 1,600 = 9,850 still fits, but only just. One retry or extra comment and a run fails.
- **Otherwise make a new project** (steps 1 to 9). It keeps the two channels' quotas apart, so one channel can never block the other.

## 1. Create the Google Cloud project

1. Go to https://console.cloud.google.com/ and sign in with the Google account that owns the Stick Through Time channel.
2. Click the project picker at the top, then **New project**. Name it `stick-through-time`. Click **Create**, then select it.

## 2. Turn on the YouTube API

1. Open **APIs & Services → Library**.
2. Search for **YouTube Data API v3**, open it, click **Enable**.

## 3. Set up the consent screen

1. Open **APIs & Services → OAuth consent screen** (on newer consoles: **Google Auth Platform → Branding**). Click **Get started**.
2. App name `Stick Through Time Uploader`, your email as support and developer contact. Audience: **External**. Finish.
3. Under **Audience → Test users**, add your own Google account.
4. Under **Data access → Add or remove scopes**, add `.../auth/youtube.upload` and `.../auth/youtube.readonly`. Save.

## 4. Publish the app (so the sign-in doesn't expire)

While the app is in **Testing**, Google kills the refresh token after 7 days and the daily run starts failing. Under **Audience**, click **Publish app → Confirm**. You don't need Google's app verification for your own channel: when you sign in, you'll see "Google hasn't verified this app". Click **Advanced → Go to Stick Through Time Uploader (unsafe)**. It's your own app, so that's fine.

## 5. Create the OAuth client

1. **APIs & Services → Credentials → Create credentials → OAuth client ID** (or **Google Auth Platform → Clients → Create client**).
2. Application type: **Desktop app**. Name: `daily-uploader`. Create.
3. Click **Download JSON**. Save it as `client_secret.json` on your computer. Never commit it.

## 6. Sign in once and get the refresh token

On your computer, in a copy of this repo:

```bash
pip install google-auth-oauthlib
python scripts/setup_youtube.py path/to/client_secret.json
```

A browser opens. Pick your Google account, then **pick the Stick Through Time channel** (if your account has several channels, YouTube asks which one; picking the wrong one uploads to the wrong channel). Allow access. The terminal prints three lines: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

## 7. Add the secrets to GitHub

In the repo on GitHub: **Settings → Secrets and variables → Actions → New repository secret**. Add:

| Secret | Where it comes from |
| --- | --- |
| `YT_CLIENT_ID` | step 6 |
| `YT_CLIENT_SECRET` | step 6 |
| `YT_REFRESH_TOKEN` | step 6 |
| `ELEVENLABS_API_KEY` | elevenlabs.io → your profile → API keys (Creator plan or higher for about 30 videos a month) |
| `ELEVENLABS_VOICE_ID` | ElevenLabs → Voices → your narrator → copy the voice ID |
| `CLAUDE_CODE_OAUTH_TOKEN` | run `claude setup-token` on your computer (uses your Claude subscription) |
| `NTFY_TOPIC` (optional) | any hard-to-guess name, e.g. `stick-through-time-8f3k2`; install the ntfy app and subscribe to it to get a phone notification after every run |

## 8. Test it

1. GitHub → **Actions → Daily Short → Run workflow**. Leave **dry run** ticked. It writes, voices and renders a video without uploading. Download it from the run's **Artifacts** and watch it.
2. Run it again with dry run unticked and privacy `unlisted`. Check that the Short shows up on the right channel in YouTube Studio.
3. From then on the schedule in `.github/workflows/daily.yml` (`cron: "0 15 * * *"`, which is UTC) posts one public Short a day by itself. Change the time there.

## 9. Get the audit so uploads can be public

Google keeps every video uploaded by an unaudited API project **private**, whatever privacy you ask for. The upload script warns you when that happens. To lift it:

1. Fill in the **YouTube API Services Audit and Quota Extension Form**: https://support.google.com/youtube/contact/yt_api_form
2. Say it's an internal tool that uploads your own channel's original animated videos, one a day, with no other users. Link the channel and this repo if it's public.
3. It usually takes a few days to a few weeks. Until then, the workflow still runs; publish the private videos from YouTube Studio by hand (one tap each), or run with privacy `private` and schedule them in Studio.

## If something breaks

- `invalid_grant`: the refresh token died (app still in Testing, password changed, or access removed). Redo step 4, then step 6, and update `YT_REFRESH_TOKEN`.
- `quotaExceeded`: the project used its 10,000 units today. Wait until midnight Pacific time, or move to a separate project.
- `uploadLimitExceeded`: the channel hit YouTube's own daily upload cap; verify the channel by phone at https://www.youtube.com/verify.
- Video uploaded to the wrong channel: redo step 6 and pick the right channel.
