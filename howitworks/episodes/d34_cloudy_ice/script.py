# D34 — Why ice cubes are cloudy in the middle (slate row 1, Claude's suggestion).
# LOCKED 2026-12-30 (nightly run, ~03:20 Asia/Shanghai; line 6 reworded after ASR heard "freezes last" as "lost"). Voice: free Chatterbox "Liam" (tools/tts.py), owner direction 2026-12-20.
# Facts (checked 2026-12-30):
# - Tap water holds dissolved air: "Tap water contains a lot of dissolved air, and air comes out of solution when water
#   freezes" (UIUC Physics Van Q&A 1611).
# - Outside in, middle last: "all objects freeze from the outside in, the center of the cube is the last to solidify. Water
#   free of minerals and impurities freezes first, pushing the cloudy parts ... toward the center" (Live Science, "What makes
#   ice cubes cloudy?"); air "eventually get[s] pushed to the middle and the ice freezes around them" (UIUC); substances
#   "pushed to the center as the water freezes from the outside in" (America's Test Kitchen).
# - Bubbles look white: "air bubbles and particles, which scatter light and make the ice look cloudy" (UAF Geophysical
#   Institute, Alaska Science Forum "Principles of growing clear ice"); "Lots of little bubbles make the ice look cloudy" (UIUC).
# - Harmless: "a harmless (but not particularly photogenic) ice cube clouding" (Live Science). Minerals also collect in the
#   core (Live Science / ATK) -> the script says the cloud is mostly air ("trapped air"), never "only air"; no "it's not dirt"
#   twist (ATK lists dirt among the substances) -> twist = "It's not bad water."
# Kitchen fact, not a health row -> no medical disclaimer.
SENTENCES = [
    dict(cap="The cloudy bit in your ice cube || is trapped *air*.", gap=0.15),
    dict(cap="It's not *bad* water. || It's air with *nowhere* to go.", gap=0.15),
    dict(cap="Tap water is full of *tiny* bits || of dissolved air.", gap=0.15),
    dict(cap="Your freezer chills the cube || from the *outside* in.", gap=0.15),
    dict(cap="The growing ice pushes the air away, || into the *middle*.", gap=0.15),
    dict(cap="The middle is the *last* to freeze, || trapping the air as tiny *bubbles*.", gap=0.15),
    dict(cap="Those bubbles scatter the light, || so the core looks *white*.", gap=0.15),
    dict(cap="Clear or cloudy: which ice is in your freezer? || Tell me in the *comments*.", gap=0.0),
]
