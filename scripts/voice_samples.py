"""Try new narrator voices: python scripts/voice_samples.py scripts/voice_samples.json OUTDIR   (needs GEMINI_API_KEY)
The json: {"text": "one or two lines", "voices": [{"key": "a_name", "design": "who is speaking" , "gender": "male", "lang": "en-US", "style": "how he says it"} or {"key", "prebuilt": "Puck", "style"}]}
A "design" makes a new voice from its description (Gemini voice design). Writes one short MP3 a voice, all equally loud, and voices.json with the ids."""
import base64, json, os, subprocess, sys, time, urllib.request
API = "https://generativelanguage.googleapis.com/v1beta/"; KEY = os.environ["GEMINI_API_KEY"]
MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
def post(path, body, tries=2):
    for k in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(API + path, data=json.dumps(body).encode(), headers={"content-type": "application/json", "x-goog-api-key": KEY}), timeout=180))
        except Exception as e:
            print("  ", path, "failed:", (getattr(e, "read", lambda: b"")()[:400] or repr(e))); time.sleep(25)
def save(b64, out):
    raw = base64.b64decode(b64); pcm = [] if raw[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]; open(out + ".raw", "wb").write(raw)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", *pcm, "-i", out + ".raw", "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-15:TP=-1.5:LRA=9,adelay=60:all=1,apad=pad_dur=0.2", "-ar", "44100", "-b:a", "160k", out + ".mp3"]); os.remove(out + ".raw")
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out + ".mp3"], capture_output=True, text=True).stdout.strip(); print("  wrote", out + ".mp3", d, "s")
if __name__ == "__main__":
    J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); got = []
    for v in J["voices"]:
        print(v["key"]); vid = v.get("prebuilt") or v.get("id")
        if not vid:
            r = post("voices", {"store": True, "voice": {"model": MODELS[0], "type": "prompted", "display_name": v["key"], "gender": v["gender"], "language_code": v.get("lang", "en-US"), "prompted": {"input": v["design"]}}})
            r = (r or {}).get("voice", r); vid = (r or {}).get("id")
            if not vid: print("   no voice:", str(r)[:300]); continue
            print("  ", vid)
        for m in MODELS:
            r = post(f"models/{m}:generateContent", {"contents": [{"role": "user", "parts": [{"text": v.get("text", J["text"]), "speech_metadata": {"style": v.get("style", "")}}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": vid}}}}, 1)
            try: save(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"], os.path.join(out, v["key"])); got.append(dict(v, id=vid, model=m)); break
            except (TypeError, KeyError, IndexError): print("   no sound from", m, str(r)[:200])
        time.sleep(21)      # the free tier allows three requests a minute
    json.dump(got, open(os.path.join(out, "voices.json"), "w"), indent=1); print(len(got), "of", len(J["voices"]), "voices")
