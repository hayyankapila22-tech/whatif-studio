# D26 — Why magnets stick to fridges (slate row 1). LOCKED 2026-12-22 (nightly run, ~02:45 Asia/Shanghai).
# Voice: free Chatterbox "Liam" (tools/tts.py) — owner direction 2026-12-20 (no ElevenLabs).
# Facts (checked 2026-12-22): in an unmagnetized ferromagnetic material "each domain's north pole points in a random
# direction" and opposite domains "cancel one another out, so the material does not produce a net magnetic field"
# (HowStuffWorks "How Magnets Work"); "If the atoms in the iron are lined up by an external magnetic field ... they will all
# point the same way, and the iron will become magnetized" (Hunker "Why do magnets stick to refrigerators?"); iron is very
# "magnetic" but aluminum is not (UIUC Physics Van Q&A 440); aluminum is paramagnetic, too weak to notice with a household
# magnet, and does not form ferromagnetic domains (Science News Today). Fridge doors = painted steel sheet (common steel is
# iron-based). CTA (review round 2): "ferritic stainless steels are generally magnetic while austenitic stainless steels usually
# are not" (Scientific American) -> many stainless fridge fronts won't hold a magnet: honest comment fuel, answer not stated.
SENTENCES = [
    dict(cap="This magnet grabs your fridge, || but ignores a soda *can*.", gap=0.15),
    dict(cap="It's not just *metal*. || The steel is full of tiny *magnets*.", gap=0.15),
    dict(cap="Inside the steel, || tiny *magnetic zones* all point random ways.", gap=0.15),
    dict(cap="So they *cancel out*, || and the door isn't a magnet.", gap=0.15),
    dict(cap="Bring a magnet close, || and the zones *flip* to line up.", gap=0.15),
    dict(cap="Now the door is a magnet *too*, || and *pulls back*.", gap=0.15),
    dict(cap="A soda can is *aluminum*, || with no zones to flip, || so the magnet *slides off*.", gap=0.15),
    dict(cap="Stainless steel fridge: || will a magnet *stick*? || Tell me in the *comments*.", gap=0.0),
]
