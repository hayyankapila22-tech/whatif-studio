# D24 — Why phones die at 30% in the cold (slate row 1). LOCKED 2026-12-20 (nightly run, ~02:40 Asia/Shanghai).
# Voice: free Chatterbox "Liam" (tools/tts.py) — ElevenLabs tools were NOT available in this session (fallback per runbook).
# Facts (checked 2026-12-20): batteries run on chemistry that slows in the cold; cold thickens the electrolyte (liquid) so the
# charged particles (lithium ions) move more slowly (Fortune 2019, chemist Linda Nazar); the battery can't deliver power when
# the phone suddenly asks for it, the voltage drops and the phone turns itself off to protect its parts (Digital Citizen 2026,
# Samsung "greater drop in voltage"; Apple: cold "could cause your device to turn off"); the effect is temporary — "battery life
# will return to normal when you bring your device back to higher ambient temperatures" (Apple support 118431); iPhones are
# designed for 0-35 C; keep it in an inside pocket close to your body (Digital Citizen); warm up before charging (Apple:
# too cold -> "Charging On Hold").
SENTENCES = [
    dict(cap="Your phone just died at *30%*? || Blame the *cold*.", say="Your phone just died at thirty percent? Blame the cold.", gap=0.15, weights={"30%": 4}),
    dict(cap="It's not *empty*. || It's *too cold*.", gap=0.15),
    dict(cap="Inside the battery, || tiny charged bits *swim* || through a *liquid* to make power.", gap=0.15),
    dict(cap="Cold makes that liquid *thick*, || so they move *slower*.", gap=0.15),
    dict(cap="When your phone suddenly needs power, || the voltage *drops too low*.", gap=0.15),
    dict(cap="So it *shuts down* to protect itself, || with charge *still inside*.", gap=0.15),
    dict(cap="Keep it in an *inside pocket*, || close to your *body heat*.", gap=0.15),
    dict(cap="Warm it up, || and the charge *comes back*. || Knew that, or *no idea*? || Tell me in the *comments*.", gap=0.0),
]
