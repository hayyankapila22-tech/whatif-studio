# D31 — Why your ears pop on a plane (slate row 1, hook-first remake of HIW16, body row, style-bible build, 2026-12-27 for 2026-12-27 18:00)
Hook type: everyday experience + "I've always wondered" (ears popping on a flight). "Educational only, not medical advice." on screen
(3.8-6.7 s + on the end sheet) and in the caption. Plain facts only, no studies.
Signature moment: the eardrum dents in under the flood of cabin air (PUSHED IN), then the valves part, air streams up the tube and
the eardrum snaps flat (POP, 2D push-in on the drum). Frame 0: passenger by the plane window with an x-ray lens over the ear
showing the dented eardrum; at 1.2 s the cut-away opens out of the lens circle.
ONE Blender scene (shot.py), two sets: CABIN (porcelain passenger head in profile by a rounded plane window, blue sky, clouds rushing
past, wing) and EAR (big cut-away: half-shell channels in front of a warm section wall: canal -> pearly eardrum in a ring + first tiny
bone -> air pocket -> thin tube -> throat chamber; two soft valves near the throat end glow red = shut, green = open; cyan air specks).
Channels are bisected half-shells (bmesh.bisect_plane), NOT booleans on the wall (booleans on the big plate made holes/wedges).
2D (episode.py): BibleCaptions, red strike on "height" + big red X over an altitude arrow, leader labels, tags, cabin-air dial,
MORE AIR / LESS AIR, mascot Bolt, GUM? / YAWN? -> mock comment sheet where the viewer's own answer is typed and posted as "you".

| # | line | shot |
|---|------|------|
| 1 | Ears pop on planes / because a tiny tube is stuck. | A passenger + ear lens; B cut-away wide (opens from the lens); C valves close-up, SHUT |
| 2 | It's not the height. / It's air pressure pushing on your eardrum. | D window + crossed altitude arrow; E eardrum close, air arrows |
| 3 | Behind your eardrum / is a tiny pocket of air. | F slide past the eardrum; G the air pocket |
| 4 | When the plane climbs or lands, / the cabin pressure changes fast. | H window, clouds rising, CLIMB / LAND; I canal floods, dial |
| 5 | Now the air on each side doesn't match, / so your eardrum gets pushed. | J both sides, more/less air, ≠; K eardrum dents in |
| 6 | That tiny tube links your ear / to the back of your throat. | L down the tube; M throat chamber |
| 7 | Swallow or yawn, the tube opens, / air rushes through: pop. | N valves part (green); O air streams up, eardrum snaps flat, POP |
| 8 | Gum or yawning: what works for you? / Tell me in the comments. | P passenger again, GUM? / YAWN? -> comment sheet |

Sources: Mayo Clinic "Airplane ear" (eustachian tube connects the middle ear to the back of the nose and throat; climbing / going lower
changes pressure fast and the tube can't react fast enough; swallowing or yawning opens it; gum / candy help); Time 2017 "Why do your
ears pop on airplanes"; Popular Science "Why do ears pop on planes" (tube opens briefly when we swallow / yawn; pressure equalizes =
the pop; lower middle-ear pressure draws the eardrum inward).
