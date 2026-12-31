# D35 — Why car windows fog up in winter (slate row 1, Claude's suggestion).
# LOCKED 2026-12-31 (nightly run, ~02:40 Asia/Shanghai). Voice: free Chatterbox "Liam" (tools/tts.py), owner direction 2026-12-20.
# Facts (checked 2026-12-31):
# - Inside fog = "warm, moist air in the car meets colder glass surfaces, causing condensation" (Cars.com, "Why Do My Car's
#   Windows Fog Up?"); "warm, humid air lingering in vehicles as frigid winter temps cool the glass from outside" (AAA Club
#   Alliance, "The Best Ways To Defog Your Vehicle's Windows"); condenses "if the outside air is cooler than the dew point
#   inside the car" (UIUC Physics Van Q&A 1511).
# - Breath: "Humidity levels inside a car can increase from passengers breathing" (Cars.com); "breath is the main source of
#   moisture" (UIUC Q&A answer). Exhaled breath is warm and near-saturated with water vapour (standard physiology).
# - Moisture "collects as droplets on the inside or outside of your windows" (AAA). Cooler air holds less water vapour
#   (dew point) -> "cold air can't hold as much water" is the plain-words version.
# - Fix: AC "will dehumidify the air, which will reduce the chances of a foggy car windshield" (Consumer Reports); "turn on
#   the defrosters ... and turn up the heat" + AC dehumidifies (Cars.com); heater + AC + defrost vents "worked very
#   effectively" (UIUC).
# Twist changed from the slate's "It's not the cold outside" (the cold glass IS part of the cause) to "It's not coming
# from outside" (the fog is on the inside of the glass).
# Car tip, not a health row -> no medical disclaimer.
SENTENCES = [
    dict(cap="Your own *breath* || is fogging up your car windows.", gap=0.15),
    dict(cap="It's not coming from *outside*. || It's the *water* in your breath.", gap=0.15),
    dict(cap="Every breath you let out || is warm and full of *water*.", gap=0.15),
    dict(cap="In winter, the glass is *ice* cold || from the air outside.", gap=0.15),
    dict(cap="When your warm breath touches it, || the air cools down *fast*.", gap=0.15),
    dict(cap="Cold air can't hold as much water, || so it turns into tiny *droplets*.", gap=0.15),
    dict(cap="Run the *AC* with the heat. || It dries the air out.", say="Run the A C with the heat. It dries the air out.", gap=0.15),
    dict(cap="Wipe it or blast the air? || Tell me in the *comments*.", gap=0.0),
]
