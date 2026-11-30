#!/usr/bin/env bash
# Study reference Shorts the way the original study was done.
# Usage: bash study_videos.sh <folder-of-mp4s> <out-dir>
# Needs ffmpeg; OCR needs: pip install rapidocr-onnxruntime
set -euo pipefail
IN="$1"; OUT="$2"; mkdir -p "$OUT"/{sheets,stats,cuts,ocrframes,ocr}
for f in "$IN"/*.mp4; do
  n=$(basename "$f" .mp4)
  echo "== $n"
  ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$f"
  ffmpeg -hide_banner -loglevel error -y -i "$f" -vf "fps=1,scale=180:320,tile=10x7" -frames:v 1 "$OUT/sheets/$n.jpg"
  ffmpeg -hide_banner -loglevel error -i "$f" -vf "scale=360:640,signalstats,metadata=print:file=$OUT/stats/$n.txt" -an -f null -
  ffmpeg -hide_banner -i "$f" -vf "select='gt(scene,0.25)',showinfo" -an -f null - 2>&1 | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > "$OUT/cuts/$n.txt" || true
  ffmpeg -hide_banner -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|LRA:|Peak:)" || true
  mkdir -p "$OUT/ocrframes/$n"
  H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$f")
  W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$f")
  ffmpeg -hide_banner -loglevel error -y -i "$f" -vf "fps=10,crop=$W:$((H*16/100)):0:$((H*62/100))" "$OUT/ocrframes/$n/%04d.png"
done
python3 - "$OUT" <<'PY'
import sys, glob, os, re, json, statistics as st
out = sys.argv[1]
for p in sorted(glob.glob(out + "/stats/*.txt")):
    rows, cur = [], {}
    for line in open(p):
        if line.startswith("frame:"):
            if cur: rows.append(cur)
            cur = {}
        m = re.match(r"lavfi\.signalstats\.(\w+)=([\d.]+)", line)
        if m: cur[m.group(1)] = float(m.group(2))
    if cur: rows.append(cur)
    g = lambda k: [r[k] for r in rows if k in r]
    yd = g("YDIF")
    print(os.path.basename(p)[:-4], "frames", len(rows), "avg brightness %.0f" % st.mean(g("YAVG")),
          "dark/bright tenth %.0f/%.0f" % (st.mean(g("YLOW")), st.mean(g("YHIGH"))),
          "in motion %.0f%%" % (100 * sum(v >= 0.5 for v in yd) / len(yd)))
try:
    import cv2, numpy as np
    from rapidocr_onnxruntime import RapidOCR
    e = RapidOCR()
    for d in sorted(glob.glob(out + "/ocrframes/*")):
        words, prev = [], None
        for p in sorted(glob.glob(d + "/*.png")):
            img = cv2.imread(p)
            m = 255 - (img.min(axis=2) > 225).astype(np.uint8) * 255
            r, _ = e(cv2.cvtColor(m, cv2.COLOR_GRAY2BGR))
            t = " ".join(x[1] for x in r if float(x[2]) > 0.6) if r else ""
            if t and t != prev: words.append(t)
            prev = t or prev
        open(out + "/ocr/" + os.path.basename(d) + ".txt", "w").write(" ".join(words))
        print("captions read:", os.path.basename(d), len(words), "changes")
except ImportError:
    print("OCR skipped: pip install rapidocr-onnxruntime")
PY
echo "Done. Look at $OUT/sheets/*.jpg and clean the caption text in $OUT/ocr/ by hand."
