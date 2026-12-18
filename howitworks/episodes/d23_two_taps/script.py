# D23 — Why British sinks have two taps (slate row 1). LOCKED 2026-12-19 (nightly run, 02:40 Asia/Shanghai).
# Voice: free Chatterbox "Liam" (tools/tts.py) — ElevenLabs tools were NOT available in this session (fallback per runbook).
# Facts (checked 2026-12-19): older UK homes: only the kitchen cold tap may be fed straight from the mains (DWI "Water storage
# tanks and cisterns"); hot water comes from a cylinder fed by a cold-water storage tank in the loft (BuzzFeed 2014, PHCP Pros,
# Elegant Showers); DWI: ideally drink only from a mains-fed tap, tank condition affects water quality; the old rule kept tank
# water apart from the mains for fear it could flow back and contaminate the supply (Victoria Plum "History of taps", BuzzFeed);
# tank-fed hot water was low pressure (PHCP Pros); modern homes heat water on demand / mains-pressure hot and cold, so mixer
# taps are normal (BuzzFeed, DWI).
SENTENCES = [
    dict(cap="Why do so many British sinks || have *two taps*?", gap=0.15),
    dict(cap="It's not *tradition*. || It's *the loft*.", gap=0.15),
    dict(cap="In older homes, || the cold tap comes *straight from the mains*.", gap=0.15),
    dict(cap="Hot water starts in a *tank in the loft*, || then heats up in a *cylinder*.", gap=0.15),
    dict(cap="That tank water *isn't for drinking*, || so rules kept it *away from the mains*.", gap=0.15),
    dict(cap="One shared spout || could let tank water *flow back* || into the *drinking water*.", gap=0.15),
    dict(cap="New homes heat water *on demand*, || so *mixer taps* are normal now.", gap=0.2),
    dict(cap="Two taps: || *genius* or *annoying*? || Tell me in the *comments*.", gap=0.0),
]
