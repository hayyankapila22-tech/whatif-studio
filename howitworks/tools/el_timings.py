"""One ElevenLabs take -> lab-engine timings (hook-first format, 2026-12-02).
Run inside an episode folder that has script.py (SENTENCES) and vo_full.mp3 (ONE take of the whole script).
Writes vo_raw.wav (48 kHz mono, HEAD s of silence + the take + TAIL s) and timings.json
(same shape as tools/tts.py: duration + phrases[{words:[{w,kw,phrase,t0,t1}],t0,t1}]) from faster-whisper word times.
Prints the ASR so you can check it matches the script. Env: HIW_HEAD (0.12), HIW_TAIL (0.6)."""
import json, os, re, subprocess, sys, difflib
import numpy as np, soundfile as sf
sys.path.insert(0, os.getcwd())
from script import SENTENCES
from faster_whisper import WhisperModel

SR = 48000; HEAD = float(os.environ.get("HIW_HEAD", "0.12")); TAIL = float(os.environ.get("HIW_TAIL", "0.6"))
src = sys.argv[1] if len(sys.argv) > 1 else "vo_full.mp3"
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True, check=True).stdout, np.float32)
a16 = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                   capture_output=True, check=True).stdout, np.float32)
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(a16, language="en", word_timestamps=True)
asr = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
print("ASR:", " ".join(w for w, _, _ in asr))

# script words, with phrase ids (each "||" part of each sentence = one phrase) and keyword flags
words = []; ph = 0
for s in SENTENCES:
    parts = [p.strip() for p in s["cap"].split("||")]
    for pi, p in enumerate(parts):
        inside = False
        for w in p.split():
            st = w.startswith("*"); en = w.rstrip(".,?!").endswith("*")
            words.append(dict(w=w.replace("*", ""), kw=st or inside or "*" in w, phrase=pi, g=ph))
            if st and not en: inside = True
            if en: inside = False
        ph += 1
norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
A = [norm(w["w"]) for w in words]; Bn = [norm(w) for w, _, _ in asr]
t0 = [None] * len(words); t1 = [None] * len(words)
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, Bn, autojunk=False).get_opcodes():
    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
        for k in range(i2 - i1): t0[i1 + k], t1[i1 + k] = asr[j1 + k][1], asr[j1 + k][2]
    elif tag == "replace":   # e.g. "20" vs "twenty": spread the span evenly
        s0, s1 = asr[j1][1], asr[j2 - 1][2]
        for k in range(i2 - i1):
            t0[i1 + k] = s0 + (s1 - s0) * k / (i2 - i1); t1[i1 + k] = s0 + (s1 - s0) * (k + 1) / (i2 - i1)
miss = [i for i in range(len(words)) if t0[i] is None]
for i in miss:               # words the ASR dropped: interpolate between neighbours
    p = max([j for j in range(i) if t0[j] is not None], default=None); n = min([j for j in range(i + 1, len(words)) if t0[j] is not None], default=None)
    a0 = t1[p] if p is not None else 0.0; b0 = t0[n] if n is not None else a0 + 0.3
    t0[i], t1[i] = a0, b0
mism = sum(1 for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, Bn, autojunk=False).get_opcodes() if tag != "equal")
print(f"script words {len(words)}  asr words {len(asr)}  mismatched spans {mism}  interpolated {len(miss)}")

start = max(0.0, t0[0] - 0.05); shift = HEAD - start
y = np.concatenate([np.zeros(int(HEAD * SR), np.float32), a[int(start * SR):], np.zeros(int(TAIL * SR), np.float32)])
sf.write("vo_raw.wav", y, SR)
phrases = []
for g in range(ph):
    ws = [dict(w=w["w"], kw=w["kw"], phrase=w["phrase"], t0=round(t0[i] + shift, 3), t1=round(t1[i] + shift, 3))
          for i, w in enumerate(words) if w["g"] == g]
    phrases.append(dict(words=ws, t0=ws[0]["t0"], t1=ws[-1]["t1"]))
json.dump(dict(duration=len(y) / SR, phrases=phrases), open("timings.json", "w"), indent=1)
print("duration", round(len(y) / SR, 2), "phrases", len(phrases))
for p in phrases:
    print(f"{p['t0']:6.2f}-{p['t1']:6.2f}", " ".join(("*" if w["kw"] else "") + w["w"] for w in p["words"]))
