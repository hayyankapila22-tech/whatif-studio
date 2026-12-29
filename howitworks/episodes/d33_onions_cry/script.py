# D33 — Why onions make you cry (slate row 1, Claude's suggestion; hook-first remake of HIW13/P01).
# LOCKED 2026-12-29 (nightly run, ~02:50 Asia/Shanghai). Voice: free Chatterbox "Liam" (tools/tts.py), owner direction 2026-12-20.
# Facts (checked 2026-12-29):
# - Cutting breaks cells: "the barrier separating the compounds and enzyme is broken. The two come together" (Live Science,
#   "Why does slicing onions make you cry?"); "substances that were safely separated are released and allowed to combine"
#   (Houston Methodist blog 2021); propanethial-S-oxide is made only "when their cells are damaged, mixing together chemicals"
#   (RSC Education, Magnificent molecules: propanethial-S-oxide).
# - The gas reaches the eyes: "Syn-Propanethial-S-oxide gets into the air and comes in contact with our eyes" (Library of
#   Congress, Everyday Mysteries); "an airborne sulfur-containing organic chemical that is similar to tear gas" (RSC).
# - Nerves + tears: "irritates the nerves in the cornea ... Your eyes start tearing up to get rid of the irritant" (Live
#   Science); "stimulates a nervous response, triggering tears to wash the irritant away" (RSC).
# - Defence: "thought to be a natural defence against being eaten by animals" (RSC); "the onion's self-defense mechanism"
#   (Houston Methodist).
# - Not the smell: the smell/flavour comes from other sulfur compounds, the tears from the separate lachrymatory factor
#   (Live Science) -> "It's not the smell."
# - Sharp knife: "a very sharp knife will minimise cellular damage and reduce the amount of propanethial-S-oxide reactions"
#   (RSC); "Keep knives sharp, and cut gently" (Live Science).
# - DROPPED: "chill the onion" (sources conflict: RSC/Houston Methodist say it helps a little, Live Science reports chilled
#   onions gave MORE tears).
# Not a health row (kitchen tip) -> no medical disclaimer.
SENTENCES = [
    dict(cap="Cutting an onion shoots a *gas* || at your eyes.", gap=0.15),
    dict(cap="It's not the *smell*. || It's the onion's *defense*.", gap=0.15),
    dict(cap="Each onion cell keeps two chemicals || locked *apart*.", gap=0.15),
    dict(cap="Your knife *breaks* the cells, || so they mix into a stinging *gas*.", gap=0.15),
    dict(cap="It drifts up || and hits the *nerves* in your eyes.", gap=0.15),
    dict(cap="So your eyes make *tears* || to wash it away.", gap=0.15),
    dict(cap="Use a really *sharp* knife: || fewer broken cells, less *gas*.", gap=0.15),
    dict(cap="Goggles or just *cry*: which are you? || Tell me in the *comments*.", gap=0.0),
]
