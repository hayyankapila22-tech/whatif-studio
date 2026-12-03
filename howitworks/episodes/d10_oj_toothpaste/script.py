# D10 — Why OJ tastes awful after brushing (remake of HIW06, hook-first format). LOCKED 2026-12-04 before the voice take.
# (After the take: "Here's why." moved from line 1 to the start of line 2 - same spoken text, caption split only -
#  so the hook line is the 5-word claim and ends at ~2.2 s.)
# Voice: ElevenLabs "Mark - Natural Conversations" (UgBBYS2sOqTuMpoF3BR0), eleven_v4, ONE take of the whole script.
# Facts (re-checked 2026-12-04): the foaming detergent in most toothpaste, sodium lauryl sulfate (SLS), suppresses the
# sweet receptors and breaks up phospholipids, the fatty compounds that normally dull bitter taste (Colgate; Live Science
# quoting Guy Crosby / a 1980 Chemical Senses paper; Scientific American). Temporary: wears off "on the order of minutes" as
# saliva dissolves the SLS away (Live Science). Fix: eat/drink first, then brush; or an SLS-free toothpaste (Colgate).
SENTENCES = [
    dict(cap="Toothpaste ruins your *orange juice*.", gap=0.12),
    dict(cap="Here's *why*. || It's not the *mint*. || The *foam* switches off your sweet taste.", gap=0.15),
    dict(cap="Toothpaste has a *soap* in it || that makes all that foam.", gap=0.15),
    dict(cap="That soap jams your *sweet* taste buds, || so the *sugar* goes silent.", gap=0.15),
    dict(cap="Then it strips off a *fatty layer* || that normally keeps *bitter* quiet.", gap=0.15),
    dict(cap="So the juice hits your tongue || as pure *sour* and *bitter*.", gap=0.2),
    dict(cap="The good news? || It wears off in *minutes*, as your *spit* washes it away.", gap=0.15),
    dict(cap="Drink your juice *first*, || or wait a bit after you *brush*.", gap=0.0),
]
