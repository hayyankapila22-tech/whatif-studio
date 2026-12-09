# Fresh-eyes review (owner direction 2026-12-09: "hella outstanding quality")
The maker never grades its own video. Before booking, spawn ONE separate agent (Agent tool, general-purpose) that has NOT
seen the episode being made. Give it ONLY: the script text, the contact sheets (`python3 howitworks/tools/contact.py
<upload.mp4> sheet.png 1.0` -> one frame per second; plus `... sheet_hook.png 0.25` cropped to the first 4 s) and this
file. Do not give it your opinion of the video.

It scores each line 1-10 and returns the scores, the 3 biggest problems (with timestamps) and one concrete fix each:
1. **Thumb-stop (0-1 s):** would a stranger scrolling stop? Is frame 0 the thing itself, full frame, already moving, readable
   with the sound off? Is there one clear visual question?
2. **Hook clarity (0-3 s):** does the picture alone say what the video is about? No titles, tabs or lesson signals before 2 s.
3. **Signature moment:** is there one shot people would rewatch or screenshot (3D reveal, cut-away, transformation)?
4. **Premium look:** real lighting/shading/depth, no flat clip-art, no cheap gradients, consistent palette (max 3 colours per
   scene), nothing cut off, nothing overlapping, text crisp.
5. **Picture = words:** every spoken idea is SHOWN at the moment it is said (mute test on every line).
6. **Pace:** something changes at least every 1.5 s; a new camera move or cut at least every 3 s; no dead frames.
7. **Captions + safe zone:** every word captioned, inside x 60-1020 / y 280-1560, never covered by labels or objects.
8. **Payoff + loop:** the last line pays off the hook; the last frame cuts cleanly back to the first shot.
9. **Truth:** nothing on screen overstates the script (no invented numbers, no studies, health = educational disclaimer).

**Pass = every line >= 7 AND average >= 8.** Otherwise fix the named problems, rebuild, and run a NEW reviewer (fresh again).
Max 2 fix rounds per night; if it still fails, book it anyway only if every line >= 6, and log the scores in issues.md.
Log every review's scores in reports/issues.md.
