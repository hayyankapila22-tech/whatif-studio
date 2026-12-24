# D29 — Why bubbles are always round (slate row 1). LOCKED 2026-12-25 (nightly run, ~02:45 Asia/Shanghai).
# Voice: free Chatterbox "Liam" (tools/tts.py) — owner direction 2026-12-20 (no ElevenLabs).
# say= on line 5 = pronunciation fix only (take 1 ASR heard "sphere" as "spear").
# Facts (checked 2026-12-25):
# - Soap film = "one inner thin layer of water molecules between two layers of soap molecules" (KiwiCo "The Science Behind
#   Bubbles"); "two layers of soap molecules encasing a thin layer of water" (Wonderopolis "Why does soap make bubbles?").
# - "The surface tension of a bubble is like the stretch of a balloon"; "This stretch attempts to shrink the bubble";
#   "it can't shrink too much because that will compress the air"; sphere = "the shape that has the smallest surface area
#   for a particular amount of air trapped inside" (Cornell SimScience, "Why are bubbles round?").
# - "a spherical soap bubble is the least-area way of enclosing a given volume of air" (Wikipedia "Soap bubble").
# - "The two forces (air pushing out and the thin film pulling in) balance to create spherical bubbles"; "Why do bubbles
#   blown with square wands still end up round?" (T. Sobey, "Why are free floating bubbles round?").
# - CTA "Could you ever blow a square bubble?" = open question (cube-shaped films exist in wire frames; Wikipedia) -> debate.
SENTENCES = [
    dict(cap="Every bubble you blow || is trying to *shrink*.", gap=0.15),
    dict(cap="It's not the *wand*. || The soap skin pulls itself *tight*.", gap=0.15),
    dict(cap="That skin is a thin layer of *water* || between two layers of *soap*.", gap=0.15),
    dict(cap="Like a stretched *balloon*, || it pulls in to the smallest *surface* it can.", gap=0.15),
    dict(cap="And for the air inside, || the smallest skin is a perfect *sphere*.", say="And for the air inside, the smallest skin is a perfect sfeer.", gap=0.15),
    dict(cap="The air pushes *back*, || so it can't shrink to *nothing*.", gap=0.15),
    dict(cap="That's why even a *square* wand || blows a *round* bubble.", gap=0.15),
    dict(cap="Could you ever blow a *square* bubble? || Tell me in the *comments*.", gap=0.0),
]
