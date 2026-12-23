# D28 — Why ice cream hurts your teeth (slate row 1, health row). LOCKED 2026-12-24 (nightly run, ~02:45 Asia/Shanghai).
# Voice: free Chatterbox "Liam" (tools/tts.py) — owner direction 2026-12-20 (no ElevenLabs).
# Facts (checked 2026-12-24):
# - "Dentin is less dense than enamel and cementum and contains microscopic tubules (small hollow tubes or canals)";
#   "these tubules allow heat and cold or acidic or sticky foods to reach the nerves and cells inside the tooth";
#   dentin exposed "when dentin loses its protective covering of enamel" / "when gums recede"; ice cream named as a trigger
#   (ADA MouthHealthy, "Sensitive Teeth").
# - "Dentin has tiny tubes that lead to the center of your tooth, where the nerve lives"; "These tubes let temperature changes
#   ... reach the nerve"; sensitivity happens when enamel "wears down" or "gums pull away"; "Brushing too hard: Using too much
#   pressure or a hard toothbrush can wear down enamel"; helps: "desensitizing toothpaste", "soft-bristled toothbrush",
#   "talk to your dentist" (Cleveland Clinic, "Sensitive Teeth").
# - Desensitizing toothpaste "contains compounds that help block transmission of sensation" (ADA) -> "helps block them".
# Health row: educational only, on-screen + caption disclaimer.
SENTENCES = [
    dict(cap="Your teeth are full of tiny *tunnels*. || Ice cream finds *them*.", gap=0.15),
    dict(cap="It's not the *ice cream*. || It's your *enamel* wearing thin.", gap=0.15),
    dict(cap="Under that hard shell sits *dentin*, || packed with microscopic *tubes*.", gap=0.15),
    dict(cap="Those tubes run straight || to the *nerve* in the middle of your tooth.", gap=0.15),
    dict(cap="Worn enamel or pulled-back *gums* || leave the tubes *open*.", gap=0.15),
    dict(cap="So the cold slips down the tubes || and *zaps* the nerve.", gap=0.15),
    dict(cap="A sensitivity toothpaste helps *block* them, || and a dentist can *help*.", gap=0.15),
    dict(cap="Hard brush or soft: || which one do you *use*? || Tell me in the *comments*.", gap=0.0),
]
