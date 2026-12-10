# D17 — How cats land on their feet (slate row 1, hook-first + premium Blender build). LOCKED 2026-12-11 before the voice take.
# Voice: ElevenLabs "Mark - Natural Conversations" (UgBBYS2sOqTuMpoF3BR0), eleven_v4, ONE take of the whole script.
# Facts (re-checked 2026-12-11): the cat righting reflex needs nothing to push against (angular momentum is conserved);
# the cat bends at the middle so its front and back halves rotate about different axes; it tucks its front legs and
# extends its back legs, so the front half turns a lot (up to ~90 deg) while the back turns very little (~10 deg) the
# other way; then it reverses (front legs out, back legs in) so the back half turns; repeated as needed for 180 deg.
# It works out which way is down with its eyes and the vestibular system in the inner ear. Possible thanks to a very
# flexible backbone and no functional collarbone. Needs roughly 1-2 ft (0.3-0.6 m) of fall; appears at 3-4 weeks old.
# Sources: Wikipedia "Cat righting reflex"; Live Science "How do cats land on their feet?".
SENTENCES = [
    dict(cap="A falling cat can *flip over* || with nothing to push on.", gap=0.15),
    dict(cap="It's not *luck*. || It turns its *front half* first, || then its *back*.", gap=0.15),
    dict(cap="First, it *bends* in the middle, || so each half can *spin*.", gap=0.15),
    dict(cap="It tucks its front legs *in*, || and the front half whips *around*.", gap=0.15),
    dict(cap="The back legs stick *out*, || so the back half barely *turns*.", gap=0.15),
    dict(cap="Then it *swaps*: || back legs in, front legs out, || and the back *catches up*.", gap=0.15),
    dict(cap="Its inner ear tells it which way is *down*.", gap=0.2),
    dict(cap="Spin, swap, spin, || and it lands on its *feet*.", gap=0.0),
]
