# D31 — Why your ears pop on a plane (slate row 1, hook-first remake of HIW16; body row -> "Educational only, not medical advice.").
# LOCKED 2026-12-27 (nightly run, ~02:50 Asia/Shanghai). Voice: free Chatterbox "Liam" (tools/tts.py), owner direction 2026-12-20.
# Facts (checked 2026-12-27):
# - The middle ear is "connected to the back of the nose and throat by a narrow passageway called the eustachian tube" (Mayo Clinic,
#   Airplane ear); "a narrow tube ... that connects the back of the nose to the middle ear" (Time 2017).
# - "When an airplane climbs or goes lower, the air pressure changes fast. The eustachian tube often can't react fast enough" (Mayo);
#   "even though you're in a pressurized cabin, the air pressure quickly becomes unequal. You can feel that change in your eardrums"
#   (Time). Lower pressure in the middle ear "can draw the eardrum inward" (PopSci).
# - The tube normally stays closed at the bottom; it "opens briefly when we swallow, yawn, or talk" (PopSci); "Swallowing or yawning
#   opens the eustachian tube" (Mayo). It opens "to equalize these pressures, creating that familiar 'popping' sound" (PopSci).
# - Tips: "Yawn and swallow during takeoff and landing ... chewing gum can make swallowing easier" (Mayo) -> CTA "gum or yawning".
# - Line 2 twist: it's not the height itself, it's the pressure difference on the eardrum.
SENTENCES = [
    dict(cap="Ears pop on planes || because a tiny tube is *stuck*.", gap=0.15),
    dict(cap="It's not the *height*. || It's air *pressure* pushing on your eardrum.", gap=0.15),
    dict(cap="Behind your eardrum || is a tiny pocket of *air*.", gap=0.15),
    dict(cap="When the plane climbs or lands, || the cabin pressure *changes* fast.", gap=0.15),
    dict(cap="Now the air on each side doesn't *match*, || so your eardrum gets *pushed*.", gap=0.15),
    dict(cap="That tiny tube links your ear || to the back of your *throat*.", gap=0.15),
    dict(cap="Swallow or yawn, the tube *opens*, || air rushes through: *pop*.", gap=0.15),
    dict(cap="Gum or yawning: what works for *you*? || Tell me in the *comments*.", gap=0.0),
]
