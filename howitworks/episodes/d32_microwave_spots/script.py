# D32 — Why microwaves leave cold spots (slate row 1, Claude's suggestion; new angle, P08 was the inside-out myth).
# LOCKED 2026-12-28 (nightly run, ~02:40 Asia/Shanghai) after 2 ASR fixes: "drags food through" -> "across" (Chatterbox said "to"),
# "lava edges" -> "burnt edges" (heard "lob"). Voice: free Chatterbox "Liam" (tools/tts.py), owner direction 2026-12-20.
# Facts (checked 2026-12-28):
# - Hot spots "are caused by standing waves": "a checkered pattern of high and low electric field intensity spots" (COMSOL blog
#   "Why does a microwave heat food unevenly?"); "In the nodes, the food is not heated, and in the antinodes, the heating is
#   maximal" (TU Delft, Show the Physics demo 49).
# - "The waves keep bouncing back and forth, reflecting off the metal surfaces" (ScienceABC, "Why do we need a turntable in
#   microwaves"); "electromagnetic waves bouncing back and forth in the oven" (COMSOL).
# - Where waves interfere destructively "there is no net radiation, which creates a cold spot" (ScienceABC).
# - 2.45 GHz, "a wavelength of about 12 cm"; hot and cold spots "roughly every 6 cm (half a wavelength)" (ScienceABC; COMSOL
#   12.23 cm). TU Delft: the distance between two antinodes is half a wavelength.
# - Turntable: "To achieve somewhat even heating, the food must rotate" (TU Delft); "hence the rotating plate!" (ScienceABC).
# - Fix: "Stir or rotate foods midway through heating to reduce cold spots"; "Allow food to stand for several minutes after
#   microwaving. Standing time allows heat to distribute evenly" (Clemson HGIC, Microwave food safety).
# Not a health row (food tip only) -> no medical disclaimer.
SENTENCES = [
    dict(cap="Your microwave heats food || only in *spots*.", gap=0.15),
    dict(cap="It's not *random*. || The waves make hot and cold *patches*.", gap=0.15),
    dict(cap="Inside, they *bounce* off the metal walls, || back and forth.", gap=0.15),
    dict(cap="Where they stack up, food gets *hot*. || Where they cancel, it stays *cold*.", gap=0.15),
    dict(cap="The hot spots sit about *six* centimeters apart, || like a *checkerboard*.", gap=0.15),
    dict(cap="That's why the plate *spins*: || it drags food across the hot spots.", gap=0.15),
    dict(cap="Still cold? *Stir* it halfway, || then let it stand a few *minutes*.", gap=0.15),
    dict(cap="Cold middle or burnt edges: which do *you* get? || Tell me in the *comments*.", gap=0.0),
]
