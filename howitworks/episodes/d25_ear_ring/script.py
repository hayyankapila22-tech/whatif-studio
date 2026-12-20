# D25 — Why your ears ring after concerts (slate row 1, health row). LOCKED 2026-12-21 (nightly run, ~02:40 Asia/Shanghai).
# Voice: free Chatterbox "Liam" (tools/tts.py) — owner direction 2026-12-20 (no ElevenLabs).
# Facts (checked 2026-12-21): the inner ear (cochlea) is lined with sensory hair cells; on top of each is a wispy bundle that
# "sways with sound vibrations" and turns them into signals for the brain; sounds that are too loud "can damage these hair cell
# bundles"; "in humans, the hair cell bundles cannot be fixed or replaced" (NIDCD "How does loud noise cause hearing loss?");
# concert ringing "happens when the loud noise damages the very fine hair cells" and "often go[es] away within 16 to 48 hours"
# (Healthline); "hearing might return to normal a day or two after" (NIDCD); leading model of the ringing: when the ear sends
# less input, the brain "turn[s] up their internal amplifier ('central gain')" (UCSF EARS, tinnitus science); wear earplugs
# at every concert (Cleveland Clinic, audiologist S. Sydlowski). Educational only, not medical advice.
SENTENCES = [
    dict(cap="That ringing after a concert? || It's your ear *warning* you.", gap=0.15),
    dict(cap="It's not your *eardrum*. || It's tiny *hairs*.", gap=0.15),
    dict(cap="Deep inside your ear, || rows of tiny hairs *sway* with sound.", gap=0.15),
    dict(cap="They turn every wobble || into a *signal* for your brain.", gap=0.15),
    dict(cap="A loud concert shakes them *too hard*, || and *damages* them.", gap=0.15),
    dict(cap="Your brain turns up the *volume* to make up for it, || and you hear a *ring*.", gap=0.15),
    dict(cap="It usually fades in a *day or two*, || but damaged hairs *never grow back*.", gap=0.15),
    dict(say="Ear plugs, at concerts: yes or no? Tell me in the comments.", cap="Earplugs at concerts: || *yes* or *no*? || Tell me in the *comments*.", gap=0.0),
]
