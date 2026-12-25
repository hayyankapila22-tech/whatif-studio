# D30 — Why mouth cuts heal so fast (slate row 1, HEALTH row -> "Educational only, not medical advice."). LOCKED 2026-12-26
# (nightly run, ~02:35 Asia/Shanghai). Voice: free Chatterbox "Liam" (tools/tts.py) — owner direction 2026-12-20 (no ElevenLabs).
# Facts (checked 2026-12-26):
# - Mouth wounds "heal faster compared to skin"; heal "relatively fast and with little scarring" (Waasdorp et al., "The Bigger
#   Picture: Why Oral Mucosa Heals Better Than Skin", Biomolecules 2021, PMC8394648); "Mouth wounds rarely scar" (inkl/MyLifeXP).
# - "Skin wounds dry out and form scabs. Oral wounds stay wet the entire time"; cells "move more easily across a wet surface than
#   a dry, crusted one" (inkl); "Scabs do not form in the mouth" (RealClearScience 2022); saliva "provide[s] a wet environment" (PMC).
# - Saliva "contains a myriad of peptides and proteins such as growth factors" and "histatins, which stimulate wound healing" (PMC);
#   epidermal growth factor "signals cells at the wound edge to multiply and migrate across the gap" (inkl).
# - "more blood vessels are present in the oral mucosa" (PMC); "The mouth is extraordinarily well supplied with blood vessels" (inkl).
# - Bitten cheek / small cuts "close on their own within a few days" (inkl); mouth wounds "closed up in a few days" vs skin
#   "more than two weeks" (Discover 2018) — the video says only "in days", no study named.
# - Line 2 twist: the mouth is not clean (it is full of bacteria) — the speed comes from spit + blood supply.
# - CTA "Cheek or tongue: which do you bite more?" = harmless personal debate.
SENTENCES = [
    dict(cap="A mouth cut heals || way *faster* than a hand cut.", gap=0.15),
    dict(cap="It's not a *clean* mouth. || It's your *spit* and your *blood*.", gap=0.15),
    dict(cap="On your hand, a cut dries out || into a hard *scab*.", gap=0.15),
    dict(cap="In your mouth, spit keeps it *wet*, || so new cells slide across the *gap*.", gap=0.15),
    dict(cap="Spit also carries *proteins* || that tell those cells to *grow*.", gap=0.15),
    dict(cap="And your mouth is packed || with *blood vessels*.", gap=0.15),
    dict(cap="So a bitten cheek heals in *days*, || rarely leaving a *scar*.", gap=0.15),
    dict(cap="Cheek or tongue: which do you *bite* more? || Tell me in the *comments*.", gap=0.0),
]
