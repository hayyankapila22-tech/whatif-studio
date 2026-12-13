# D19 — Why mirrors never flip upside down (slate row 1, hook-first + premium Blender mirror scenes). LOCKED 2026-12-13 before the voice take.
# Voice: ElevenLabs "Mark - Natural Conversations" (UgBBYS2sOqTuMpoF3BR0), eleven_v4, ONE take of the whole script.
# Facts (re-checked 2026-12-13): a flat mirror reverses only the direction perpendicular to its surface (in-out / front-back);
# an arrow pointing up or to the right has an image pointing the same way, an arrow pointing at the mirror has an image pointing
# back (John Baez, UCR Physics FAQ "Do mirrors reverse left and right?"). Writing looks backwards because you rotate the paper
# about a vertical axis to face the mirror; rotating it top-over-bottom instead gives an upside-down (not backwards) image
# (rotation geometry: spin = x -> -x kept by the mirror; flip = y -> -y kept by the mirror). Also: Science Focus, Big Think
# "Ask Ethan: why do mirrors flip left-and-right but not up-and-down".
SENTENCES = [
    dict(cap="Mirrors flip writing *backwards*. || So why not *upside down*?", gap=0.15),
    dict(cap="It's not flipping *left and right*. || It flips *front to back*.", gap=0.15),
    dict(cap="Point *up*, || your reflection points *up*. || Point *right*, || it points *right*.", gap=0.15),
    dict(cap="But point *at the mirror*, || and it points *straight back* at you.", gap=0.15),
    dict(cap="Only *front and back* swap. || That's all a mirror does.", gap=0.2),
    dict(cap="So why is writing *backwards*? || You *turned the paper* to face the mirror.", gap=0.15),
    dict(cap="You spun it *sideways*. || Flip it *top over bottom*, || and it reads *upside down*.", gap=0.2),
    dict(cap="The mirror never chose. || *You* did.", gap=0.0),
]
