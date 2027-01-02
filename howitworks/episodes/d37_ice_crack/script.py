# D37 — Why ice cracks in your drink (slate row 1, Claude's suggestion).
# LOCKED 2027-01-02 (nightly run, ~02:40 Asia/Shanghai).
# Re-locked after take 1: ASR heard "sit out a bit first" as "sit out of it first" -> "warm up on a tray first". Voice: free Chatterbox (tools/tts.py), owner direction 2026-12-20.
# Facts (checked 2027-01-02):
# - Outside warms + expands, inside stays cold: "the outer layers of the ice will warm first and expand. Heat takes time to
#   conduct inside the ice, so the insides of the ice cubes won't expand" ... "it is brittle and cannot change its geometry
#   without breaking in pieces" (UIUC Physics Van Q&A 2679 "Ice Crackling in a Beverage"); "their outer layers start to expand,
#   while their cold inner layers remain unchanged. This creates tension between the layers which can tear the cube apart"
#   (BBC Science Focus "Why do ice cubes crack when you put them in water?"); "differential expansion" (The Week); the
#   "tug of war" between the two layers "results in the cracking sound" (Mental Floss).
# - "Ice cubes typically have a temperature of around -18°C, while tap water is around 10°C" (Science Focus).
# - Twist: slate said "It's not the bubbles"; no source says so outright, so the line is "It's not the fizz. It cracks in
#   plain water too." (Science Focus is about plain water).
# - Tip: "If you let ice cubes warm up on a tray or in a bucket before dropping them into your drink, you probably won't
#   experience the same pops and cracks" (Mental Floss).
# Kitchen fact, not a health row -> no disclaimer.
SENTENCES = [
    dict(cap="Drop ice in your drink || and it *cracks* like glass.", gap=0.15),
    dict(cap="It's not the *fizz*. || It cracks in plain *water* too.", gap=0.15),
    dict(cap="Freezer ice sits at about || minus *eighteen* degrees.", gap=0.15),
    dict(cap="The drink warms the *outside* first, || so the outside *grows*.", gap=0.15),
    dict(cap="But the inside is still *frozen* || and stays the same size.", gap=0.15),
    dict(cap="The outside pulls on the inside || until the ice *snaps* with a crack.", gap=0.15),
    dict(cap="Want it quieter? || Let the ice warm up on a *tray* first.", gap=0.15),
    dict(cap="Does your ice crack too? || Tell me in the *comments*.", gap=0.0),
]
