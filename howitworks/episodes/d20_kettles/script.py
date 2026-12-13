# D20 — Why Americans barely use kettles (slate row 1, hook-first + premium Blender glass-kettle scene). LOCKED 2026-12-14 before the voice take.
# Voice: ElevenLabs "Mark - Natural Conversations" (UgBBYS2sOqTuMpoF3BR0), eleven_v4, ONE take of the whole script.
# Facts (re-checked 2026-12-14): US homes run on ~120 V (100-127 V), UK on 230 V (220-240 V); power = volts x amps and both
# household circuits/plugs carry a similar current (US 15 A circuit, UK 13 A plug), so a UK kettle runs at up to ~3 kW
# (typical ~2.8-3 kW) and a US kettle at ~1.5 kW. Boiling 1 litre from 15 C (ideal): UK ~2 min (127 s at 2.8 kW),
# US ~4 min (237 s at 1.5 kW). Americans mostly heat water on the stove (stovetop kettles) or in the microwave.
# Sources: Business Insider "Why Europeans use electric kettles but Americans don't" (quoting mrreid.org: UK ~2800 W, US ~1500 W,
# 127 s vs 237 s); SlashGear "Why Americans don't buy electric tea kettles"; Currys "Why Americans don't use kettles".
# Wording kept honest: "Mostly not" (no ownership share claimed), "up to 3,000 watts", "nearly four minutes instead of two".
SENTENCES = [
    dict(cap="British kitchens run on *kettles*. || American ones? *Mostly not*.", gap=0.15),
    dict(cap="It's not the *tea*. || It's the *wall socket*.", gap=0.15),
    dict(cap="American sockets give about *120 volts*. || British ones give *230*.", gap=0.15),
    dict(cap="Both carry about the same *current*, || so British plugs deliver *twice the power*.", gap=0.15),
    dict(cap="A British kettle pulls up to *3,000 watts*. || An American one, about *1,500*.", gap=0.15),
    dict(cap="*Half the power* || means *double the wait*: || nearly *four minutes* instead of *two*.", gap=0.2),
    dict(cap="So Americans just use the *stove*, || or the *microwave*.", gap=0.2),
    dict(cap="The tea was never the problem. || *The wall was*.", gap=0.0),
]
