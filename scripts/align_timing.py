"""Estimate sentence start times from a pipe-delimited script and FFmpeg silence detection.
Usage: python3 align_timing.py voiceover.mp3 script_sentences.txt
(where script_sentences.txt has one sentence per line)"""
import re, subprocess, json, sys

if len(sys.argv) < 3:
    print("Usage: python3 align_timing.py <voiceover.mp3> <sentences.txt>")
    sys.exit(1)

vo_path = sys.argv[1]
with open(sys.argv[2], "r", encoding="utf-8") as f:
    sentences = [line.strip() for line in f if line.strip()]

dur = float(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", vo_path
]).decode().strip())

stderr = subprocess.run([
    "ffmpeg", "-i", vo_path, "-af", "silencedetect=n=-35dB:d=0.18", "-f", "null", "-"
], capture_output=True, text=True).stderr

starts_sil = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", stderr)]
ends_sil = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", stderr)]
silences = list(zip(starts_sil, ends_sil))

speech = []
cursor = 0.0
for a, b in silences:
    if a > cursor:
        speech.append((cursor, a))
    cursor = b
if dur > cursor:
    speech.append((cursor, dur))
total_speech = sum(b - a for a, b in speech)

def syllables(word):
    return max(1, len(re.findall(r"[aeiouy]+", word.lower()))) + (3 if re.search(r"\d", word) else 0)

weights = [sum(syllables(w) for w in s.split()) for s in sentences]
total_weight = sum(weights)

def map_frac(frac):
    x = frac * total_speech
    for a, b in speech:
        if x <= b - a:
            return a + x
        x -= (b - a)
    return dur

cum = 0
aligned = []
for idx, w in enumerate(weights):
    t_est = map_frac(cum / total_weight)
    nearest = min(ends_sil + [0.0], key=lambda e: abs(e - t_est))
    snapped = round(nearest if abs(nearest - t_est) < 1.5 else t_est, 2)
    aligned.append({"index": idx, "start_s": snapped, "est_s": round(t_est, 2), "text": sentences[idx]})
    cum += w

print(json.dumps({"duration_s": round(dur, 3), "beats": aligned}, indent=2))
