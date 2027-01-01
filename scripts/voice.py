"""Narrate an episode for free and save word timings: python scripts/voice.py episodes/<date> [--provider kokoro|edge|elevenlabs]
Writes voice.mp3 + words.json ([{word, start, end}] in seconds), which the renderer uses for captions and shot timing.

Providers (set voice_provider / voice_name in channel.yaml):
  gemini  Free tier, needs GEMINI_API_KEY (aistudio.google.com/apikey, no card). Expressive, real pauses; style set by voice_style.
          Word timings come from faster-whisper run on the audio (pip install faster-whisper). Voices: Puck, Fenrir, Zephyr, Charon ...
  kokoro  Free, unlimited, no account, no key. Open-source model (Apache 2.0) that runs on the GitHub runner's CPU.
          pip install "kokoro>=0.9.4" soundfile  (+ apt install espeak-ng). Voices: am_puck, am_fenrir, am_michael, af_heart, bm_george ...
  edge    Free, no key. Uses Microsoft Edge's online read-aloud voices through the edge-tts package (unofficial, can change).
          pip install edge-tts. Voices: en-US-AndrewMultilingualNeural, en-US-BrianMultilingualNeural, en-US-GuyNeural ...
  elevenlabs  Paid. Needs ELEVENLABS_API_KEY (runs scripts/voice.mjs).
"""
import argparse, asyncio, json, os, re, subprocess, sys, wave

def channel_setting(key, default):
    try:
        for line in open("channel.yaml"):
            m = re.match(rf'^{key}:\s*"?([^"#\n]*)"?', line)
            if m and m.group(1).strip():
                return m.group(1).strip()
    except FileNotFoundError:
        pass
    return default

def clean(w):
    return re.sub(r"[^\w']", "", w.lower())

def align(script_words, timed, total=None):
    """Map the script's words (with punctuation, for captions) onto the timed tokens the voice really said.
    Words are matched by sequence alignment, so a split, missing or extra token never shifts the rest;
    words without a match are spread evenly between their matched neighbours."""
    import difflib
    a = [clean(w) for w in script_words]; b = [clean(t["word"]) for t in timed]
    at = [None] * len(a)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            at[blk.a + k] = (timed[blk.b + k]["start"], timed[blk.b + k]["end"])
    end_all = max([t["end"] for t in timed] + [total or 0])
    out, i = [], 0
    while i < len(a):
        if at[i]:
            out.append({"word": script_words[i], "start": at[i][0], "end": at[i][1]}); i += 1; continue
        j = i
        while j < len(a) and not at[j]: j += 1
        t0 = out[-1]["end"] if out else (timed[0]["start"] if timed else 0.0)
        t1 = at[j][0] if j < len(a) else max(end_all, t0 + 0.3 * (j - i))
        # weight by word length so long words get more time
        ws = [max(2, len(x)) for x in a[i:j]]; tot = sum(ws); t = t0
        for k, wt in enumerate(ws):
            d = (t1 - t0) * wt / tot
            out.append({"word": script_words[i + k], "start": t, "end": t + d * 0.9}); t += d
        i = j
    for x, y in zip(out, out[1:]):  # keep starts increasing
        if y["start"] <= x["start"]:
            y["start"] = x["start"] + 0.01
            y["end"] = max(y["end"], y["start"] + 0.1)
    return out

def voiced(mp3):
    """[(start, end)] of the stretches where somebody speaks."""
    r = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout or 0)
    out, t = [], 0.0
    for i, x in enumerate(st):
        if x > t + 0.05: out.append((t, x))
        t = en[i] if i < len(en) else dur
    if dur > t + 0.05: out.append((t, dur))
    return out

def unsqueeze(words, talk):
    """Whisper sometimes skips a sentence: its words then sit in a heap of a few hundredths of a second next to a long hole, and the captions
    and the shot cuts are wrong there. Find each heap, take in the words up to the hole, and lay them over the speech that is really there."""
    n = len(words); i = fixed = 0
    while i < n:
        j = i + 1
        while j < n and words[j]["start"] - words[j - 1]["start"] < 0.05: j += 1
        if j - i < 3: i += 1; continue
        hole = lambda k: words[k]["start"] - (words[k - 1]["end"] if k else 0.0)
        need = 0.03 * sum(len(w["word"]) for w in words[i:j]); a, b = i, j          # words a..b-1 are laid out again
        if (words[b]["start"] if b < n else words[-1]["end"]) - (words[a - 1]["end"] if a else 0) < need:
            L = next((k for k in range(i, max(-1, i - 6), -1) if hole(k) > need * .8), None); R = next((k for k in range(j + 1, min(n, j + 6)) if hole(k) > need * .8), None)
            if L is not None: a = L
            elif R is not None: b = R
            else: i = j + 1; continue
        t0 = words[a - 1]["end"] if a else 0.0; t1 = words[b]["start"] if b < n else (talk[-1][1] if talk else words[-1]["end"])
        sp = [(max(x, t0), min(y, t1)) for x, y in talk if min(y, t1) - max(x, t0) > 0.12] or [(t0, t1)]
        groups, g = [], []
        for k in range(a, b):
            g.append(k)
            if re.search(r"[.!?,;:]", words[k]["word"]) or k == b - 1: groups.append(g); g = []
        if len(groups) != len(sp): groups, sp = [list(range(a, b))], ([(sp[0][0], sp[-1][1])] if len(sp) > 1 and sp[-1][1] - sp[0][0] < 1.3 * sum(y - x for x, y in sp) else sp)
        for G, S in (zip(groups, sp) if len(groups) == len(sp) else [(groups[0], None)]):
            S = [S] if S else sp; tot = sum(y - x for x, y in S); ws = [max(2, len(clean(words[k]["word"]))) for k in G]; u = 0.0
            def at(v):
                for x, y in S:
                    if v <= y - x + 1e-9: return x + v
                    v -= y - x
                return S[-1][1]
            for k, wt in zip(G, ws): d = tot * wt / sum(ws); words[k].update(start=at(u + 1e-6), end=max(at(u + 1e-6) + .05, at(u + d * .95))); u += d
        fixed += b - a; i = b + 1
    if fixed: print(f"timing: {fixed} words the transcript had skipped were laid over the speech again")
    return words

def kokoro_tts(text, voice, speed, wav_path):
    import numpy as np, soundfile as sf
    from kokoro import KPipeline
    pipe = KPipeline(lang_code=voice[0] if voice[0] in "abefhijpz" else "a")
    audio, timed, offset = [], [], 0.0
    for r in pipe(text, voice=voice, speed=speed, split_pattern=r"(?<=[.!?])\s+"):
        a = r.audio.numpy() if hasattr(r.audio, "numpy") else np.asarray(r.audio)
        for tok in (r.tokens or []):
            if tok.start_ts is None or not clean(tok.text):
                continue
            timed.append({"word": tok.text, "start": offset + tok.start_ts, "end": offset + (tok.end_ts or tok.start_ts + 0.2)})
        audio.append(a); offset += len(a) / 24000
        gap = np.zeros(int(24000 * 0.16), dtype=a.dtype); audio.append(gap); offset += len(gap) / 24000
    sf.write(wav_path, np.concatenate(audio), 24000)
    return timed

def gemini_38(text, voice, style, wav_path, key):
    """The newer Gemini voices: a designed voice ("voice_...", made with scripts/voice_samples.py) or a prebuilt name. The style is a few words."""
    import base64, time, urllib.request
    body = {"contents": [{"role": "user", "parts": [{"text": text, "speech_metadata": {"style": style}}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voice}}}}
    for k, model in enumerate(["gemini-3.8-flash-tts", "gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.8-flash-lite-tts"]):
        if k: time.sleep(25)          # the free tier allows three requests a minute
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=json.dumps(body).encode(), headers={"content-type": "application/json", "x-goog-api-key": key}), timeout=300))
            raw = base64.b64decode(j["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]); open(wav_path + ".raw", "wb").write(raw)
            subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", *([] if raw[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]), "-i", wav_path + ".raw", "-af", "silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-40dB:stop_silence=0.3",   # these voices act, with long pauses: none longer than 0.3 s
                                   "-ar", "24000", "-ac", "1", wav_path]); os.remove(wav_path + ".raw")
            print("gemini model:", model, voice); return whisper_words(wav_path)
        except Exception as e:
            b = getattr(e, "read", lambda: b"")().decode("utf8", "ignore")
            print("gemini", model, "failed:", b[:160] or e, "| limit:", ", ".join(x for t in re.findall(r'"quotaId": "([^"]+)"|"quotaValue": "(\d+)"|"retryDelay": "([^"]+)"', b) for x in t if x))
    raise RuntimeError("no Gemini 3.8 voice")

def gemini_tts(text, voice, style, wav_path):
    import base64, urllib.request
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    body = {"contents": [{"parts": [{"text": f"{style}\n\n{text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    err = None
    for model in [m for m in [os.environ.get("GEMINI_TTS_MODEL"), "gemini-2.5-flash-preview-tts", "gemini-2.5-flash-tts", "gemini-2.5-pro-preview-tts"] if m]:
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                     data=json.dumps(body).encode(), headers={"content-type": "application/json", "x-goog-api-key": key})
        try:
            j = json.load(urllib.request.urlopen(req, timeout=300))
            pcm = base64.b64decode(j["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            with wave.open(wav_path, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            print("gemini model:", model)
            break
        except Exception as e:
            err = e; print("gemini", model, "failed:", getattr(e, "read", lambda: b"")()[:300] or e)
    else:
        raise RuntimeError(f"Gemini TTS failed: {err}")
    return whisper_words(wav_path)  # outside the loop: a timing error must not burn more TTS quota

def whisper_words(path):
    from faster_whisper import WhisperModel
    m = WhisperModel(os.environ.get("WHISPER_MODEL", "small.en"), device="cpu", compute_type="int8")
    # decode with ffmpeg ourselves: newer PyAV releases break faster-whisper's own file decoding
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], check=True, capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, dtype=np.float32), word_timestamps=True, language="en", vad_filter=False,
                           condition_on_previous_text=False, initial_prompt=os.environ.get("WHISPER_PROMPT"))
    return [{"word": w.word.strip(), "start": w.start, "end": w.end} for seg in segs for w in (seg.words or [])]

def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower()); n = len(re.findall(r"[aeiouy]+", w))
    return max(1, n - (w.endswith("e") and not w.endswith("le") and n > 1))

def even_pace(mp3, words, top=6.0):
    """A designed voice sometimes rushes one sentence at 1.5 times the speed of the others (Sonny heard it, 2027-01-01).
    Measure every sentence in syllables a second and slow the rushed ones down to the rest; the words move with the sound."""
    sent = [[]]
    for w in words:
        sent[-1].append(w)
        if re.search(r"[.!?][\"'”’]*$", w["word"]): sent.append([])
    sent = [s for s in sent if s]; talk = voiced(mp3)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True, check=True).stdout)
    cut = [0.0] + [(a[-1]["end"] + b[0]["start"]) / 2 for a, b in zip(sent, sent[1:])] + [dur]; rate = []
    for s, t0, t1 in zip(sent, cut, cut[1:]):
        on = [(max(x, t0), min(y, t1)) for x, y in talk if min(y, t1) - max(x, t0) > 0.04]
        rate.append(sum(syllables(w["word"]) for w in s) / max(0.25, on[-1][1] - on[0][0] if on else t1 - t0))
    mid = sorted(rate)[len(rate) // 2]; lim = min(top, mid * 1.15)
    f = [max(0.72, lim / r) if r > lim * 1.03 else 1.0 for r in rate]
    if min(f) == 1.0: return words
    chain = ";".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS" + (f",atempo={k:.4f},apad,atrim=0:{(b - a) / k:.4f}" if k < 1 else "") + f"[s{i}]" for i, (a, b, k) in enumerate(zip(cut, cut[1:], f)))   # exact lengths, or the captions drift
    tmp = mp3 + ".even.mp3"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-filter_complex", chain + ";" + "".join(f"[s{i}]" for i in range(len(f))) + f"concat=n={len(f)}:v=0:a=1[o]", "-map", "[o]", "-b:a", "160k", tmp]); os.replace(tmp, mp3)
    t = 0.0
    for s, a, b, k in zip(sent, cut, cut[1:], f):
        for w in s: w["start"] = t + max(0.0, w["start"] - a) / k; w["end"] = t + max(0.0, min(b, w["end"]) - a) / k
        t += (b - a) / k
    print(f"even pace: slowed {sum(k < 1 for k in f)} of {len(f)} sentences (fastest was {max(rate):.1f} syllables a second, now at most {lim:.1f})")
    return words

async def edge_tts_run(text, voice, rate, mp3_path):
    import edge_tts
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    timed = []
    with open(mp3_path, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7
                timed.append({"word": ch["text"], "start": s, "end": s + ch["duration"] / 1e7})
    return timed

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("dir")
    ap.add_argument("--provider", default=os.environ.get("VOICE_PROVIDER") or channel_setting("voice_provider", "kokoro"))
    ap.add_argument("--voice", default=os.environ.get("VOICE_NAME") or channel_setting("voice_name", ""))
    a = ap.parse_args()
    ep = json.load(open(os.path.join(a.dir, "episode.json")))
    text = re.sub(r"\s+", " ", ep["voiceover"]).strip()
    spoken = text.replace("“", "").replace("”", "").replace('"', "")
    # names help Whisper spell (and so match) words like Hideyoshi
    os.environ.setdefault("WHISPER_PROMPT", " ".join(dict.fromkeys(re.findall(r"\b[A-Z][a-z]{3,}\b", spoken))))
    mp3 = os.path.join(a.dir, "voice.mp3")
    if a.provider == "elevenlabs":
        sys.exit(subprocess.call(["node", "scripts/voice.mjs", a.dir]))
    if a.provider == "gemini":
        wav = os.path.join(a.dir, "voice.wav")
        style = channel_setting("voice_style", "Read this like an energetic, playful YouTube Shorts storyteller: fast and bright, with short natural pauses at commas and full stops, a little smirk on the jokes, and light character voices for the quoted lines:")
        timed = None
        if (a.voice or "").startswith("voice_"):
            try: timed = gemini_38(spoken, a.voice, channel_setting("voice_mood", "gripping and lively, brisk pace"), wav, os.environ.get("GEMINI_API_KEY", ""))
            except Exception as e: print("the channel's new voice failed, using the old one:", e); a.voice = "Puck"
        timed = timed or gemini_tts(spoken, a.voice or "Puck", style, wav)
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ar", "44100", "-b:a", "160k", mp3]); os.remove(wav)
    elif a.provider == "edge":
        timed = asyncio.run(edge_tts_run(spoken, a.voice or "en-US-AndrewMultilingualNeural", "+12%", mp3))
    else:
        wav = os.path.join(a.dir, "voice.wav")
        timed = kokoro_tts(spoken, a.voice or "am_puck", 1.12, wav)
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ar", "44100", "-b:a", "160k", mp3]); os.remove(wav)
    if len(timed) < 20:
        sys.exit(f"{a.provider} returned only {len(timed)} word timings")
    dur0 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout or 0)
    words = unsqueeze(align(text.split(), timed, dur0 - 0.15), voiced(mp3))
    matched = sum(1 for w in words if any(abs(w["start"] - t["start"]) < 1e-6 for t in timed))
    print(f"timing: {matched}/{len(words)} script words matched to the voice")
    # nudge toward the channel pace (target_wpm), but only a little: big speed-ups sound rushed and robotic
    wpm = len(words) / words[-1]["end"] * 60; target = float(channel_setting("target_wpm", "185"))
    designed = a.provider == "gemini" and (a.voice or "").startswith("voice_")   # one even speed for the whole story (even_pace)
    if abs(wpm - target) > 8:
        f = max(0.92, min(1.12, target / wpm)); tmp = mp3 + ".tmp.mp3"
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-filter:a", f"atempo={f:.4f}", "-b:a", "160k", tmp]); os.replace(tmp, mp3)
        for w in words: w["start"] /= f; w["end"] /= f
        print(f"tempo x{f:.2f} ({wpm:.0f} -> {target:.0f} wpm)")
    if designed: words = even_pace(mp3, words)
    json.dump(words, open(os.path.join(a.dir, "words.json"), "w"), indent=1)
    dur = words[-1]["end"]
    print(f"{a.provider}: voice.mp3 + words.json, {len(words)} words, {dur:.1f} s, {len(words) / dur * 60:.0f} wpm")
    if not 50 <= dur <= 68:
        print("WARNING: length is outside 55-65 s; adjust the speed or the script")

if __name__ == "__main__":
    main()
