# D36 — Why a stretched rubber band gets warm (slate row 1, Claude's suggestion).
# LOCKED 2027-01-01 (nightly run, ~02:30 Asia/Shanghai). Voice: free Chatterbox (tools/tts.py), owner direction 2026-12-20.
# Re-locked after take 1: ASR heard "cooked spaghetti" as "coat spaghetti" -> "a bowl of spaghetti".
# Facts (checked 2027-01-01):
# - Stretched band pressed to the lips "They will feel heat"; after release "the rubber band will feel cooler"
#   (University of Washington Chemistry lecture demo "Entropy of a Rubber Band"); "The rubber bands grow warmer as they
#   expand and cool as they contract"; "Quickly stretch the rubber band and then press it against your lips"
#   (CU Boulder lecture demo T590 "Entropy - Stretching Rubber Bands").
# - Why: rubber is long polymer chains, disordered/tangled at rest; "Under tension, the molecules in a rubber band line up
#   and the arrangement becomes much more ordered" (UW); "rubber in its natural state is more disordered than when it is
#   under tension", stretching is exothermic (CU Boulder). Both pages explain it by entropy, not friction (the band rubs
#   on nothing) -> twist "It's not friction" kept from the slate.
# - "The energy of your pull comes out as heat": in a fast (adiabatic) stretch the work done goes into the rubber as heat
#   (standard rubber thermodynamics, Gough-Joule effect).
# Not a health row -> no disclaimer.
SENTENCES = [
    dict(cap="Stretch a rubber band fast || and it gets *warm*.", gap=0.15),
    dict(cap="It's not *friction*. || It's the rubber itself.", gap=0.15),
    dict(cap="Inside, it's made of long chains || all *tangled* up like a bowl of spaghetti.", gap=0.15),
    dict(cap="When you stretch it, || the chains pull *straight* and line up.", gap=0.15),
    dict(cap="The energy of your pull || comes out as *heat*.", gap=0.15),
    dict(cap="Let it go, || the chains tangle back, and it feels *cool*.", gap=0.15),
    dict(cap="Try it: stretch one fast || and touch it to your *lips*.", gap=0.15),
    dict(cap="Did you feel it warm up? || Tell me in the *comments*.", gap=0.0),
]
