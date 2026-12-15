# Bolt — the channel mascot (owner 2026-12-15)
Our own presenter in the style-bible mascot role (NOT a copy of speedy_devv's guy): a friendly 3D robot — big rounded yellow
head, dark glass visor with glowing cyan LED eyes, antenna, yellow body, white arms, yellow mitten hands.
- Pose loops (1 s, 30 frames, transparent, 540x960 = 1080x1920 frame at 50 %): idle present point shield stop wave thumbs wow
  in `<pose>/NNNN.webp` (PNGs are git-ignored; re-render with `/home/claude/bpyenv/bin/python mascot.py [pose ...]`).
- Framed bottom-centre, cropped at the waist, ~25 % of frame height (the bible's bottom-30 % mascot zone).
- Use in episode.py: `M = Mascot([(5.0, "present"), (9.6, "point"), ...]); M.draw(c, t)` — slides up at the first time,
  squash-pops on each pose change. Pose per beat: present = naming the thing, point = a fact/step, shield = something
  blinding/huge, stop = a warning, wow = the surprise, thumbs = a tip/share, wave = the CTA ending.
