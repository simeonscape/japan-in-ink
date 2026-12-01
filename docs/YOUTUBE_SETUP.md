# Connect the daily automation to YouTube, step by step

About 30 to 40 minutes of clicking, done once, all in your browser. No terminal, no Python on your computer.

How the daily run works once this is done:

1. A **daily Claude task in your Claude project** (uses your Claude plan, no token needed) picks a fresh topic, writes the episode and pushes it to this repo.
2. That push starts the **Publish Short** GitHub workflow: free voice (Kokoro), render, YouTube upload, phone notification.

## Before you start: one Google project or two?

YouTube gives each Google Cloud project 10,000 API units a day. One upload costs 1,600.

- **If your clipper's Google project is already audited** (its uploads go public), you can reuse it: skip to step 5 and only make a new sign-in for the new channel. The clipper uses about 8,250 units a day, so 8,250 + 1,600 = 9,850 still fits, but only just.
- **Otherwise make a new project** (steps 1 to 9). It keeps the two channels' quotas apart.

## 1. Create the Google Cloud project

1. Go to https://console.cloud.google.com/ and sign in with the Google account that owns the Japan in Ink channel.
2. Project picker at the top → **New project** → name it `japan-in-ink` → **Create**, then select it.

## 2. Turn on the YouTube API

**APIs & Services → Library** → search **YouTube Data API v3** → **Enable**.

## 3. Fill in the branding page

Open **Google Auth Platform → Branding** (older consoles: **APIs & Services → OAuth consent screen**). If it asks, click **Get started**, choose audience **External**, and finish the short wizard. Then fill the Branding page with exactly these values:

| Field | What to enter |
| --- | --- |
| App name | `Japan in Ink Uploader` |
| User support email | your Gmail address |
| App logo | **leave empty**. Uploading a logo makes Google require a full brand review before the app can be used. Without one, nothing is blocked. |
| Application home page | `https://github.com/simeonscape/japan-in-ink` |
| Application privacy policy link | `https://github.com/simeonscape/japan-in-ink/blob/main/docs/PRIVACY.md` |
| Application terms of service link | `https://github.com/simeonscape/japan-in-ink/blob/main/docs/TERMS.md` |
| Authorized domains | `github.com` (if Google refuses it, remove it and clear the three links above; they are optional for an unverified app) |
| Developer contact email | your Gmail address |

Click **Save**.

## 4. Add the scopes and publish the app

1. **Data access → Add or remove scopes** → tick `.../auth/youtube.upload`, `.../auth/youtube.readonly` and `.../auth/youtube.force-ssl` (needed to post the first comment) (search "youtube" in the filter) → **Update** → **Save**.
2. **Audience** → under Test users, **Add users** → your own Gmail. (This is a backup: it lets you finish everything even if publishing waits.)
3. **Audience → Publish app → Confirm.** Google will say the app "needs verification". You do **not** have to verify it: an unverified app in production works for up to 100 users, and you are the only one. It just shows a warning screen when you sign in.

Why publish: while the app is in **Testing**, Google cancels the sign-in after 7 days and the daily upload starts failing.

If the Publish button is still greyed out or asks for more, keep the app in Testing for now. Everything below still works; you'd just repeat step 6 once a week (2 minutes) until you can publish.

## 5. Create the OAuth client (web type, for the browser sign-in)

1. **Google Auth Platform → Clients → Create client** (older: **Credentials → Create credentials → OAuth client ID**).
2. Application type: **Web application**. Name: `daily-uploader`.
3. Under **Authorized redirect URIs**, add exactly: `https://developers.google.com/oauthplayground`
4. **Create**. Copy the **Client ID** and **Client secret** into a note for the next step.

## 6. Get the refresh token in your browser (OAuth Playground)

1. Open https://developers.google.com/oauthplayground
2. Click the **gear icon** (top right). Tick **Use your own OAuth credentials**. Paste your Client ID and Client secret. Leave "Access type: Offline". Close the box.
3. In the left box **"Input your own scopes"** paste:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/youtube.force-ssl`
   and click **Authorize APIs**.
4. Pick your Google account, then **pick the Japan in Ink channel** (not your personal one). On "Google hasn't verified this app", click **Advanced → Go to Japan in Ink Uploader (unsafe)**. It's your own app. Allow both permissions.
5. Back in the Playground, click **Exchange authorization code for tokens**. Copy the **Refresh token** (starts with `1//`).

## 7. Add the secrets to GitHub (all in the browser)

Repo on GitHub → **Settings → Secrets and variables → Actions → New repository secret**:

| Secret | Value |
| --- | --- |
| `YT_CLIENT_ID` | Client ID from step 5 |
| `YT_CLIENT_SECRET` | Client secret from step 5 |
| `YT_REFRESH_TOKEN` | Refresh token from step 6 |
| `NTFY_TOPIC` (optional) | any hard-to-guess name, e.g. `japan-in-ink-8f3k2`. Install the free **ntfy** app on your phone and subscribe to the same name to get a notification after every upload or failure |

No Claude secret and no voice key are needed: the daily writing runs as a Claude task in your project, and the narration uses **Kokoro**, a free open-source voice that runs on GitHub's machine (backup: Edge TTS, also free). To change the voice, edit `voice_name` in `channel.yaml` on GitHub (Kokoro voices: `am_puck`, `am_fenrir`, `am_michael`, `af_heart`, `bm_george`). Paid ElevenLabs still works if you ever want it: set `voice_provider: "elevenlabs"` and add `ELEVENLABS_API_KEY` + `ELEVENLABS_VOICE_ID` secrets.

## 8. Test it

1. GitHub → **Actions → Publish Short → Run workflow**. Episode: `episodes/sample`. Keep **dry run** ticked. About 20 to 30 minutes later, open the run, scroll to **Artifacts**, download the video and watch it.
2. Run it again with dry run **unticked** and privacy `unlisted`. Check that the Short appears on the right channel in YouTube Studio. (The sample can only be uploaded once; delete it from YouTube afterwards if you like.)
3. Tell Claude in the project that the test worked. Claude starts the daily task (it writes and pushes a new episode every day; the push makes GitHub publish it).

## 9. Get the audit so uploads can be public

Google keeps every video uploaded by an unaudited API project **private**, whatever privacy you ask for. The upload log warns you when that happens.

1. Fill in the **YouTube API Services Audit and Quota Extension Form**: https://support.google.com/youtube/contact/yt_api_form
2. Describe it as an internal tool that uploads your own channel's original animated videos, one a day, with no other users. Link the channel and https://github.com/simeonscape/japan-in-ink.
3. It usually takes a few days to a few weeks. Until then the videos still upload as private: open YouTube Studio and switch each to Public (one tap), or schedule them there.

## If something breaks

- `invalid_grant`: the refresh token died (app still in Testing after 7 days, password changed, or access removed). Redo step 6 and update `YT_REFRESH_TOKEN`.
- `redirect_uri_mismatch` in the Playground: the redirect URI in step 5 is missing or has a typo (no slash at the end).
- `quotaExceeded`: the project used its 10,000 units today. It resets at midnight Pacific time.
- `uploadLimitExceeded`: verify the channel by phone at https://www.youtube.com/verify.
- Video on the wrong channel: redo step 6 and pick the right channel.

## Optional: run everything from GitHub instead of a Claude task

`.github/workflows/write-with-token.yml` can write episodes inside GitHub Actions instead. It needs a `CLAUDE_CODE_OAUTH_TOKEN` secret, which can only be made with `claude setup-token` in a terminal, so it is off by default.
