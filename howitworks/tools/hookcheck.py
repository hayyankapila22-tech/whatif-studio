"""Production-gate checks that can be measured from timings.json (hook-first format). Run inside an episode folder.
Exit code 1 if a hard check fails. Visual checks (mute test, hero size, empty frames) are done by looking at stills."""
import json, sys
T = json.load(open("timings.json")); P = T["phrases"]; D = T["duration"]
words = [w for p in P for w in p["words"]]
first = words[0]["t0"]; hook_end = P[0]["t1"]; n = len(words)
checks = [("first word by 0.3 s", first <= 0.3, f"{first:.2f} s"),
          ("hook line ends by 3.0 s", hook_end <= 3.0, f"{hook_end:.2f} s"),
          ("hook line 10 words or fewer", len(P[0]["words"]) <= 10, f"{len(P[0]['words'])} words"),
          ("length 25-33 s", 25 <= D <= 33, f"{D:.1f} s"),
          ("75-90 words", 75 <= n <= 90, f"{n} words")]
bad = 0
for name, ok, val in checks:
    print(("PASS " if ok else "FAIL ") + f"{name}: {val}"); bad += not ok
print("stills to look at: 0.0 1.0 2.0 and every 2 s ->", " ".join(f"{t:.1f}" for t in [0.0, 1.0, 2.0] + [x * 2.0 for x in range(2, int(D / 2) + 1)]))
sys.exit(1 if bad else 0)
