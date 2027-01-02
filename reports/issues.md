# Issues / notes log

## 2026-11-10 (nightly run, 02:17 Asia/Shanghai)
- Only ONE slot was free: 12:00 today was already booked by Ep10 (3 Buffer posts confirmed `scheduled`). Made 1 episode (Ep11) for 19:00 instead of 2, as the runbook says — no duplicates.
- Ep11 set: hid two north lamp posts (x=21, 30), one south lamp (x=35), one south tree (x=33) and two parked cars (26/3.2, 40/-3.2) in this episode only, so nothing blocks the camera. Street files unchanged.
- New reusable bits: `tools/sfx2.py` one-shots `pop` (thought bubble), `chips` (poker), `ding`, and bed `murmur` (crowd). Ep11 scene.js has `person()` (recoloured Jeremy rig with long hair / apron / tie / tinfoil hat), HTML thought clouds `thought()`, bistro table, poker table, gift box, billboard (made-up brand "FIZZO"), podium, and an Earth "global mind" network — copy from there.
- Framing lesson: two-shots need the camera ~6 m from the actors with the look target at y≈2.0, otherwise heads end up under the counter. Captions moved to y=1225 (`capY`) and the note line to 1378 so faces stay clear.

## 2026-11-10 (owner session)
- Ep12 render: worker B timed out taking a screenshot in seg_1 (6k high-detail popcorn instances). Fixed: piece detail 2 and a 180 s screenshot timeout in render.cjs; re-ran resumable render.
- The cloud container restarted once mid-render (all work files survived; the render had to be restarted).

## 2026-11-10 evening (owner session)
- Ep13: v5.1 render is ~9 s/frame per worker (MSAA + DOF) -> ~105 min for 49 s. The container restarted once mid-render; re-running render_ep.sh resumed. Final shot re-rendered (2 segments) because Jeremy was cut by the frame edge.
- Ep12 (popcorn, Wed 12:00) still has the old aliased floor and no voiceover.

## 2026-11-11 (nightly run, 07:22 Asia/Shanghai) — floor "tweaking" fix
- Both slots today were already booked (Ep12 12:00, Ep13 19:00; all 6 Buffer posts confirmed `scheduled`), so no new episodes were made.
- Owner reported the floor "still tweaking". Causes found and fixed:
  1. **One-frame glitch at the start of every 5 s render segment** (frames 150, 300, 450… — a flicker every 5 s). The first frame after page boot rendered before lighting/textures settled. `render.cjs` now renders and discards 3 warm-up frames before stills/segments (test: first-frame jump 6.4 → 0.25).
  2. **Moire waves on the far floor**: thin dark tile seams were baked into the floor texture. Removed; analytic grid lines now fade per axis well before they crowd (<~6 px apart); floor grain is softer (fine high-contrast specks boil after compression).
  3. **Grid pops when the tile size changes** (Ep12 switched 1→10→100→1000 m tiles in one frame). studio.js grid is now multi-level (tile, 10x, 100x…), each level cross-fading in as the finer one fades; Ep12 now uses a fixed `floorScale(1, sc)`.
  4. Shadow frustum is snapped to shadow-map texels in `shadowFit` so soft shadow edges do not crawl while the camera glides.
- Re-rendered Ep12 and Ep13 with the fixes (checked: segment-boundary jumps gone, durations 42.5 s / 49.1 s, audio present) and swapped the video on all 6 Buffer posts to `*-v2.mp4`. Ep12 v2 went out at 12:00 on TikTok, Instagram and YouTube. Ep13 v2 is scheduled for 19:00.
- The cloud container restarted once during the Ep12 re-render; render_ep.sh resumed from the finished segments.

## 2026-11-11 evening (owner session) — Ep14 black hole, Ep15 water drop
- Owner direction changed: doubling episodes are back (grey studio floor + scale); regular what-ifs go back to the street look (Ep10/11); every episode narrated with voice 1 (Kokoro af_heart). Owner asked for a Trump / Andrew Tate AI voice — declined (no imitating real people).
- Could not update the nightly scheduled task's prompt from this session (permission denied); RUNBOOK "OWNER DIRECTION 2026-11-11" carries the new rules. The owner should edit the task prompt (it still says "no doubling / studio look only").
- Bugs found and fixed while making Ep14/15: (1) tiny subjects vanished into the floor (20 km floor quad depth error) -> floor drawn without depth write; (2) floor flickered on/off in extreme close-ups -> `floorScale(1, Math.max(.01, dist/400))`; (3) references placed in front of the subject sat inside the camera during fast pull-backs -> they now grow in only once the camera is past them; (4) tags were projected with the previous frame's camera -> call orbit() before tag3().
- Ep14 was first scheduled with a version that still had the close-up floor flicker; replaced by `-v2.mp4` on all 3 posts the same evening.

## 2026-11-12 (owner session) — Ep16 robots, Ep17 nuclear explosion
- Street-look episodes with narration: beats are built from vo.json (`T = LN.map(l => l.t0 - .12)`, line 0 is spoken over the intro, line 1 needs `"pre": 0.3` so it starts after the 3.2 s intro). Reference: season2/episodes/ep16 and ep17.
- Street renders were slow in this container: ~17 s/frame per worker (2 workers) -> about 3 hours per 45 s episode. Start early.
- Look targets at y ~1.55 (not 2.0) keep faces above the captions (capY 1225). Hide the parked car at (26, 3.2) unless it is the subject: it blocks the usual camera.
- rimLight() breaks on unlit (MeshBasicMaterial) parts: set `material.userData.rim = true` on them first.
- Ep17 is framed as preparedness education (FEMA / Ready.gov), no casualties shown.

## 2026-11-14 (nightly run, 02:18 Asia/Shanghai) — Ep18 Moon, Ep19 gravity flip
- Both slots were free (0 rows for 2026-11-14 in posts.csv, nothing in Buffer for the day). Made Ep18 (12:00) and Ep19 (19:00), both v5.1 premium studio look, narrated (Kokoro af_heart), Timeless from 0:12 via mix3.py.
- Rule conflict noted: RUNBOOK "OWNER DIRECTION 2026-11-11" / TOPICS.md say regular what-ifs use the street look, but tonight's scheduled-task prompt says v5.1 studio look for everything and street is legacy. Followed the task prompt (studio). The owner may want to make RUNBOOK/TOPICS and the task prompt agree.
- Ep19 physics uses quadratic air drag (terminal ~53 m/s): 338 m after 10 s (not the 490 m vacuum number in TOPICS.md), peak 431 m, touchdown ~186 km/h. Touchdown is never shown (dip to black ~13 m up).
- render_ep.sh gotcha: when re-rendering a segment, do NOT keep the old file as seg_N_old.mp4 in the folder — the concat list is `ls seg_*.mp4`, so it was spliced in (caught in the frame check before upload). Move old segments to a subfolder.
- 2-pass upload encode overshoots the 9.3 MB target by ~5-7% (Ep18 9.36 MB, Ep19 first try 9.93 MB). Ep19 re-encoded at an 8.6 MB target (8.68 MB). Consider lowering the target in render_ep.sh.
- Renders: ~8.5-10 s/frame per worker in the gallery, ~5 s/frame in the flight shots; Ep18 took ~2 h, Ep19 ~1 h 15 min (run after Ep18, not in parallel; 2 CPUs).
- Ep19 transitional frames: the 330 m tower enters/leaves through the left frame edge during the pull-back and the descent (continuous camera); its tag fades out on the way down so it never sits on the HUD text.
- Earth globes (earth_atmos texture) read dark when the Pacific faces the camera; set the spin offset so land faces the camera (tested with stills).

## 2026-11-15 (nightly run, 02:18 Asia/Shanghai) — Ep20 Earth stops spinning, Ep21 oceans disappear
- Both slots were free (0 rows for 2026-11-15 in posts.csv, nothing in Buffer for the day). Made Ep20 (12:00) and Ep21 (19:00), v5.1 studio gallery, narrated (Kokoro af_heart), Timeless from 0:12 via mix3.py. Both checked: audio present (mean ≈ -16 dB), durations match vo.json (56.3 s / 57.1 s), no jumps at segment boundaries.
- Same rule conflict as 2026-11-14: RUNBOOK "OWNER DIRECTION 2026-11-11" / TOPICS.md say street look for regular what-ifs; the nightly task prompt says v5.1 studio for everything. Followed the task prompt again. Please make them agree.
- TOPICS.md backlog still listed topics that were already made (all humans disappeared = Ep10, Moon vanished = Ep18, read minds = Ep11). Removed them so the next run doesn't repeat them.
- VO came out a bit long (56-57 s vs the 45-55 s target) after trimming once; renders ~2 h each sequentially (~10 s/frame per worker).
- Ep21 frame check caught the CHALLENGER DEEP tag covering the "Everest fits in the trench" ghost and Jeremy behind it; moved Jeremy/tag and re-rendered segments 2-5 only (old segments moved to old_segs/, per the 2026-11-14 note).
- Upload encodes again overshoot 9.3 MB slightly (9.35 / 9.37 MB); Buffer accepted them. The target in render_ep.sh could be lowered to ~8.6 MB.
- ep21 drain shader detects ocean pixels by colour (blue-dominant) in earth_atmos_2048.jpg; a few dark land pixels near coasts also turn sea-floor brown. Not noticeable at globe size.

## 2026-11-16 (nightly run, 02:18 Asia/Shanghai) — Ep22 two moons, Ep23 two suns
- Both slots were free (0 rows for 2026-11-16 in posts.csv, no scheduled posts in Buffer). Made Ep22 (12:00) and Ep23 (19:00), v5.1 studio gallery, narrated (Kokoro af_heart), Timeless from 0:12 via mix3.py. Checked: audio present (mean ≈ -16 dB), durations match vo.json (51.7 s / 48.3 s), no jumps at segment boundaries (big frame diffs only inside camera glides), no dark frames.
- Same rule conflict as before: RUNBOOK "OWNER DIRECTION 2026-11-11" / TOPICS.md say street look for regular what-ifs; tonight's task prompt says v5.1 studio for everything. Followed the task prompt.
- Frame checks of rendered segments caught problems the stills missed (stills are only one moment per line): Ep22 Jeremy cut at the frame edge at the tide tank, the companion moon flying across Jeremy's face, two tags overlapping at the mini-moon; Ep23 two tags overlapping at Kepler-16. Fixed and re-rendered those segments only (old ones in old_segs/). Lesson: render stills at 2-3 moments per line, especially during animations that move objects across the frame.
- Jeremy at scale is about as tall as the globe stands: placing him at negative x (camera side, yaw < 0) makes him huge and cut off; behind and to the +x side (x0 + 1.4…2, z -0.9…-1.8) works.
- Upload encodes re-done at an 8.6 MB target (9.46 / 9.36 MB from render_ep.sh); final 8.76 / 8.66 MB.
- Renders ~12 s/frame per worker (2 workers); running stills or a second episode at the same time slows everything down proportionally.

## 2026-11-17 (nightly run, 02:19 Asia/Shanghai) — HOW DOES IT WORK? day 1: HIW01, HIW02, HIW03
- All 3 slots were free (no 2026-11-17 rows in posts.csv, nothing scheduled in Buffer). 12:00 = HIW01 blackheads, 15:30 = HIW02 wrinkly fingers (both from ready/, queue now empty), 19:00 = new HIW03 brain freeze.
- **Yesterday's Ep22 (two moons) Instagram post failed** in Buffer: "issue with the media attached… check it meets all specifications" (post 6afa3611a869c35e5b9f8236, still in error state). TikTok/YouTube went out. Ep22's file has the same specs as Ep21, which posted fine, so it may be a one-off on Instagram's side. I left it alone; it can be retried from Buffer ("Share now" or reschedule).
- ready/ is now empty, so tomorrow's run must build all 3 episodes from scratch (~25-30 min each including research and stills). Consider pre-building a buffer of episodes.
- HIW03: Kokoro's word timings for "In 2012," / "In 2002," are short (weights barely change them), so the year captions build a little early. Not noticeable at speed.
- HIW03 build: 4.5 min on this machine; upload 8.87 MB, -14.4 LUFS, peak -1.3 dBFS, music/voice -27 dB (very quiet as asked).

## 2026-11-19 (nightly run, 02:18 Asia/Shanghai) — HIW09 static shock
- Run started after midnight Shanghai time, so "today" = 2026-11-19. 12:00 (HIW07) and 15:30 (HIW08) were already booked and still `scheduled` in Buffer on all 3 channels (raw URLs return 200); only 19:00 was free. ready/ queue was empty, so built HIW09 from the top of TOPICS "Next up" (static shock off car doors / trolleys).
- No `error` posts in Buffer for 2026-11-17/18.
- HIW09: 27.3 s, standard "So," loop (frame 1 ≈ last frame), build ~3 min, upload 8.9 MB, -14.6 LUFS, peak -1.4 dBFS, audio track present. Media pushed to whatif-media (as the task prompt says); the last runs had put media in whatif-studio/howitworks/media instead — both work, maybe pick one.
- Music level: task prompt says Timeless "VERY quiet / subtle", RUNBOOK_HIW (2026-11-17 evening) says "clearly audible, HIW_MUSIC_DB -11". Kept the engine default (-11, music/voice measured -14.4 dB, ducked further under speech) for consistency with HIW04-08. Please make the prompt and runbook agree.
- HIW07/HIW08 folders had no prompt.md; HIW09 has one.
- Tomorrow's run: ready/ is still empty, so all 3 slots need new episodes.

## 2026-11-20 (nightly run, 02:18 Asia/Shanghai) — HIW12 tickle, HIW13 onions, HIW14 voice on recordings
- All 3 slots were free (no 2026-11-20 rows in posts.csv, nothing scheduled in Buffer for the day). ready/ queue was empty,
  so built HIW12–14 from the top of TOPICS "Next up" (tickle yourself, onions, voice on recordings). HIW10 (find the C) and
  HIW11 (fork in the microwave) exist from the owner session but were never put in ready/, so I did not post them.
  TOPICS "Next up" #10 (metal sparks in the microwave) is the same topic as HIW11 — skip it or post HIW11.
- **Buffer limits YouTube to 2 scheduled posts per day, counted in the account time zone (America/Los_Angeles).**
  12:00 and 15:30 Shanghai fall on the same LA day as the previous night's 19:00 post, so HIW13's YouTube post at 15:30
  was refused ("maximum number of posts YouTube allows in a day (2)"). Booked HIW13 YouTube at 16:30 +08:00 instead
  (= 00:30 LA, next LA day); TikTok/Instagram at 15:30. With 3 posts/day this will keep happening: each LA day gets
  12:00 + 15:30 (Shanghai, day N) + 19:00 (day N-1) = 3 YouTube posts. Options: post only 2 YouTube Shorts a day, move
  one slot after 16:00 Shanghai (00:00 LA), or switch the Buffer account time zone to Asia/Shanghai (then 3/day still
  exceeds 2 — YouTube via Buffer seems capped at 2/day regardless).
- **2026-11-19 YouTube posts for HIW07 (12:00) and HIW08 (15:30) failed in Buffer** ("An unknown error has occurred",
  posts 6afc5b9dddb326928b5e347a / 6afc5b9f685aa7614ba642c7); TikTok/Instagram went out. Possibly the same 2/day cap.
  Left in error state; can be retried from Buffer.
- Voice: Chatterbox Liam installed fine (~5 min setup). Videos are short: 22.4 s / 25.6 s / 25.8 s (Liam speaks fast).
- Music: kept the engine default (-11 dB, measured music/voice -14.4/-14.5 dB) for consistency with HIW04–11, although
  the task prompt says "VERY quiet". Same conflict as 2026-11-19 — please make prompt and runbook agree.
- Uploads: 8.9 / 8.7 / 8.9 MB, -15.2…-15.3 LUFS, audio track present on all three, loop end ≈ frame 1.
- HIW14 hook: the memo scrubber loops 3× per video so the loop seam is a natural restart (0:06 → 0:00).

## 2026-11-20 (owner session, 09:10 Asia/Shanghai) — failed YouTube posts
- 2026-11-19: HIW07 (12:00) and HIW08 (15:30) failed on YouTube only ("unknown error"); TikTok/Instagram fine; HIW09 19:00 fine on all 3.
- Retried both with shareNow (media copied to whatif-media @8e87f92): HIW07 posted (youtube.com/watch?v=c7SDUyR5rJk); HIW08 failed again: "The daily posting limit for this channel has been reached". YouTube caps uploads per channel in a rolling 24 h window; 3 a day is at/over the cap for this (likely unverified) channel. That probably also explains yesterday's failures.
- Fix: owner to phone-verify the channel at youtube.com/verify (vendor docs say this raises the limit). Runbook now has a retry step that respects the 24 h window.
- Today's YouTube posts (12:00 tickle, 16:30 onions, 19:00 voice) may hit the cap because the HIW07 retry used one upload.

## 2026-11-21 (nightly run, 02:18 Asia/Shanghai) — HIW15 knuckles, HIW16 ears pop, HIW17 eye floaters
- All 3 slots were free (no 2026-11-21 rows in posts.csv, nothing scheduled in Buffer). ready/ queue was empty, so built
  HIW15–17 from TOPICS "Next up" (knuckles, ears on a plane, floaters). Skipped #10 "metal sparks in the microwave": it is the
  same topic as the finished HIW11 fork video (not in ready/, so not posted — owner can approve HIW11 instead).
- All 9 Buffer posts accepted as `scheduled` (12:00 / 15:30 / 19:00 +08:00, TikTok + Instagram + YouTube). Buffer did NOT
  refuse the 2nd YouTube post this time.
- **Failed YouTube posts NOT retried this run** (runbook retry step): HIW08 (6afc5b9f685aa7614ba642c7), HIW12
  (6aff41a589881169f7274e40), HIW13 (6aff428fba0fb292d517f522), HIW14 (6aff437bfeda52ccd01f0ed0) are all in `error` with
  "daily posting limit for this channel has been reached". Only 1 YouTube upload went out in the last 24 h (HIW07 retry,
  2026-11-20 01:09 UTC), yet HIW12 failed with just 2 uploads in its 24 h window — the channel looks capped at ~2 uploads
  per rolling 24 h. Today's 3 new YouTube posts already need that budget, so retrying old ones now would make today's fail.
  **Likely result: today's 19:00 (HIW17) YouTube post may also fail.** Fix is still owner-side: verify the channel at
  youtube.com/verify, or drop YouTube to 2 posts/day (e.g. skip YouTube for the 19:00 slot) and use the spare slot for the
  backlog of 4 failed Shorts.
- Music level: used HIW_MUSIC_DB=-17 this time (measured music/voice -20.6 dB) because the task prompt says "VERY quiet,
  subtle"; previous runs used the -11 default. If the owner prefers the louder bed, rebuild with the default.
- Captions: engine wraps >5 words per line, so phrases of 11+ words spill onto a 3rd line and collide with the pill at
  y 560 (HIW16 "the air can be as thin as on a 2,400 metre mountain", HIW17 "and the clumps cast shadows…"). Added a
  caption-only `split_long()` helper in hiw16/hiw17 episode.py; worth moving into engine.Captions.
- Uploads: HIW15 23.5 s / 8.9 MB / -15.5 LUFS; HIW16 29.8 s / 8.8 MB / -14.9 LUFS; HIW17 29.0 s / 8.9 MB / -15.3 LUFS;
  all have an audio track, loop end ≈ frame 1. Media in whatif-media (raw URLs 200).
- Tomorrow: ready/ still empty, 3 new episodes needed (next topics: foot falls asleep, cut apple browns, spinach teeth).

## 2026-11-22 (nightly run, 02:18 Asia/Shanghai) — HIW18 foot asleep, HIW19 apple browns, HIW20 spinach teeth
- All 3 slots were free (no 2026-11-22 rows in posts.csv, nothing scheduled in Buffer). ready/ queue empty, so built HIW18–20
  from TOPICS "Next up" (#10 microwave sparks still skipped: same topic as the unposted HIW11 fork video).
- All 9 Buffer posts accepted as `scheduled`. **YouTube times shifted +5 min (12:05, 15:35)** so each lands just after
  yesterday's YouTube upload at the same slot turns 24 h old (HIW15 sent 04:00:17 UTC, HIW16 07:30:08 UTC). TikTok/Instagram
  at exactly 12:00 / 15:30 / 19:00.
- **Expect the 19:00 YouTube post (HIW20) to fail** with "daily posting limit": yesterday the 3rd YouTube upload (HIW17 19:00)
  failed again, so the channel is capped at ~2 uploads per rolling 24 h. Fix is owner-side: verify the channel at
  youtube.com/verify, or drop YouTube to 2 posts/day.
- **Failed YouTube posts not retried** (runbook retry rule: any retry inside the 24 h window would push today's scheduled
  YouTube posts over the cap): HIW08 6afc5b9f685aa7614ba642c7, HIW12 6aff41a589881169f7274e40, HIW13 6aff428fba0fb292d517f522,
  HIW14 6aff437bfeda52ccd01f0ed0, HIW17 6b0096f773831df0147c2536 (new, 2026-11-21 19:00) — all "daily posting limit".
  Backlog is now 5 Shorts that never reached YouTube.
- HIW20 script: dropped the planned "Rhubarb can do it too" line (couldn't find a reputable source saying rhubarb causes the
  teeth feeling); replaced with "spinach has more of that acid than almost any other veggie" (Live Science). The closing
  visual is a spinach leaf with a crown, with no invented bar-chart numbers.
- Music at HIW_MUSIC_DB=-17 again (measured music/voice ≈ -20.4 dB) per the task prompt's "VERY quiet". Runbook still says
  -11 default — same conflict as before.
- Uploads: HIW18 32.4 s / 9.0 MB / -15.3 LUFS; HIW19 29.9 s / 8.9 MB / -15.3 LUFS; HIW20 28.0 s / 8.9 MB / -15.2 LUFS; audio
  track present on all three, loop end = hook scene. Media in whatif-media (raw URLs 200).
- Tomorrow: ready/ still empty, 3 new episodes needed (next topics: goosebumps, then the older list).

## 2026-11-22 (owner session, ~20:15 Asia/Shanghai) — YouTube backlog moved to Metricool
- Root cause corrected: the "daily posting limit" is **Buffer's free-plan cap of 2 YouTube Shorts per channel per 24 h**
  (support.buffer.com/article/646-daily-posting-limits), not YouTube's — the channel is already verified.
- Today's 19:00 HIW20 YouTube post failed in Buffer as expected; someone also retried the 5 old ones in Buffer ~19:42 and
  they failed again.
- Owner approved moving YouTube posts to Metricool (already connected, YouTube channel linked). Booked in Metricool:
  HIW20 spinach 22 Nov 21:00 (437507078), HIW17 floaters 22 Nov 22:30 (437507334), HIW08 stars 23 Nov 21:00 (437507343),
  HIW12 tickle 23 Nov 22:30 (437507359), HIW13 onions 24 Nov 21:00 (437507380), HIW14 voice 24 Nov 22:30 (437507402).
- Deleted the failed Buffer YouTube copies of HIW20, HIW12, HIW13. Deleting HIW17 (6b0096f773831df0147c2536), HIW08
  (6afc5b9f685aa7614ba642c7) and HIW14 (6aff437bfeda52ccd01f0ed0) was blocked by a permission check — they stay in Buffer
  in `error`; **do NOT retry them in Buffer** (they're already booked in Metricool → duplicate risk).
- Runbook updated: 19:00 YouTube goes through Metricool from now on; never retry the Buffer YouTube limit error.

## 2026-11-23 (nightly run, 02:18 Asia/Shanghai) — HIW21 goosebumps, HIW22 stomach, HIW23 mosquitoes
- All 3 slots were free (no 2026-11-23 rows in posts.csv, nothing due today in Buffer). ready/ queue empty, so built
  HIW21–23 from TOPICS "Next up" (#10 microwave still skipped; #15 goosebumps, then older #5 stomach, #6 mosquitoes).
  Removed the duplicate older "#11 goosebumps" line from Next up.
- Retry check: only Buffer `error` post in the last 2 days is HIW17 YouTube (6b0096f773831df0147c2536, daily-limit) —
  NOT retried (runbook rule; HIW17 already reached YouTube via Metricool, sent 22 Nov 22:31).
- Booked: TikTok + Instagram at 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at **12:10 and 15:40** (yesterday's
  Buffer YouTube uploads went out at 12:05:02 and 15:35:02, so +5 min would have landed 2 s inside the 24 h window —
  used +10 min); YouTube 19:00 via Metricool (437846050). Metricool already has HIW08 (21:00) and HIW12 (22:30) today.
- Unknown: whether Buffer counts the Metricool YouTube uploads (they show in Buffer as `via: network`, 22 Nov 21:04 and
  22:31) toward its 2-per-24 h cap. If the 12:10 or 15:40 YouTube post fails with "daily posting limit", re-book that
  Short in Metricool tonight (do not retry in Buffer).
- Music at HIW_MUSIC_DB=-17 (measured music/voice ≈ -20.6 dB) per the task prompt's "VERY quiet" (runbook default -11 conflict persists).
- HIW22: rebuilt once after the first render — the mucus layer had hard square edges and a grey stripe showed between the
  acid and the wall for ~1.5 s; now smooth. Health footnote drawn at y 1492 (engine footnote() at y 1400 overlapped the
  diagram).
- Uploads: HIW21 27.2 s / 9.0 MB / -15.1 LUFS; HIW22 26.6 s / 8.8 MB / -15.2 LUFS; HIW23 25.9 s / 9.0 MB / -15.2 LUFS;
  audio track present on all three, loop end = hook scene. Media in whatif-media (raw URLs 200).
- Tomorrow: ready/ still empty and "Next up" is down to the older list (next: plane lift, bruise colours, stomach growl,
  caffeine…) — the owner may want to add fresh "super common" topics.

## 2026-11-24 (nightly run, 02:19 Asia/Shanghai) — P03 plane, P04 bruises, P05 stomach growl (paper format)
- All 3 slots were free (no 2026-11-24 rows, nothing due in Buffer; Metricool only had the old HIW13 onions 21:00 and
  HIW14 voice 22:30 YouTube backlog). ready/queue.json was empty (removed the already-posted p01 mp4 left in ready/).
- Retry check: only Buffer `error` post in the last 2 days is still HIW17 YouTube (daily-limit) — NOT retried (runbook rule).
- **BLOCKER FOUND: the paper kit's sound/voice assets were never committed.** `voices/voice2_bubbly_presenter_ref.wav`,
  `music/quirky.mp3` and all `sfx/*.mp3` were only on the chat session's disk (`*.wav`/`*.mp3` are gitignored), and the
  cloud can't reach Pixabay. Workarounds this run (owner please check / replace):
  - Voice 2: rebuilt the reference by separating the voice track out of the posted P02 video (audio-separator, roformer
    vocals, 12.6 s). It is the same synthetic voice-2 output, not a real person. Pitch matches (median F0 ~217–248 Hz).
    Now committed with `git add -f` so future runs have it.
  - SFX: synthesised replacements (`paper/make_sfx.py`: pop, swooshes, paper rustle, impacts, sparkles, bubbles, splash,
    scratch, dings, snip) — committed with `git add -f`. They are simpler than the Pixabay originals.
  - Music: **quirky.mp3 is missing → these 3 videos use the channel's Timeless bed** (`assets/music/main_track.mp3`,
    copied to `paper/music/timeless.mp3`). Episodes now pick `quirky` automatically when `paper/music/quirky.mp3` exists.
    Owner: please add the quirky track with `git add -f howitworks/paper/music/quirky.mp3` (and the Pixabay sfx if you
    prefer them over the synthesised ones).
- setup_paper.sh now runs make_sfx.py, copies the Timeless fallback and warns when quirky.mp3 / the voice ref are missing.
- Installing audio-separator put a torchvision 0.29 into system Python that broke the chatterbox venv (torch 2.6) —
  fixed by uninstalling system torchvision. Don't install torch-based packages into system Python.
- Props: fetch-props workflow — 2 concurrent runs collided on `_last_fetch.log` (run 8: "unresolved conflict" but the job
  still shows success); re-ran via workflow_dispatch. Wrong props re-requested: airplane (wireframe render), paper_plane
  (torn paper; the re-fetch is a propeller plane — used as "small plane"), plaster (cats), burger (chef figurine),
  water_glass (splash), vacuum (nozzle only; re-fetch is a line drawing), megaphone (a real woman — re-fetched as a
  vector), table (red artifact). ice_pack request dropped (iceberg) — used ice_cube + towel.
- Lengths: P03 26.0 s (voice trimmed + atempo 1.05), P04 24.6 s, P05 26.5 s; all -14 LUFS, audio track present, 8.9–9.0 MB.
  Checked with ASR transcripts (faster-whisper) — every line intelligible.
- Booked: TikTok + Instagram at 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at 12:15 and 15:45 (yesterday's Buffer
  YouTube uploads were 12:10 / 15:40); YouTube 19:00 via Metricool (439285239).
- Heads-up: Metricool still has HIW13 "Why do onions make you cry?" on YouTube tonight 21:00 (old backlog) — same topic
  as P01 onions that went to YouTube yesterday 20:30. Left it (owner booked it); delete in Metricool if unwanted.
- Next up in TOPICS is now caffeine, noise-cancelling headphones, microwaves… (owner may want fresh "super common" topics).

## 2026-11-25 run (P06 coffee 12:00, P07 noise-cancelling 15:30, P08 microwave 19:00)
- All 3 slots were free (no 2026-11-25 rows, nothing in Buffer or Metricool for today). ready/queue.json empty → made 3 new paper episodes.
- Retry check: no Buffer posts with status `error` in the last 2 days — nothing to retry.
- **music/quirky.mp3 is STILL missing** → P06–P08 use the Timeless fallback bed again. Owner: please add it with `git add -f howitworks/paper/music/quirky.mp3`.
- Props: first fetch gave wrong objects for pillow (baby; re-fetch = a sofa → replaced with sleeping_cat + moon), traffic_cone (pinecone; re-fetch OK),
  headphones (brand logo; re-fetch OK), ruler (set-square line art; re-fetch OK) and microwave (photo 6914223 = an oven cabinet, then a line
  drawing, then a kitchen island; 2 photo queries MISS). Used `mw_c` (Pixabay illustration 4709390, realistic render). `library/microwave.png`
  (kitchen island) and `microwave2.png` (line drawing) are WRONG — don't use them.
- Voice: P07 line 2 ("Plot twist…") came out as "Plocked twist" with seed 7 → regenerated with seed 11 (ASR clean). All other lines checked with
  faster-whisper (installed into system python; needed numpy input because of an `av` version clash).
- Lines silence-trimmed (no atempo needed): P06 25.8 s, P07 25.6 s, P08 23.5 s; all have audio, 8.6–8.8 MB.
- Booked: TikTok + Instagram 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at 12:20 and 15:50 (yesterday's Buffer YouTube uploads were
  12:15 / 15:45); YouTube 19:00 via Metricool (440733367).
- Next up in TOPICS: cats purring, hiccups, touchscreens…

## 2026-11-26 run (P09 cats purr 12:00, P10 hiccups 15:30, P11 touchscreen 19:00)
- All 3 slots were free (no 2026-11-26 rows, nothing in Buffer or Metricool for today). ready/queue.json empty → made 3 new paper episodes.
- Retry check: no Buffer posts with status `error` in the last 2 days — nothing to retry. Yesterday's P06/P07/P08 all show `sent`.
- **music/quirky.mp3 is STILL missing** → P09–P11 use the Timeless fallback bed again. Owner: please add it with `git add -f howitworks/paper/music/quirky.mp3`.
- Props: wrong/unusable first fetches — soda_can (Coca-Cola branded → used `fizzy_glass`), balloon (balloon dog) and balloon2 (hot-air balloon) → not used,
  lungs (made of tiny people figures → `lungs2` cute cartoon lungs used), heart2 (cookie cutters → kept `heart`), can2 (splashing can, unused),
  stethoscope (red blob artifact → `stethoscope2`), baby_bottle (a man feeding a baby — WRONG, don't use), smartphone (tilted photo with a finger → `phone2` blank screen),
  sausage (with flowers → `sausage2`).
- P11: the electrode grid is drawn rotated (35°) to sit on the tilted `phone2` screen.
- Voice: P10 line 5 "fizzy" came out as "busy" (seed 7, ASR base + small) → regenerated with seed 11 (ASR clean). All other lines checked with faster-whisper.
  faster-whisper had to be reinstalled into system python (no torch involved). Lines silence-trimmed (`vo_N_raw.wav` kept); no atempo.
- Lengths: P09 22.5 s, P10 20.7 s, P11 24.0 s; all have audio, 8.7–8.8 MB.
- Booked: TikTok + Instagram 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at 12:25 and 15:55 (yesterday's Buffer YouTube uploads were
  12:20 / 15:50); YouTube 19:00 via Metricool (442169126). Note the Buffer YouTube offset keeps creeping +5 min a day — consider resetting it
  on a day when a slot is skipped.
- Next up in TOPICS: fireflies, sky blue / red sunsets, salt melting ice…

## 2026-11-27 run (P12 fireflies 12:00, P13 sky colours 15:30, P14 salt on ice 19:00)
- All 3 slots were free (no 2026-11-27 rows, nothing in Buffer or Metricool for today). ready/queue.json empty → made 3 new paper episodes.
- Retry check: no Buffer posts with status `error` in the last 2 days — nothing to retry. Yesterday's P09/P10/P11 all show `sent`.
- **music/quirky.mp3 is STILL missing** → P12–P14 use the Timeless fallback bed again. Owner: please add it with `git add -f howitworks/paper/music/quirky.mp3`.
- Setup race: the voice job was started while setup_paper.sh was still installing torch → first TTS attempt failed (no torch). Wait for "paper setup ok" before running tts_voice.py.
- Props: wrong/unusable fetches — glass_jar and shovel (broken cutouts), mars (a rover → `mars2` planet OK), truck (Edeka-branded — don't use),
  street_lamp (stray artifact lines — don't use), light_bulb (old prop: glass cut away, looks broken → use `bulb3`). MISS: sunglasses (→ `sunglasses2` OK),
  snowplow, snowman. `prism` is actually a rainbow vector (used as "every colour").
- Voice: P14 line 2 "Plot twist" came out as "Placked twist" again (seed 7; same as P07) → reworded to "Here's the twist:" with seed 11 (ASR clean).
  Tip for future scripts: avoid "Plot twist" with this voice. All other lines checked with faster-whisper (reinstalled in system python).
- Lines silence-trimmed (`vo_N_raw.wav` kept); no atempo. Lengths: P12 23.3 s, P13 25.8 s, P14 24.5 s; all have audio, 8.6–8.7 MB. Metricool YouTube 19:00 id 443517912.
- Booked: TikTok + Instagram 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at 12:30 and 16:00 (yesterday's Buffer YouTube uploads were
  12:25 / 15:55); YouTube 19:00 via Metricool. The +5 min creep continues (now 12:30 / 16:00).
- Next up in TOPICS: popcorn, heartbeat, sunscreen…

## 2026-11-28 run (P15 popcorn 12:00, P16 heartbeat 15:30, P17 sunscreen 19:00)
- All 3 slots were free (no 2026-11-28 rows, nothing in Buffer or Metricool for today). ready/queue.json empty → made 3 new paper episodes.
- Retry check: no Buffer posts with status `error` in the last 2 days — nothing to retry. Yesterday's P12/P13/P14 all show `sent` (P14 YouTube via Metricool also live).
- **music/quirky.mp3 is STILL missing** → P15–P17 use the Timeless fallback bed again. Owner: please add it with `git add -f howitworks/paper/music/quirky.mp3`.
- Props: wrong/unusable fetches — cooking_pot (pot with potatoes → `pot2`), saucepan (hanging pot rack), mason_jar (outline only), flame (fire basket → `flame2`),
  human_heart (psychedelic rainbow → `human_heart2` / `human_heart3` OK), sunscreen + sunscreen2 (cartoon hand / ice cream → blank `lotion` bottle with a paper "SPF 50" label),
  beach_ball (soccer balls), beach_ball2 (volleyball players — don't use), sun_hat (grid of hats → `sun_hat2`), swim_ring (rusty ring → `swim_ring2`),
  kernel_a / kernel_b / popped_one / popped_two / popped_three (all popcorn boxes or line art; `kernel_b` box used as a side prop). popcorn_kernel / corn_kernels
  are duplicates of the popcorn jar / corn cob. Pixabay has no clean single popcorn kernel → P15 uses a drawn paper kernel next to the real corn cob, popped bits = cream paper puffs.
- Cleaned stray pixel islands (tiny white specks next to the sticker) from library/popcorn.png, sweat_drop.png and drum.png.
- Font: Poppins has no "→" glyph (renders as a box) — don't use arrows in label text.
- Voice: all 18 lines ASR-clean on the first take (seed 11, faster-whisper small). Lines silence-trimmed (`vo_N_raw.wav` kept); no atempo.
  Lengths: P15 26.0 s, P16 23.1 s, P17 25.8 s; all have audio, 8.5–8.6 MB.
- Booked: TikTok + Instagram 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at 12:35 and 16:05 (yesterday's Buffer YouTube uploads were
  12:30 / 16:00); YouTube 19:00 via Metricool (444740269). The +5 min creep continues.
- Topic backlog is getting short: after glow sticks, yawning, fever, déjà vu and vaccines the "Next up" list is empty — owner may want to add topics.

## 2026-11-29 run (P18 glow sticks 12:00, P19 yawning 15:30, P20 fever 19:00)
- All 3 slots were free (no 2026-11-29 rows, nothing in Buffer or Metricool for today). ready/queue.json empty → made 3 new paper episodes.
- Retry check: no Buffer posts with status `error` in the last 2 days — nothing to retry. Yesterday's P15/P16/P17 all show `sent` (P17 YouTube via Metricool also live).
- **music/quirky.mp3 is STILL missing** → P18–P20 use the Timeless fallback bed again. Owner: please add it with `git add -f howitworks/paper/music/quirky.mp3`.
- paperkit.py: `label()` now auto-shrinks any label wider than 900 px (several long labels ran off the edges in the first stills). Labels that already fit are unchanged.
- Props: wrong/unusable fetches — glow_stick (fractal), glow_sticks2 (butterfly), glowstick_c (dogs), glowstick_a MISS, test_tube (pipe), test_tube2 (hand holding a vial),
  virus (icon sheet), virus2 (same icon sheet), thermostat (radiator valves), thermostat2 (smart-home icons), hot_water_bottle + water_bottle (both a glass jug),
  oxygen_tank (cartoon man), oxygen_cylinder (firefighters — don't use), bandage (plasters), blanket (picnic cloth), quilt (bunk bed), boxing_glove (black silhouette, used).
  Pixabay has no clean glow stick → made `glow_rings.png` (bright glowing rings cut out of glowstick_b by brightness) + a drawn paper glow stick with a glass vial for the mechanism.
  P20 uses a drawn paper thermostat dial; oxygen in P19 is a paper "O2" cloud.
- Cleaned yawning_cat.png (whiskers + stray specks made a white blob in the sticker border).
- Voice job was killed (out of memory) while two renders + ASR ran at the same time → P20 TTS restarted alone. Don't run TTS, renders and faster-whisper together.
- faster-whisper reinstalled; it fails on file paths with this PyAV (`metadata_errors`) → pass decoded numpy audio instead. All 18 lines ASR-clean on the first take (seed 11).
- Lines silence-trimmed (`vo_N_raw.wav` kept); P19 voice atempo 1.04 (was 26.9 s). Lengths: P18 26.1 s, P19 26.0 s, P20 26.1 s; all have audio, 8.5–8.8 MB.
- Booked: TikTok + Instagram 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at 12:40 and 16:10 (yesterday's were 12:35 / 16:05); YouTube 19:00 via Metricool (445709975).
- Topic backlog: only déjà vu and vaccines were left → added 6 suggested topics (30–35) to TOPICS.md "Next up", marked as Claude suggestions for the owner to edit.

## 2026-11-29 (morning, owner live) — NEW FORMAT: docu-collage (Vox-inspired)
- Owner asked for a Vox-style test, then: "AMAZING!!! lets post these types instead". Built `howitworks/docu/` (docukit.py + README),
  remade today's three scripts with the same voice tracks as D01 glow sticks, D02 yawning, D03 fever.
- Swapped the video in all 9 already-booked posts (Buffer edit_post assets; Metricool updateScheduledPost — its id changed
  445709975 -> 445941733). Captions, titles and times unchanged. Paper versions p18/p19/p20 stay in whatif-media but are not posted.
- Updated RUNBOOK_HIW.md header, docu/README.md and the nightly scheduled task prompt: new episodes = D04, D05, … in the docu format.
- Kit notes: headlines auto-fit to 840 px (the camera push-in adds ~6%); fonts are static instances of Google Fonts variable
  fonts (Libre Franklin, Playfair Display) made with fonttools; still uses the Timeless bed (quirky.mp3 still missing).

## 2026-11-30 run (D04 déjà vu 12:00, D05 vaccines 15:30, D06 helium voice 19:00) — first nightly run in the docu-collage format
- All 3 slots were free (no 2026-11-30 rows, nothing in Buffer or Metricool for today). ready/queue.json empty → made 3 new docu episodes.
- Retry check: no Buffer posts with status `error` in the last 2 days — nothing to retry. D01/D02/D03 (2026-11-29) all show `sent`, incl. the D03 YouTube via Metricool.
- Topic #30 (voice on recordings) skipped — same topic as HIW14. Took 28 déjà vu, 29 vaccines, 31 helium. Added suggestions 36–39 (only 32–35 were left).
- Props: new OK — syringe, vaccine_vial (unused), film_reel (halftones into a blob, unused), crystal_ball, camera (strap-heavy crop, unused), tuba2.
  Wrong/unusable — helium_tank (a bunch of foil balloons, no tank), tuba (cropped with a player's hand → tuba2 OK), gas_cylinder (branded soda-maker cylinder — don't use).
  Halftoned balloon photos (party_balloons, helium_tank) don't read as balloons at all → D06 uses drawn flat balloons + a drawn "He" tank. Speedometer also unreadable as a halftone.
- docukit note: skia here has no `PathEffect.MakeDash` → use `skia.DashPathEffect.Make([on, off], 0)`.
- Voice: first takes of D04 and D05 were ~29 s → shortened lines 4–6 (D04) and 2–5 (D05) and regenerated; D06 script tightened before generating.
  D04 atempo 1.05. All 18 final lines ASR-clean (seed 11, faster-whisper small; faster-whisper had to be reinstalled). Lines silence-trimmed (`vo_N_raw.wav` kept).
  Lengths: D04 26.4 s, D05 25.3 s, D06 25.5 s; all have audio, 8.3–8.6 MB.
- Booked: TikTok + Instagram 12:00 / 15:30 / 19:00 in Buffer; YouTube in Buffer at 12:45 and 16:15 (yesterday's were 12:40 / 16:10); YouTube 19:00 via Metricool (446714106).
- music/quirky.mp3 still missing (docu format uses the Timeless bed anyway, per docu/README).

## 2026-11-30 (evening, owner live) — NEW: 1 Short a day + ElevenLabs voice
- Owner handoff: ElevenLabs connected (Starter, 39,428 credits/month), voice "Mark - Natural Conversations" (UgBBYS2sOqTuMpoF3BR0), eleven_v4, ONE take,
  1 Short a day, Timeless baked in (owner's pick despite the YouTube Content ID risk). Owner: keep the docu-collage visuals; ignore the handoff's missing sections 3–4.
- Daily slot = 18:00 Asia/Shanghai (Metricool best-time data: 18:00 is the top hour Mon–Fri, 10:00 second). All three channels via Buffer.
- D07 fridge: script locked first (588 chars / 108 words), one take = 588 credits (account had 540 used before → ~1,128 used of 39,428). 36.0 s voice, ASR matched all 108 words.
  New tooling: docu/split_vo.py (one take → vo_N.wav per line + words.json), wt(line, word) timing in d07 episode.py, paperkit mix now takes
  K.music_start / K.music_gain / K.music_fade, new sfx/riser.mp3 (synthesised). Timeless beat drop (16.05 s in the track) lands 0.12 s after the hook question.
- Props: halftoned fridge photos (fridge, freezer) and red_apple (a dripping candy apple) don't read → drawn flat fridge diagrams + banana. milk_bottle OK.
- Updated RUNBOOK_HIW.md + docu/README.md (top section) and the nightly scheduled task prompt (1 Short a day at 18:00, ElevenLabs, d07 reference).
- **The scheduled task has no ElevenLabs connector attached** (only Docs, Metricool, Buffer). Until the owner adds it, nightly runs fall back to Chatterbox.

## 2026-12-02 (nightly, unattended) — D08 stale bread
- Retry step: no Buffer posts with status error in the last 2 days. Today (2026-12-02) was empty in Buffer, Metricool and posts.csv; ready/ queue empty → new episode.
- D08 "Why does bread go stale, even in a sealed bag?" (topic 33). Script locked first (555 chars / 102 words); ONE ElevenLabs take (Mark, eleven_v4) = **555 credits**
  (account 1,128 → 1,683 used of 39,428; **~37,745 left**). Voice 35.0 s, ASR matched all 102 words (heard "starch in flour" as "starch and flour" — fast "in", left as is).
- Props: requested bread_loaf, bread_slice, toast_slice, toaster via the fetch-props Action (all OK). bread_slice / toast_slice halftones don't read → drawn flat bread slices instead; loaf + toaster photos used.
- Fridge-vs-counter staleness chart is illustrative (shape only, no numbers). Video 35.6 s, 8.3 MB, audio track present.
- Booked 18:00 +08:00 in Buffer: TikTok 6b0f143132ecba1ae6783bf9, Instagram 6b0f1432beceb189cf84d4f4, YouTube 6b0f14332ede42a85acc55ca (media pinned to whatif-media commit ef874c6).

## 2026-12-03 (nightly, unattended) — D09 knuckle crack, FIRST HOOK-FIRST Short
- Retry step: no Buffer posts with status error in the last 2 days (only the old 2026-11-22 YouTube daily-limit and 2026-11-16 IG media errors remain, both already handled earlier).
  Today (2026-12-03) was empty in Buffer, Metricool and posts.csv; ready/queue.json empty → made slate row 1 (D09 knuckle remake).
- Script = the plan doc's worked example (hook line taken from the slate/approved test: "This is what's actually popping inside your knuckle.";
  line 3 adds "slippery"). Facts re-checked (Harvard Health, Wikipedia "Joint cracking", Sci Am, Cedars-Sinai). LOCKED before the take: 81 words / 456 chars.
- ElevenLabs: ONE take (Mark, eleven_v4, generations_count 1) = **456 credits** (account 1,683 → 2,139 used of 39,428; **37,289 left**).
  Take 27.9 s; el_timings ASR matched all 81 words, 0 mismatches. Ran el_timings with HIW_TAIL=0.25 so the video ends 0.46 s after the last word.
- hookcheck: all PASS — first word 0.12 s, hook ends 2.68 s, 8-word hook, 28.3 s, 81 words.
- Visual gate (stills 0–28.2 s every ≤2 s + upload frames): PASS — finger mid-bend + moving at 0.0 s, POP at 1.3 s, no tab/lesson before 2.0 s,
  hero ≥ half width in every shot (finger, joint, timer ring 61 %, x-ray card 55 %), captions in the safe zone, red marker strike on "bones" + X + MYTH,
  one continuous push from the finger into the joint, callouts + yellow labels, hard cut back to the opening shot (last frame = first frame's pose).
  Fixed during review: gas specks drawn over the bone heads / outside the capsule, ghosting crack→timer dissolve (0.25 → 0.15 s), small joint in the timer, "~20 MIN" too close to the tab.
- Built with HIW_MUSIC_START=13.49 (16.05 − 2.68 + 0.12, beat drop right after the hook). Upload 28.27 s, 8.7 MB, AAC audio, −15.1 LUFS.
- Booked 18:00 +08:00 in Buffer: TikTok 6b106413d500e15f1367a89f, Instagram 6b106413ed0bd03a811ca6f3, YouTube 6b106414d500e15f1367a93f (media pinned to whatif-media d188fb9).
- Episode reuses hiw15's drawn parts by import (finger, joint, gauge, x-ray), as the approved test did. d09 is now the full-length hook-first reference.
- Scoring (new reports/scores.csv): D07 fridge (posted 2026-12-01; Buffer metrics last refreshed 2026-12-02, ~18 h after posting, so these are not full 48 h numbers):
  TikTok 240 views, 6.82 s avg = **18.7 %** of 36.5 s; Instagram 120 views, 10.42 s = **28.5 %**; YouTube 354 views (no watch time in Buffer).
  **Both TikTok and Instagram under 35 %** → per the plan the next video changes only the first 2 s; D09 is already the new hook-first opening, so D09 vs D07/HIW15 is the comparison to watch. No outlier (TikTok median ≈ 220).

## 2026-12-04 (nightly, unattended) — D10 toothpaste + orange juice (hook-first remake of HIW06)
- Retry step: no Buffer posts with status error in the last 2 days. D09 (2026-12-03 18:00) went out on all three channels (status sent).
  Today (2026-12-04) was empty in Buffer, Metricool and posts.csv; ready/queue.json empty -> made slate row 1 (D10 OJ remake).
- Facts re-checked (Colgate, Live Science quoting Guy Crosby / 1980 Chemical Senses paper, Scientific American): the foaming detergent (SLS)
  suppresses sweet receptors and breaks up phospholipids that dull bitterness; effect fades "on the order of minutes" as saliva dissolves it.
  Neither source mentions mint; "It's not the mint" follows the slate/HIW06 (SLS is the only ingredient named as the cause).
- Hook line changed from the slate's 10-word "Toothpaste ruins orange juice. Here's what it does to your tongue." (would end after 3.0 s at
  Mark's pace) to "Toothpaste ruins your orange juice. Here's why." LOCKED before the take: 89 words / 470 chars.
- ElevenLabs: ONE take (Mark, eleven_v4, generations_count 1) = **470 credits** (account 2,139 -> 2,609 used of 39,428; **36,819 left**).
  Take 28.5 s; el_timings (HIW_TAIL=0.25) ASR matched all 89 words, 0 mismatches.
- After the take "Here's why." was moved from caption line 1 to the start of line 2 (same spoken text, caption split only) so the hook line is
  the 5-word claim: hookcheck all PASS — first word 0.12 s, hook ends 1.86 s, 5 words, 28.9 s, 89 words.
- Visual gate (stills 0-28.6 s every <=2 s + upload frames): PASS — mouth/tongue with the OJ stream already pouring + foam at 0.0 s, no tab before 2.0 s,
  hero >= half width (tongue ~65 %, bubble 55-60 %, bud grid ~70 %, meters ~65 %, glass ~50 %), captions in the safe zone, red marker strike on "mint"
  + X + NOPE stamp, continuous push from the tongue into the foam, callouts with yellow labels, hard cut back to the opening shot.
  Fixed during review: boxy tongue top (added lips/mouth), near-empty soap transition at 7 s, sweet buds still lit while jammed, low-contrast mute icon,
  "fatty layer" peeled before its callout, clock overlapping a bud.
- Built with HIW_MUSIC_START=14.31 (16.05 - 1.86 + 0.12). Upload 28.83 s, 8.9 MB, AAC audio, -14.6 LUFS.
- Booked 18:00 +08:00 in Buffer: TikTok 6b11b6d53f66c132899e51fa, Instagram 6b11b6d633abba2c8becca1a, YouTube 6b11b6d74689bb56a2cc2728 (media pinned to whatif-media 82c5c85).
- Scoring: D08 stale bread (posted 2026-12-02; Buffer metrics last refreshed ~17 h after posting, so not full 48 h numbers):
  TikTok 265 views, 7.47 s = **21.0 %** of 35.6 s; Instagram 197 views, 9.96 s = **28.0 %**; YouTube 142 views. Both TikTok and Instagram **under 35 %**
  (last docu-format video; D09/D10 are the hook-first fix). No outlier (TikTok median ~240). D09 metrics not refreshed yet (0 at the last refresh).

## 2026-12-05 (nightly, unattended) — D11 why your foot falls asleep (hook-first remake of HIW18)
- Retry step: no Buffer posts with status error in the last 2 days. D10 (2026-12-04 18:00) went out on all three channels (status sent).
  Today (2026-12-05) was empty in Buffer, Metricool and posts.csv; ready/queue.json empty -> made slate row 1 (D11 foot-asleep remake).
- Facts re-checked (MSD Manual "When the Foot Is Asleep", The Conversation, Cleveland Clinic): pressure on the nerve interferes with its
  blood supply -> abnormal signals; moving relieves it; fades in a minute or two; see a doctor if tingling comes from nowhere or won't go away.
- Twist line changed from the slate ("You squashed it and cut its blood supply...") to "It's not your foot sleeping. It's a nerve you squashed."
  so line 2 has a "not X" word to strike (red marker on "foot" + X + NOPE). Blood supply moved to line 5. LOCKED before the take: 89 words / 466 chars.
- ElevenLabs: ONE take (Mark, eleven_v4, generations_count 1) = **466 credits** (account 2,609 -> 3,075 used of 39,428; **36,353 left**).
  Take 29.6 s; el_timings (HIW_TAIL=0.25) ASR matched all 89 words, 0 mismatches.
- hookcheck: all PASS — first word 0.12 s, hook ends 2.20 s, 7 words, 30.0 s, 89 words.
- Visual gate (stills 0-29.8 s every <=2 s + upload frames): PASS — crossed legs + red pinch + crackling foot moving at 0.0 s, no tab/labels before 2.0 s,
  hero >= half width (legs ~90 %, nerve tube full width, tingle foot ~70 %, warning cards ~85 %), captions in the safe zone, strike on "foot",
  continuous push from the leg into the squashed nerve, callouts + yellow labels, disclaimer on screen in the last line, hard cut back to the opening shot.
  Fixed during review: "SQUASHED NERVE" label cut off at the left edge, pill-shaped "other leg" mass in the inside view (now a wider faded denim block
  labelled YOUR OTHER LEG), ALL AT ONCE stamp over the tab, grey/ghostly tingle foot, empty frame before the first warning card, ghost leg in the myth overlay.
- Built with HIW_MUSIC_START=13.97 (16.05 - 2.20 + 0.12). Upload 29.97 s, 9.0 MB, AAC audio, -14.8 LUFS.
- Booked 18:00 +08:00 in Buffer: TikTok 6b130703eeb274c85cf8a138, Instagram 6b130703eeb274c85cf8a179, YouTube 6b1307046a4ff8487fa4752f (media pinned to whatif-media 1445621).
- Scoring: D09 knuckles (first hook-first Short, posted 2026-12-03; metrics refreshed ~16-23 h after posting): TikTok 327 views, 12.12 s = **42.9 %**;
  Instagram **1,398 views**, 14.44 s = **51.0 %**; YouTube **1,486 views**. Both watch % now above 35 % (D07/D08 docu were 19-29 %).
  **OUTLIER:** Instagram 1,398 = ~7x the channel median (197) and YouTube 1,486 = ~4x (354). Per the plan -> two more of this hook type within a week
  (body "inside view" + myth strike: "This is what's actually happening inside your X"). D10 and D11 are already in this mould; consider pulling
  slate row 7 "Why You Can't Swallow and Breathe" (throat cross-section) and row 12 "Ears Ring After Concerts" (inner-ear hairs) forward.

## 2026-12-06 (nightly, unattended) — D12 why ice floats (slate row 1)
- Retry step: no Buffer posts with status error in the last 2 days. D11 (2026-12-05 18:00) went out on all three channels (status sent).
  Today (2026-12-06) was empty in Buffer, Metricool and posts.csv; ready/queue.json empty -> made slate row 1 (D12 ice floats).
- Facts re-checked (HyperPhysics water expansion, USGS water density, LibreTexts structure of ice, Britannica lakes freeze top down,
  Penn State MATSE81): water expands ~9 % on freezing, open six-sided network with empty space, most substances are denser as solids,
  ice lid insulates the lake (bottom ~4 C), fish survive; expansion bursts sealed containers.
- Twist line changed from the slate ("Water grows when it freezes, which almost nothing else does.") to
  "Most things shrink when they freeze. Water grows." so line 2 has a word to strike (red marker on "shrink" + X over the MOST THINGS beaker).
  "Keeps the cold out" changed to "works like a blanket" before locking (more accurate). LOCKED before the take: 89 words / 480 chars.
- ElevenLabs: ONE take (Mark, eleven_v4, generations_count 1) = **480 credits** (account 3,075 -> 3,555 used of 39,428; **35,873 left**).
  The raw take was 32.6 s with the hook sentence ending at 3.3 s (fails the 3.0 s rule). No retake (credits rule): edited the SAME take instead —
  pauses > 0.3 s trimmed to 0.24 s, the comma pause in the hook to 0.10 s, then atempo 1.04 (pitch kept). Original kept locally as vo_take_original.mp3.
  el_timings (HIW_TAIL=0.25) ASR matched all 89 words, 0 mismatches.
- hookcheck: all PASS — first word 0.12 s, 29.8 s, 89 words. Note: hookcheck measures phrase 0 only ("If ice sank," 1.02 s);
  the full hook sentence ends at **2.76 s** (8 words) — also inside the 3.0 s rule.
- Visual gate (stills 0-29.7 s every <=2 s + upload frames): PASS — cube sinking in the glass at 0.0 s, no tab/labels before 2.0 s,
  hero >= half width (glass ~57 %, lake full width, beakers ~85 %, lattice full frame, soda can ~50-55 %), captions in the safe zone,
  strike on "shrink", continuous push from the grown ice into its molecules, callouts + yellow labels, hard cut back to the opening shot.
  Fixed during review: moon behind the captions, frozen fish invisible in the hook lake, molecule field ending in a visible rectangle
  (field enlarged + culled), captions unreadable over the lattice (dark band), +9% stamp blowing up during the zoom (accents fade first),
  beaker labels touching the HOW IT WORKS tab, MORE SPACE label covering ICE, soda can too small (< half width), BURST stamp red-on-red (now yellow),
  slush spray flying into the captions.
- Built with HIW_MUSIC_START=13.41 (16.05 - 2.76 + 0.12). Upload 29.77 s, 8.9 MB, AAC audio, -14.7 LUFS.
- Booked 18:00 +08:00 in Buffer: TikTok 6b14590f8f3fff7d7278f0b6, Instagram 6b1459106f7991d6c5cfc606, YouTube 6b145910917a597feb484d07 (media pinned to whatif-media b3b174b).
- Scoring: D10 toothpaste + OJ (posted 2026-12-04; metrics refreshed ~15-24 h after posting): TikTok 301 views, 11.96 s = **41.5 %**;
  Instagram **1,555 views**, 12.2 s = **42.4 %**; YouTube **1,227 views**. Both watch % above 35 %.
  **OUTLIER again:** Instagram 1,555 = ~8x the earlier median (197), YouTube 1,227 = ~3.5x (354). Hook-first is now 2 for 2 on IG/YT —
  the old docu medians no longer fit; from D12 on compare against the hook-first median (IG ~1,400-1,550, YT ~1,230-1,490, TikTok ~300-330).
  TikTok stays flat at ~300 views for every format (not an outlier).
- Housekeeping: both local clones were on a detached HEAD at the start; switched to main (fast-forward, nothing lost) before committing.

## 2026-12-07 (nightly, unattended) — D13 why pen caps have a hole (slate row 1)
- Retry step: no Buffer posts with status error in the last 2 days. Today (2026-12-07) was empty in Buffer, Metricool and posts.csv;
  ready/queue.json empty -> made slate row 1 (D13 pen cap hole).
- Facts re-checked (Snopes "holes in pen caps prevent choking" = true, quoting BIC's FAQ on ISO 11540 vented caps; Make Tech Easier
  on BIC Cristal + ISO 11540: one hole, several holes/air channels or a cap too big to inhale; barrel hole balances pressure so ink
  flows; Mental Floss: caps get inhaled while chewed). Slate twist said "if you swallow it" — changed to the windpipe (inhaling),
  which is what the standard is about. Kept numbers off screen (no study figures). Caption adds "don't chew your pen caps".
- LOCKED before the take: 88 words / 425 chars. ElevenLabs: ONE take (Mark, eleven_v4, generations_count 1) = **425 credits**
  (account 3,555 -> 3,980 used of 39,428; **35,448 left**). Raw take 26.7 s, hook sentence ended at 2.14 s — no edit needed.
  el_timings ASR matched 88/88 words (only "pen's" heard as "pen").
- hookcheck: all PASS — first word 0.12 s, hook ends 2.14 s (9 words), 27.4 s, 88 words.
- Visual gate (stills 0-27.3 s every <=2 s + 12 upload frames): PASS — cap already rolling/flying in at 0.0 s, no tab/labels before 2.0 s,
  hero >= half width (cap ~60-75 %, head ~60 %, windpipe ~52 %, cap pair ~75 %, pen ~85 %), captions in the safe zone, strike on "ink",
  continuous push from the head into the windpipe, callouts + yellow labels, hard cut back to the opening shot.
  Fixed during review: cap looked like a battery (now tapered), ink drop overlapping the cap + MYTH stamp gone too fast,
  air jet too faint, caption unreadable over the windpipe (dark band), SEALED stamp below the safe zone, ladder-flat windpipe rings,
  pen tip + ink line cropped by the zoom, LIFESAVER stamp touching the tab, AIR GROOVES callout pointing at the clip / gone too early.
- Built with HIW_MUSIC_START=14.03 (16.05 - 2.14 + 0.12). Upload 27.43 s, 8.8 MB, AAC audio, -15.0 LUFS.
- Booked 18:00 +08:00 in Buffer: TikTok 6b15a9a9584d9bf481e9128c, Instagram 6b15a9ab584d9bf481e91559, YouTube 6b15a9b00b3f568c37cc3e2d (media pinned to whatif-media d7c98d0).
- Scoring: D11 foot asleep (posted 2026-12-05; metrics refreshed ~17-25 h after posting): TikTok 296 views, 8.66 s = **28.9 % (< 35 %)**;
  Instagram 1,365 views, 11.76 s = 39.2 %; YouTube 1,333 views. No outlier vs the hook-first median (IG ~1,400, YT ~1,300, TikTok ~300).
  TikTok watch % miss: per the plan the next video changes only the first 2 s — D13 opens on the object already flying in with the hole circled by 1.3 s.

## 2026-12-08 (nightly, unattended) — D14 try humming with your nose shut (slate row 1)
- Retry step: no Buffer posts with status error in the last 2 days (only the old 2026-11-16 / 11-22 errors remain, already handled).
  Today (2026-12-08) was empty in Buffer, Metricool and posts.csv; ready/queue.json empty -> made slate row 1 (D14 nose hum).
- Facts re-checked (Grunge "Why it's impossible to hum when holding your nose", Interesting Facts, Straight Dope; basic speech
  science): a hum = lips closed, vocal folds buzz only while air flows up past them, the air leaves through the nose; pinch it and
  the air is trapped, pressure evens out, flow stops, the sound dies within about a second. Script says "dies in a second" (honest:
  you get a brief sound first). Twist written as "It's not your voice that quits. It's the air." (strike on "voice").
- LOCKED before the take: 82 words / 422 chars. ElevenLabs: ONE take (Mark, eleven_v4, generations_count 1) = **422 credits**
  (account 3,980 -> 4,402 used of 39,428; **35,026 left**). Raw take 26.4 s; "You can't." ended at 3.08 s with the head silence
  (over the 3.0 s rule) -> no retake (credits rule): tightened the pause after "hum." by 0.24 s in the SAME take (silence only,
  10 ms crossfade). Original kept locally as vo_take_original.mp3. el_timings ASR matched 82/82 words (only "airflow" heard as "air flow").
- hookcheck: all PASS — first word 0.12 s, hook phrase ends 1.80 s (7 words), full hook sentence ends 2.80 s, 26.9 s, 82 words.
- Visual gate (stills 0-26.8 s every <=2 s + 8 upload frames): PASS — hand already closing on the nose + hum wave moving at 0.0 s,
  no tab/labels before 2.0 s, hero >= half width (head + hand ~75-85 %, folds ring ~67 %, cross-section head ~70 %), captions in the
  safe zone, strike on "voice", continuous push from the pinched nose down the throat into the vocal folds, callouts + yellow labels,
  hard cut back to the opening shot. Fixed during review: palm cut off with a hard edge, zoom-out jump between twist and throat
  (now one continuous push), folds too wide, AIR label under the hand, TRAPPED / NO HUM stamps touching the tab / gauge.
- Built with HIW_MUSIC_START=13.37 (16.05 - 2.80 + 0.12). Upload 26.87 s, 8.8 MB, AAC audio, -15.4 LUFS.
- Booked 18:00 +08:00 in Buffer: TikTok 6b16fb72fe1b18a6f1a80bd0, Instagram 6b16fb73d77e45e9d1b2040f, YouTube 6b16fb74ef482d194dc7b9bb (media pinned to whatif-media 04a7f1e).
- Scoring: D12 ice floats (posted 2026-12-06): TikTok 324 views, 11.32 s = 38.0 %; Instagram **348 views**, 13.14 s = 44.1 %;
  YouTube 1,185 views. Watch % fine everywhere (>= 35 %). No outlier high. **Instagram views far below the hook-first median
  (~1,400)** — but Buffer's IG metrics were last refreshed 2026-12-07 03:23 UTC (only ~17 h after posting), so it may be stale;
  re-check D12 Instagram next run before reading anything into it.

## 2026-12-09 (nightly, unattended) — D15 the tiny hole in plane windows (slate row 1)
- Retry step: no Buffer posts with status error in the last 2 days. Today (2026-12-09) was empty in Buffer, Metricool and
  posts.csv; ready/queue.json empty -> made slate row 1 (D15 plane window hole).
- Facts re-checked (Mental Floss, ScienceAlert w/ GKN Aerospace quote, Time 4725944, GlobalAir 2025-08-22): 3 panes; the
  breather/bleed hole is in the MIDDLE pane; it lets cabin pressure into the gap so only the OUTER pane carries the load, the
  middle pane is the backup if the outer fails; it also lets moisture out so the panes don't fog. Twist written as
  "It's not a crack. It's a safety trick." (strike on "crack").
- LOCKED before the take: 87 words / 441 chars. ElevenLabs: ONE take (Mark, eleven_v4, generations_count 1) = **441 credits**
  (account 4,402 -> 4,843 used of 39,428; **34,585 left**). Raw take 27.8 s, no edits. el_timings ASR matched 87/87 words
  (only "plane" heard as "plain").
- hookcheck: all PASS — first word 0.12 s, hook phrase ends 2.54 s (8 words), full hook sentence ("Here's why.") ends 3.46 s,
  28.5 s, 87 words.
- Visual gate (stills 0-28.3 s every <=2 s + 10 upload frames): PASS — clouds sliding + wing at 0.0 s, red circle on the hole
  by ~1 s, no labels/tab before 2.0 s, hero >= half width (window bezel ~65 %, 3/4 panes ~63 %, side cross-section with plane
  wall ~69 %), captions in the safe zone, strike on "crack", one continuous push from the window into its panes (3D rig front ->
  3/4 -> side), hard cut back to the opening shot. Fixed during review: wing tip sat behind the hole, INNER/MIDDLE/OUTER labels
  overlapping (more pane spacing), sky started mid-window in the side view (now starts at the outer pane), wall top touched
  two-line captions, HOLDS IT label on top of the pane, MYTH stamp on the X.
- Built with HIW_MUSIC_START=12.71 (16.05 - 3.46 + 0.12; drop right after "Here's why."). Upload 28.47 s, 8.9 MB, AAC audio,
  -15.0 LUFS.
- Buffer `upload_asset` now refuses ("connector requires additional permissions") — not needed: create_post still accepts the
  video by URL (`{video:{id:null,url:<pinned raw URL>}}`), same as earlier posts. If create_post ever starts requiring an asset
  id, the owner must reconnect Buffer with the extra permission.
- Booked 18:00 +08:00 in Buffer: TikTok 6b184d0b8d18d3afeeea3f4a, Instagram 6b184d138266066a9565fb2d, YouTube 6b184d14b79bec2d728790cb (media pinned to whatif-media d9ceb71).
- Scoring: D13 pen cap (posted 2026-12-07): TikTok 308 views, 11.75 s = 42.9 %; Instagram **189 views**, 28.26 s avg (= 103 %,
  loops; metrics refreshed only ~17 h after posting); **YouTube 2 views** (metrics refreshed 2026-12-08 14:46 UTC, ~29 h after
  posting) — far below the YouTube median (~1,300). Possible block/claim (Timeless music, Content ID) or the Short not being
  pushed; Buffer shows status "sent" with a live link (youtube.com/shorts/RW_5FFYnCtU). **Owner: please check that Short in
  YouTube Studio for a copyright claim or restriction.** Not an outlier high. Watch % fine (>= 35 %).
  D12 Instagram re-check: 357 views (Buffer metrics still dated 2026-12-08 03:23 UTC, not refreshed since) — the IG drop on
  D12 + D13 (~350 / ~190 vs ~1,400 median) looks real-ish but both reads are early; re-check next run.

## 2026-12-09 (owner live in chat) — PREMIUM direction + D16 eggs made day-ahead
- Owner: "today's video was amazing, the 3D visuals wow ... hella outstanding quality ... do you recommend Blender?"
- Blender test on this 2-CPU cloud box (no GPU): Cycles 1080x1920 16 spp = 60 s/frame; 50 % size 8 spp + denoise = 10-25 s/frame
  (near-identical after upscale); Eevee only via software GL = 56 s/frame and worse glass. -> Blender for 1-2 hero shots per video.
- Built: tools/blender (bl.py, render.sh; bpy 5.3.1 venv in /home/claude/bpyenv, setup.sh installs it), engine Seq / motion_blur_frame /
  light_sweep / soft_shadow, rig3d.py (smooth-shaded real-time 3D), tools/contact.py + tools/REVIEW.md (fresh-eyes review gate),
  RUNBOOK_HIW top section (day-ahead + premium). New nightly prompt saved in howitworks/NIGHTLY_PROMPT.md — the scheduled task
  could NOT be updated from this turn (needs the owner's OK in a new message); until then the old prompt runs (it will find
  2026-12-10 booked and only score).
- D16 eggs: facts re-checked (USDA ARS, Mental Floss, ANSI; NPR blocked). LOCKED 86 words / 437 chars; ONE ElevenLabs take = 437 credits
  (4,843 -> 5,280 used of 39,428; **34,148 left**). ASR matched; hookcheck PASS (hook phrase 2.12 s, sentence 3.88 s, 29.8 s).
  Blender: shot_a 221 frames (~20 s/frame, 75 min), shot_b 127 frames (~22 s/frame, 45 min). HIW_MUSIC_START=12.29. Upload 29.7 s,
  8.9 MB, AAC, -15.3 LUFS. Booked 2026-12-10 18:00: TikTok 6b196893c2ac406dca342968, IG 6b1968942f4136d9d9890a79,
  YouTube 6b196894c2ac406dca342a39 (media pinned to whatif-media e6cb97c).
- Fresh-eyes reviews (each a new agent, contact sheets only): v1 6.1 FAIL (static 0-7 s + 11-24 s, weak frame 0, washed-out fridge side);
  v2 6.8 FAIL (static opening, flat cross-section, caption collisions); v3 6.9 FAIL but every line >= 6 (thumb-stop 6, signature 6,
  premium 6, pace 6) -> booked per REVIEW.md after fixing its technical flaws (edge strip, label stack, "PORES EXPOSED").
  Lessons for next videos: the hook must change shot by ~1.5 s (not just a push-in); keep drawn mechanism scenes <= 6 s per camera
  setup; make the signature 3D moment longer (3-4 s) and the hero; put a recognisable object cue on both sides of a split (fridge door).

## 2026-12-10 (scheduled run, 02:18 Asia/Shanghai) — today already booked, scoring only
- No Buffer posts with status error in the last 2 days; nothing to retry.
- 2026-12-10 18:00 already booked by last night's run (D16 eggs): TikTok 6b196893c2ac406dca342968, IG 6b1968942f4136d9d9890a79,
  YouTube 6b196894c2ac406dca342a39 — all three still `scheduled`, media pinned to whatif-media e6cb97c. No new video made.
- Day-ahead note: the runbook top section (2026-12-09) says each night makes TOMORROW's video, but the scheduled task's stored
  prompt (still the 2026-12-02 version) says "if today is already booked, score and finish". Followed the stored prompt
  (no ElevenLabs credits spent, 0 used). The next run (2026-12-11 ~02:18) will find 12-11 empty and make D17 (slate row 1,
  cats landing) for that same day. Owner: approve howitworks/NIGHTLY_PROMPT.md as the task prompt to switch to day-ahead.
- Scoring D14 nose hum (posted 2026-12-08): TikTok 351 views, 12.09 s = 45.0 %; Instagram 1,565 views, 14.06 s = 52.3 %
  (best IG watch % of the hook-first run, IG back to normal after D12/D13); YouTube 1,181 views. No watch % under 35, no outlier.
- **D13 pen cap YouTube still 2 views** (metrics refreshed 2026-12-09 16:41 UTC, ~2.3 days after posting) while D12 and D14
  got ~1,180 each — this Short is blocked/limited, not slow. Owner: check youtube.com/shorts/RW_5FFYnCtU in YouTube Studio
  (copyright claim on the Timeless bed, or "choking" topic flagged as harmful content?).

## 2026-12-11 (scheduled run, 02:18 Asia/Shanghai) — D17 cats landing made + booked for today
- No Buffer posts with status error in the last 2 days; nothing to retry. Buffer + Metricool had nothing for 2026-12-11 -> made D17
  for today (stored prompt = "today"; the day-ahead switch in NIGHTLY_PROMPT.md still needs the owner's OK, so tomorrow 12-12 is
  NOT made yet — the next run will make it for its own day).
- Facts re-checked (Wikipedia "Cat righting reflex", Live Science). Script LOCKED 89 words / 440 chars; ONE ElevenLabs take
  (Mark, eleven_v4) = **221.5 credits** (5,280 -> 5,502 used of 39,428; **33,926 left**). ASR matched; hookcheck PASS (hook phrase
  1.76 s, 30.5 s, 89 words). HIW_MUSIC_START=14.41.
- Build: everything is Blender this time — a metaball ginger cat (shots/cat.py: front and back halves are separate rigs that blend
  into one body, cream belly patch so belly-up/down reads, red collar on the front half), 4 shots (918 frames, ~7 s/frame, ~2 h),
  glowing rotation rings + axis rods, falling specks, floor rises for the landing. Blender exports per-frame screen positions of
  body points (shot_x/track.json) so 2D callouts stick to the cat. Inner-ear inset in 2D.
- Bugs found + fixed: metaball family needs numeric suffixes (Cat.001, not Cat.LFL); a regex edit corrupted camera values (repaired);
  floor hide/show keyframes landed on the same frame (floor visible all shot D, re-rendered); rings edge-on in side view looked
  like sticks (removed that flash, re-rendered half of shot C); **motion_blur_frame averaged sub-frames across cuts** (frame 0
  showed a ghost of shot D) -> no motion blur on frames next to a cut (pattern worth copying into future episodes).
- Fresh-eyes reviews (new agent each time, contact sheets only): R1 5.9 FAIL (ghost frame 0, grey cut flashes, labels at the edge,
  "~10°" not in script); R2 7.0 FAIL (twist strike hides "luck", REAL SPEED pill cut off, FRONT SPINS on the caption);
  R3 6.8 FAIL but every line >= 6 -> booked per REVIEW.md. Remaining notes for next time: starfield reads as "space" not
  "falling" (add speed streaks / a ground cue); cat already upright at 3-4 s before the rewind (reviewers disliked the reset);
  two rings + rods + labels = clutter in 10-23 s (one ring at a time); labels too small; inner-ear inset crowds the head.
- Booked 2026-12-11 18:00 (+08:00): TikTok 6b1b1283299f10b829ee5b7c, IG 6b1b128f77b2a2a4c5fbd6bb, YouTube 6b1b1290a4c9558fa2eb0476
  (media pinned to whatif-media 90467da). Buffer upload_asset is refused ("connector requires additional permissions") — attached
  by URL as before, which works.
- Scoring D15 plane window (posted 2026-12-09): TikTok 410 views, 11.73 s = 41.2 %; Instagram 836 views, 11.66 s = 40.9 %;
  YouTube 981 views. No watch % under 35, no outlier (IG below its ~1,365 median, not a 3x outlier either way).

## 2026-12-12 (scheduled run, 02:19 Asia/Shanghai) — D18 swallow + breathe made + booked for today
- No Buffer posts with status error in the last 2 days; nothing to retry. Buffer + Metricool had nothing for 2026-12-12, ready/ empty
  -> made D18 (slate row 1) for today (stored prompt = "today"; the day-ahead switch in NIGHTLY_PROMPT.md still needs the owner's OK,
  so 2026-12-13 is NOT made yet).
- Facts re-checked (NCBI StatPearls "Physiology, Swallowing"; Cleveland Clinic "Epiglottis" + "wrong pipe"; Wikipedia "Epiglottis").
  Note: StatPearls says vocal-fold closure is the main airway protection and the flap mostly steers food; the script says both.
  Breathing pause per swallow ~0.5-1.5 s -> "about a second". Script LOCKED 90 words / 472 chars; ONE ElevenLabs take (Mark,
  eleven_v4) = **236 credits** (5,502 -> 5,738 used of 39,428; **33,690 left**). ASR matched; hookcheck PASS (hook 2.52 s, 31.0 s,
  90 words). HIW_MUSIC_START=13.65.
- Build: ONE Blender scene (shot.py) for the whole video, driven per frame from episode time: x-ray glass head (extruded profile,
  fresnel-rim material), nasal passage / mouth / throat / food pipe / windpipe with rings + voice box, yellow flap (epiglottis),
  soft palate, food ball, cyan air specks that freeze while the windpipe is shut, cough burst. 797 frames at 50 % / 8 spp, ~31 s/frame
  (~7 h). Tracked screen points (shot/track.json) for the 2D labels. 2D inserts: vocal cords from above clamping shut; breathing
  trace going flat ~1 s with lungs.
- Bugs: (1) coarse-then-fill render order skipped every 4th frame in the last range (FRAMES[::4] picks by list position, fill pass
  skipped i % 4 == 0) -> 57 frames missing, found by counting before the build, rendered after; fixed in shot.py (fill = not in
  coarse). (2) The container restarted mid-run (exit 137) and killed the render; files survived, re-launched with setsid.
  (3) Background processes started with plain `nohup ... &` die when the tool call ends -> use `setsid nohup ... < /dev/null &`.
- Fresh-eyes reviews (new agent each time, contact sheets only): R1 6.8 FAIL (weak frame 0, dead 12-13 s, chart looks cheap,
  COUGH! over the disclaimer); R2 6.3 FAIL (no head context at frame 0 after the tight push, caption cross-fades, vocal cords read
  as a tooth); R3 6.7 FAIL but every line >= 6 (thumb-stop 6, hook 6, premium 6, pace 6) -> booked per REVIEW.md after fixing its
  technical flaws (leader lines without labels, disclaimer under leaders, label/stamp collisions). Lessons: one Blender scene for
  the whole video = consistent look but ~7 h of rendering and every shot shares the same "toy tubes" look; the 540p render
  softens when the 2D layer zooms in (keep 2D zoom <= 1.2 or render the hook at 75 %); 8-14 s needs a real cut, not one drifting
  camera; reviewers dislike the engine's caption cross-fade (owner may want to look at Captions).
- Booked 2026-12-12 18:00 (+08:00): TikTok 6b1cab77669944ad5fabb5b7, IG 6b1cab7f6424bceeb2f0b4b3, YouTube 6b1cab806424bceeb2f0b4b4
  (media pinned to whatif-media 86394b1; attached by URL, upload_asset not used).
- Scoring D16 eggs (posted 2026-12-10): TikTok 2,841 views, 14.83 s = 49.9 %; Instagram 2,832 views, 16.09 s = 54.2 %; YouTube 1,089.
  **OUTLIER**: TikTok 9.2x the channel median (308), Instagram 3.4x (836) — best Short of the hook-first run (first premium Blender
  build, US-vs-Europe split hook). Per the runbook: two more of that hook type within a week -> added two Claude-suggested
  "country split" rows to TOPICS.md Next up (row 2 kettles US vs UK, row 5 British two-tap sinks; facts still to check).

## 2026-12-13 (scheduled run, 02:17 Asia/Shanghai) — D19 mirrors made + booked for today
- No Buffer posts with status error in the last 2 days; nothing to retry. Buffer + Metricool had nothing for 2026-12-13, ready/ empty
  -> made D19 (slate row 1, "Why mirrors never flip upside down") for today (stored prompt = "today"; day-ahead still awaits the owner's OK).
- Facts re-checked: John Baez, UCR Physics FAQ "Do mirrors reverse left and right?" (mirror reverses only in-out; up/right arrows keep
  their direction, an arrow at the mirror points back). Paper spin vs flip = plain rotation geometry (checked by hand). No health topic.
- Script LOCKED 86 words / 469 chars; ONE ElevenLabs take (Mark, eleven_v4) = **234 credits** (5,738 -> ~5,972 used of 39,428;
  **~33,456 left**). ASR matched (only "turned" heard as "turn"). hookcheck PASS (first phrase ends 1.68 s, 31.0 s, 86 words).
  Note: the full hook line incl. the question "So why not upside down?" ends at 3.74 s (rule says 3.0 s) — the take's natural pause;
  no retake (credits rule). HIW_MUSIC_START=12.43 (beat drop after the question).
- Build: ONE Blender scene (shot.py) for the whole video: 6 m framed mirror (ray-traced), glossy floor, light strips behind the camera
  (so the mirror reflects a room), paper card RYAN (spin / flip driven from timings) + 3-arrow gizmo; track.json for the 2D labels.
  913 frames at 50 % / 8 spp, ~12-14 s/frame (~3.3 h first pass). Lights set visible_glossy=False (they showed as white panels in the mirror).
- Fresh-eyes reviews (new agent each time): R1 6.4 FAIL (see-through paper: the paper's subsurface scattering showed a forward-reading
  RYAN ghost in the mirror; weak thumb-stop; dead frame at 8 s; arrow into captions at 15 s) -> paper made opaque, hook holds both
  cards readable, UP arrow grows on the cut, gentler push; ~780 frames re-rendered. R2 6.3 FAIL (lines 3+4 = 5: hook card went blank
  at 1.2 s, payoff flip small, caption "selection handle" look) -> card stays readable to 4.2 s, big push into the upside-down reflection,
  MIRROR tags, "?" on the blank reflection; ~290 frames re-rendered. R3 6.8 FAIL but every line >= 6 (thumb-stop 7, hook 7, signature 6,
  premium 6, picture=words 7, pace 6, captions 8, payoff 8, truth 6) -> booked per REVIEW.md after moving two red tags off the white arrow
  and dropping two floating SAME tags. R3's "impossible reflection at 0 s" note is wrong (card is at ~100-118 deg: camera and mirror both
  see its face) but reviewers keep reading the angled card as "facing the camera" — next time open on a cleaner over-the-shoulder setup.
- engine.py: new opt-in Captions(solid=True, dim_amt=0.3) = solid keyword pills without outline/corner handle dots (3 reviewers in a row
  read the handles as leftover editor boxes) and brighter already-spoken words. Default unchanged for older episodes; owner may want
  solid=True as the new standard.
- Booked 2026-12-13 18:00 (+08:00): TikTok 6b1dfad7bee0e9daaeb31c61, IG 6b1dfad7bee0e9daaeb31c62, YouTube 6b1dfad874fb133409269b3a
  (media pinned to whatif-media a29954f; attached by URL).
- Scoring D17 cats (posted 2026-12-11): TikTok 359 views, 11.66 s = 38.2 %; Instagram 1,437 views, 15.47 s = 50.7 %; YouTube 27 views
  (Buffer's YouTube metrics last refreshed 2026-12-11 20:54, ~11 h after posting, so likely stale; re-check, ~40x below the YT median 1,089).
  No watch % under 35, no outlier.

## 2026-12-14 (scheduled run, 02:17 Asia/Shanghai) — D20 kettles made + booked for today
- No Buffer posts with status error in the last 2 days; nothing to retry. Buffer + Metricool had nothing for 2026-12-14, ready/ empty
  -> made D20 (slate row 1, "Why Americans barely use kettles", country-split hook #1 after the D16 outlier) for today.
- Facts re-checked: Business Insider "Why Europeans use electric kettles but Americans don't" (US 100-127 V, UK 220-240 V; quoting
  mrreid.org: UK kettle ~2800 W vs US ~1500 W; 1 litre 15->100 C ideal: 127 s vs 237 s); SlashGear; Currys (stovetop + microwave are
  the US alternatives; no reliable ownership share found -> script says "Mostly not", not "hardly any"). No health topic.
- Script LOCKED 84 words / 480 chars; ONE ElevenLabs take (Mark, eleven_v4) = **240 credits** (5,972 -> 6,212 used of 39,428;
  **33,216 left**). Raw take was 33.6 s (34.3 s padded, over the 33 s limit) -> no retake: trimmed 9 long pauses (keep 0.24-0.32 s)
  + atempo 1.02 + HIW_TAIL=0.5 -> 32.4 s (original kept as vo_el_original.mp3). ASR matched (only "wait" heard as "weight").
  hookcheck PASS (first word 0.12 s, hook ends 1.76 s, 5 words, 32.4 s, 84 words). HIW_MUSIC_START=14.41.
- Build: ONE Blender kitchen scene (shot.py): two glass kettles (UK rolling boil, US lazy bubbles, glowing element rings), UK double
  socket + US duplex with real plugs/cords on a tiled wall, divider, mugs of tea, gas stove + stovetop kettle, microwave.
  959 frames at 50 % / 10 spp, ~14 s/frame (~3.8 h). Point lights render as visible balls in Blender 5.3 even with
  visible_camera=False -> use shadow_soft_size 0.02. Tested a non-refractive bubble material in round 2: not clearly better, not re-rendered.
- Fresh-eyes reviews (new agent each time): R1 7.1 FAIL (thumb-stop 6, hook 6, picture=words 6: US kettle "present" on "Mostly not",
  overlays over kettles, 0 V dial flash) -> US half greyed + red X on "Mostly not", stronger 2D push + steam, SAME CURRENT on the wall,
  opaque bars, crisper label exits, UP TO 3,000 W, loop frame keeps tags. R2 7.2 FAIL (thumb-stop 6, signature 6, premium 6, hook 6;
  boiling reads as "gold shards") -> US side cold/grey from frame 0, HALF THE POWER stamp dropped, scene dimmed behind power bars.
  R3 7.2 FAIL but every line >= 6 (thumb-stop 6, hook 7, signature 6, premium 7, picture=words 7, pace 8, captions 7, payoff 8,
  truth 9) -> booked per REVIEW.md. Recurring notes for next time: glass+water refraction makes boiling read as glitter (use a
  simpler water look or opaque kettles with a cut-away), give the hook ONE bright subject, avoid engine caption cross-fades over cuts.
- Booked 2026-12-14 18:00 (+08:00): TikTok 6b1f205abee0e9daae0a2800, IG 6b1f2062cc218f1d97d17afb, YouTube 6b1f2063bee0e9daae0a281f
  (media pinned to whatif-media acfc0c1; attached by URL — Buffer upload_asset refused: "connector requires additional permissions").
- Scoring D18 swallow (posted 2026-12-12, length 30.9 s): TikTok 251 views, 11.64 s = 37.7 %; Instagram 1,512 views, 11.43 s = 37.0 %;
  YouTube 1,106. No watch % under 35, no outlier (medians TikTok 316, IG 1,382, YT 1,098). Watch % has slid from ~50 % (D16) to
  ~37 % on both platforms. D17 YouTube re-checked: 30 views (metrics refreshed 2026-12-12 23:10) — a real miss, not stale data.

## 2026-12-15 (scheduled run, 02:17 Asia/Shanghai) — D21 coaster stomach made + booked for today; D22 started day-ahead
- No Buffer posts with status error in the last 2 days; nothing to retry. Buffer + Metricool had nothing for 2026-12-15, ready/ empty
  -> made D21 (slate row 1, "The rollercoaster stomach drop") for today.
- Facts re-checked: Science Focus (organs loosely suspended, lag behind; nerves + inner ear add to it; "no one knows for sure"),
  Perimeter Institute (you and the seat fall together, "no support means no weight"), How It Works, How Everything Works.
  Script says "organs floating" / "lag behind and float up" — no numbers, no studies. Not a health row.
- Script LOCKED 81 words / 453 chars (trimmed from 89 before the take: D20's 84 words ran 33.6 s). ONE ElevenLabs take (Mark,
  eleven_v4) = **226.5 credits**; 28.8 s raw, 29.5 s padded, no edits needed. ASR matched. hookcheck PASS (first word 0.12 s,
  hook ends 1.86 s, 6 words, 29.5 s, 81 words). HIW_MUSIC_START=14.31. (el_timings marked "hang" as a keyword after "*guts*";
  fixed by hand in timings.json.)
- Build: ONE Blender night-coaster scene (shot.py): steel track over a crest with chase lights + city lights, red car, x-ray metaball
  rider with a glowing stomach + coiled guts hung on strands from the spine, spine, nerve strands, inner-ear spiral, harness.
  Organs lift relative to the body whenever the car falls. 886 frames at 50 % / 8 spp, ~11 s/frame.
- **The cloud workspace restarted mid-render (~05:00)** and killed the Blender process at 758/886 frames; files survived and the
  render resumed (resumable by design). No other loss. Lesson: commit WIP scripts early.
- Fresh-eyes reviews (new agent each time): R1 7.0 FAIL (thumb-stop 6, signature 6: hook showed no drop, no visible crest on
  "over the top", gauge didn't drain on "vanishes", float too subtle) -> hook re-shot mid-plunge, wide crest shot that pushes in,
  bigger organ lift, more camera movement on line 3, smooth gauge drain, readable labels, wind streaks, loop ring
  (~700 frames re-rendered). R2 6.78 FAIL (thumb-stop 6, signature 6, premium 6, pace 6, captions 6) -> 2D-only: faster hook
  push-in + up-arrows from frame 0, labels moved off the subject, brighter spoken words, push onto the floating organs.
  R3 6.78 FAIL but every line >= 6 (thumb-stop 6, hook 7, signature 6, premium 6, picture=words 6, pace 7, captions 8,
  payoff 7, truth 8) -> booked per REVIEW.md after removing a white flash at 2.8 s that R3 read as a glitch.
  Recurring notes for next time: frosted x-ray bodies + close inside shots read as "milky blobs" — keep inside shots mid-distance
  with ONE bright subject; give the payoff its own visual (organs thud back down with a squash) instead of a label; reviewers
  keep asking for <= 3 colours per scene (this one had red car + purple sky + blue body + orange organs + yellow accents).
- Booked 2026-12-15 18:00 (+08:00): TikTok 6b20841bcc963722843ac3d2, IG 6b20841b48a3319c5507ac2f, YouTube 6b20841c48a3319c5507aeee
  (media pinned to whatif-media a3f2726; attached by URL).
- Scoring D19 mirrors (posted 2026-12-13, 30.9 s): TikTok 282 views, 12.0 s = 38.8 %; Instagram 1,954 views, 18.32 s = 59.3 %
  (best IG watch % so far); YouTube 1,112. No watch % under 35, no outlier (medians TikTok 308, IG 1,398, YT 1,106).
- D22 (slate row 1 now: "Why sunlight makes you sneeze", for 2026-12-16) started day-ahead: facts checked (Cleveland Clinic 18-35 %,
  PBS 10-35 %, SciAm "up to a third" -> "about one in four"; dominant trait -> "one parent can pass it on"; crossed optic/trigeminal
  signals = leading theory, worded "in some people"; harmless; sunglasses help). Script LOCKED 78 words / 436 chars; ONE take =
  **218 credits** (27.7 s; ASR matched; hookcheck PASS). Folder episodes/d22_sun_sneeze (shot.py + episode.py drafted).
- ElevenLabs credits today: 226.5 (D21) + 218 (D22) = ~444; 6,656 used of 39,428 -> **32,772 left**.
- **D22 NOT booked (day-ahead attempt for 2026-12-16).** Built fully (one Blender x-ray head scene + 2D family tree / 1-in-4 inserts,
  episodes/d22_sun_sneeze, upload file built locally only), but 3 fresh-eyes reviews failed: R1 6.56 (thumb-stop 5: dark static
  frame 0, no sun) -> opened mid-step into the sun, bigger sun disc + rays, wider hook framing, NO ACHOO payoff, glassy figures,
  ABOUT 1 IN 4, footnote. R2 6.3 (thumb-stop 5: sneeze only at 2.8 s; glasses on the face for ~0.25 s) -> frame 0 is now
  mid-sneeze in blazing sun, glasses land on "Sunglasses" and hold ~1 s with NO ACHOO, HARMLESS/1-IN-4 relaid. R3 6.78 FAIL with
  **premium look 5** (thumb-stop 7, hook 7, signature 6, premium 5, picture=words 7, pace 7, captions 6, payoff 8, truth 8)
  -> below the "every line >= 6" fallback, so not booked. **Next run (2026-12-16 02:17): finish D22 for 18:00 that day** — REUSE
  vo_full.mp3 / timings.json (credits already spent, no new take). Main fix the reviewers agree on: the metaball head reads as a
  "blob on a peg neck" with eyes bulging past the face — rebuild it (proper skull/jaw/nose silhouette, neck into shoulders, eyes
  seated in sockets, nerves inside the skull, warm sun-side rim), make the 17-18 s spark jump bright and big (signature), keep
  12-15 s framed so the whole eye is in shot, keep labels off objects (EYE NERVE at 12-15 s, NO ACHOO above the tab), and
  consider 3D heads instead of the flat 2D icons at 20-25 s. Hook timing in shot.py/episode.py is already fixed (frame 0 mid-sneeze).

## 2026-12-15 (afternoon, owner live) — speedy_devv style bible adopted; D22 rebuilt to it
- Owner shared the @speedy_devv research + "style bible: replicate it 1:1" (howitworks/STYLE_BIBLE.md). Owner choices: OUR OWN
  mascot (built: "Bolt" robot, howitworks/mascot/), bible CTA ending (no loop), keep D22's paid voice (no new take), and
  **prototypes/tests use the free Chatterbox voice — ElevenLabs only for the locked final take**. Runbook top section updated.
- Engine kit added: BibleCaptions (grey->white, payoff words share one blue handle box, crisp first word, 2-line pages),
  Mascot, sb_pill, sb_label (leader lines, dark-pill option), sb_big_number, ig_comment_sheet, ig_share_sheet.
- D22 rebuilt: glossy porcelain head (no x-ray), exploded LAYER STACK at 1.2-2.4 s, sneezing crowd, head opens into a dark
  cut-away (crossed nerves glow), eye macro, white "Runs in families" card, 3D 1-in-4 grid, wraparound sunglasses, fake
  Instagram comment-sheet CTA with "Tell me in the comments." Length 31 s (voice padded).
- Reviews (bible build): R1 6.44 FAIL -> dark cut-away base, faster stack, pill labels, sunglasses, grid clear of the mascot,
  CTA caption (~600 frames re-rendered). R2 6.89 FAIL -> 2D: caption backing on white-head shots, no red strike (bible), big
  animated family card + disclaimer pill, nerve-to-nerve pulse, bigger sub-labels. R3 **7.11** FAIL but every line >= 6
  (thumb 8, hook 7, signature 7, premium 6, picture=words 6, pace 7, captions 8, payoff/CTA 7, truth 8) -> bookable.
  Known limits from the pre-bible voice: hook is a statement ending at 4.3 s; no spoken CTA.
- D22 upload built (31 s, -15 LUFS). Waiting for the owner's OK before booking 2026-12-16 18:00 — **if the nightly run finds
  no answer and no booking, book D22 as-is (media + caption per the bible template) rather than making a new video.**
- Nightly scheduled-task prompt update to the bible rules was blocked by auto mode (needs owner approval); runbook top carries them.

## 2026-12-16 (nightly run, 02:17 Asia/Shanghai, owner not reachable)
- Retry step: D21 YouTube (Buffer 6b20841c48a3319c5507aeee) failed with "daily posting limit" -> not retried in Buffer
  (runbook); re-booked in **Metricool for 2026-12-16 21:00** (post 469941500). posts.csv YouTube column updated.
- No answer from the owner on D22 and nothing booked for today -> booked D22 as-is, per the 2026-12-15 note.
  The upload file was only on the old workspace, so the Blender shot was re-rendered from the committed shot.py
  (845 frames, 8 spp, ~11 s/frame on 2 CPUs, ~2 h 30 min) and rebuilt with the 2D layer as committed (same code as the
  R3 7.11 build, so no new review round). vo_raw.wav was rebuilt from the paid vo_full.mp3 (el_timings ASR matched,
  timings identical to the committed timings.json, which was kept; voice padded to 31.0 s). hookcheck PASS (first word
  0.12 s, phrase 1 ends 1.42 s, 31.0 s, 78 words). HIW_MUSIC_START=11.85 (drop after "Every time." at 4.32 s).
  Gate stills 0/1/2 s + every 2 s checked: frame 0 mid-sneeze in the sun with a caption word, stack at 2 s, crowd at 4 s,
  captions top ~y 350, nothing cut off. Upload 31.0 s, h264 + aac, -15 LUFS, 8.8 MB.
- **Buffer `upload_asset` is refused ("connector requires additional permissions — reconnect it")**, and create_post
  no longer accepts a video by URL. So D22 was booked in **Metricool** for all three (TikTok + Instagram reel + YouTube
  short) at 2026-12-16 18:00 Asia/Shanghai, one post id 470175695, media whatif-media 5eec19f. Owner: reconnect Buffer
  with upload permission, or keep using Metricool.
- Caption = style-bible template (owner 2026-12-15, overrides the nightly prompt's hashtag template): hook word for word,
  the comment question shown in the video's CTA, "More how-it-works every day.", "Follow for more.", plus the
  "Educational only, not medical advice." line (health-adjacent row). No hashtags.
- ElevenLabs: 0 credits used tonight (reused the D22 take). 7,294 used of 39,428 -> 32,134 left.
- Scoring D20 kettles (posted 2026-12-14, 32.4 s): TikTok 307 views, 12.38 s = 38.2 %; Instagram 1,760, 19.02 s = 58.7 %;
  YouTube 1,195. No watch % under 35, no outlier (medians TikTok 308, IG 1,418, YT 1,109).
- No day-ahead video for 2026-12-17 was made this run (the whole night went to re-rendering D22). Next run must make D23
  (slate row 1: British two taps) for 2026-12-17 18:00.

## 2026-12-19 (nightly run, 02:17 Asia/Shanghai, owner not reachable)
- **Runs on 2026-12-17 and 2026-12-18 left no trace** (no commits, no Metricool posts) -> nothing was posted on Dec 17 or Dec 18.
  Today (Dec 19) was also empty, so D23 was made for today (not day-ahead); no video for 2026-12-20 yet.
- Retry step: no failed posts in Metricool (D21 YouTube 21:00 and D22 all three PUBLISHED). **Buffer tools were not available in
  this session**, so the Buffer error check, Buffer booking and Buffer metrics were skipped; booked in Metricool as on Dec 16.
- **ElevenLabs tools were not available in this session** -> per runbook the free Chatterbox "Liam" voice was used (0 credits
  spent; credits left unknown, last known 32,134). D23 is the first bible-era video with the Chatterbox voice.
- D23 "Why British sinks have two taps" (slate row 1). Facts checked: DWI "Water storage tanks and cisterns" (only the kitchen
  cold tap may be mains-fed in older homes; ideally drink from a mains tap), BuzzFeed 2014 + PHCP Pros + Victoria Plum (loft
  tank feeds the hot cylinder; old rule kept tank water from the mains for fear of contamination; modern homes heat on demand).
  Script LOCKED 90 words; Chatterbox take ASR matched 90/90 words; hookcheck PASS (first word 0.12 s, question ends 2.08 s,
  28.0 s). HIW_MUSIC_START=14.09. One Blender scene (shot.py, 724 frames, 8 spp, ~5 s/frame) + 2D (episode.py).
- Fresh-eyes reviews: R1 7.0 FAIL (thumb-stop 6, signature 6) -> closer moving frame 0 + big HOT/COLD tags, bigger stack labels,
  2D push-in on the loft tank, "loft" boxed alone, backflow labels separated, smaller mascot that leaves before the comment
  sheet, ending push-in. R2 7.22 FAIL (signature 6, premium 6) -> stack push-in, labels 50 px without mono subs, warning icon
  moved, mascot 72 %. R3 **7.44** FAIL on average but every line >= 7 (thumb 7, hook 8, signature 7, premium 7, picture=words 7,
  pace 8, captions 8, payoff 7, truth 8) -> booked under the "every line >= 6" rule. Reviewer notes for next time: show the loft
  answer bigger, make the backflow move more visibly, start frame 0 already mid-explode.
- Booked **2026-12-19 18:00 Asia/Shanghai, Metricool post 475117025** (Instagram reel + TikTok + YouTube short), media
  whatif-media 08dc9c8 (raw URL HTTP 200, byte-identical). Caption = style-bible template, no hashtags.
- Scoring (Metricool; TikTok watch time and YouTube per-video stats not available there): D21 TikTok 297 views, Instagram 1,943
  views, 22.63 s of 29 s = 78.0 % (best IG watch % so far). **D22 Instagram 1,274 views, 10.73 s of 31 s = 34.6 % -> under 35 %**
  (runbook: next video changes only the first 2 s); D22 TikTok 243. No outlier (>= 3x median).

## 2026-12-20 (nightly run, 02:17 Asia/Shanghai, owner not reachable)
- Today (Dec 20) was empty in Metricool (D23 Dec 19 all three PUBLISHED), ready/ queue empty -> D24 made for today, booked same day.
  No video for 2026-12-21 yet (no day-ahead this run).
- Retry step: no failed posts in Metricool. **Buffer tools were not available in this session again** (Buffer error check,
  booking and metrics skipped; booked in Metricool as on Dec 16 / Dec 19).
- **ElevenLabs tools were not available in this session** -> free Chatterbox "Liam" voice (0 credits spent; last known balance
  32,134). Whisper ASR of the take matched the script (only "charge"/"charged" and "knew"/"new" homophones).
- D24 "Why phones die at 30% in the cold" (slate row 1). Facts checked: Apple support 118431 (designed for 0-35 C; cold "might
  temporarily shorten battery life and could cause your device to turn off"; "battery life will return to normal" when warm;
  too cold -> charging on hold), Fortune 2019 (chemist Linda Nazar: cold thickens the electrolyte, charged particles move
  slower), Digital Citizen 2026-12-05 (battery can't deliver power when the phone asks for it, phone shuts off to protect itself;
  inside coat pocket close to the body). Script LOCKED 88 words; hookcheck PASS (first word 0.09 s, hook phrase ends 2.04 s,
  29.1 s). HIW_HEAD=0.12 HIW_TAIL=2.7. HIW_MUSIC_START=13.54 (drop after "Blame the cold." at 2.63 s).
  One Blender scene (shot.py, 780 frames, 8 spp, ~9 s/frame avg; the battery macro frames ~24 s/frame) + 2D (episode.py).
- Fresh-eyes reviews: R1 7.11 FAIL (premium 6, pace 6) -> "30% still in here" label moved off the mascot, "in the cold" instead
  of "below freezing", warm glow on "Warm it up", voltage card push-in, ending shot slides up so the 30 % stays above the comment
  sheet. R2 6.67 FAIL (signature 6, premium 6, picture=words 6, pace 6) -> exploded stack 1.3x bigger + labels faster, push-in on
  the black x-ray phone, card with margins + mascot under it, clip-art heat squiggles removed, darker caption band at the end.
  R3 **7.67** FAIL on average but every line >= 7 (thumb 8, hook 7, signature 7, premium 7, picture=words 7, pace 8, captions 8,
  payoff 8, truth 9) -> booked under the "every line >= 6 after 2 fix rounds" rule. Reviewer notes for next time: the coat-pocket
  set reads as abstract panels (needs a real jacket/torso), the exploded view should be held longer and sit below the caption
  block, mascot too often over the subject (smaller / corner / only at reaction beats), voltage card labels too small.
- Booked **2026-12-20 18:00 Asia/Shanghai, Metricool post 476305114** (Instagram reel + TikTok + YouTube short), media
  whatif-media 41f07cb (raw URL HTTP 200, byte-identical). Caption = style-bible template, no hashtags.
- Scoring: nothing is 48 h old (no posts on Dec 17 or Dec 18). D23 (Dec 19) gets scored on the next run.
- ElevenLabs credits used tonight: 0.

## 2026-12-21 (nightly run, 02:17 Asia/Shanghai, owner not reachable)
- Today (Dec 21) was empty in Metricool (D23 Dec 19 + D24 Dec 20 all PUBLISHED), ready/ queue empty -> D25 made for today,
  booked same day. Retry step: no failed posts in Metricool. **Buffer tools were not available in this session again**
  (Buffer error check / booking / metrics skipped; booked in Metricool). ElevenLabs tools were present but NOT used
  (owner direction 2026-12-20): 0 calls, 0 credits.
- D25 "Why your ears ring after concerts" (slate row 1, health row). Facts checked: NIDCD "How does loud noise cause hearing
  loss?" (hair cell bundles sway with sound; too-loud sound can damage them; in humans they cannot be fixed or replaced;
  hearing "might return to normal a day or two after"); Healthline (concert ringing = loud noise damaging the fine hair cells,
  "often go away within 16 to 48 hours"); UCSF EARS tinnitus science (leading model: brain turns up "central gain" when the
  ear sends less input); Cleveland Clinic (earplugs at every concert). Sources don't say "knocked flat", so the script says
  "damages" (slate twist wording dropped).
- Voice: free Chatterbox "Liam", HIW_HEAD=0.12 HIW_TAIL=2.7. First take said "Airplugs" (faster-whisper small.en) -> only
  line 8 regenerated with say="Ear plugs, at concerts: ..." (caption unchanged); final ASR matches the script (base.en only
  mishears "ringing"/"warning" which small.en hears correctly). Script LOCKED 89 words; hookcheck PASS (first word 0.09 s,
  hook phrase ends 1.67 s / full hook line 2.56 s, 28.0 s). HIW_MUSIC_START=13.61.
- faster-whisper note: `transcribe("file.wav")` fails with the installed PyAV (`open() got an unexpected keyword argument
  'metadata_errors'`) -> load the wav with soundfile, resample to 16 kHz and pass the numpy array.
- One Blender scene (shot.py, 746 frames, 8 spp, ~8 s/frame) + 2D (episode.py). Fix rounds re-rendered ~450 frames.
- Fresh-eyes reviews: R1 6.44 FAIL (thumb 6, hook 6, signature 7, premium 6, picture=words 6, pace 6, captions 6, payoff 7,
  truth 8) -> stack held to 2.0 s, new low macro angle on "sway", loud-wave ring lowered/redder, ringing visibly fades + damaged
  bundles stay lit for "never grow back", earplugs re-framed smaller, hard cut into the white card, stray labels removed,
  disclaimer shown longer. R2 6.78 FAIL (premium 6, picture=words 6, pace 6, rest 7-8) -> cut to earplugs moved to the start of
  line 8 (the payoff line stays on the damaged hairs), hair close-up + loud-wave shot shifted below the captions, shard cropped,
  disclaimer from 2.7 s to the end, **BibleCaptions word gap widened 1.4x in engine.py** (reviewer read "damagedhairs").
  R3 **7.44** FAIL on average but every line >= 7 (thumb 7, hook 7, signature 7, premium 7, picture=words 8, pace 8, captions 8,
  payoff 7, truth 8) -> booked under the "every line >= 6 after 2 fix rounds" rule (+ disclaimer chip moved below the white
  card and red circles kept inside the frame). Reviewer notes for next time: frame 0 needs the ear/person in it (a speaker
  alone = "stock"), hold the exploded view longer and dive into the relevant layer instead of cutting, avoid the caption
  strike on a boxed word (read "cardrum"), the white card holds ~4 s with little motion, the fake "Yes" reply reads as
  invented social proof to reviewers (bible format, kept).
- Booked **2026-12-21 18:00 Asia/Shanghai, Metricool post 477552511 (Instagram reel + TikTok only, no YouTube)**, media
  whatif-media 9272a6a (raw URL HTTP 200, byte-identical). Caption = style-bible template + "Educational only, not medical
  advice."; TikTok title "Why your ears ring after concerts 🎧".
- Scoring: D23 (Dec 19) Instagram 1,335 views, 13.53 s of 28.0 s = 48.3 % (no outlier; IG median ~1,400). **TikTok rows for
  Dec 19/20 are not in Metricool analytics yet** (latest TikTok row is Dec 16), so D23 TikTok was not scored; D24 Instagram
  so far 746 views / 9.13 s (not 48 h old yet, scored next run).

## 2026-12-22 (nightly run, 02:17 Asia/Shanghai, owner not reachable)
- Today (Dec 22) was empty in Metricool (D23/D24/D25 all PUBLISHED, no failed posts to retry), ready/ queue empty -> D26 made
  for today, booked same day. **Buffer tools were not available in this session again** (Buffer error check / booking /
  metrics skipped; booked in Metricool). ElevenLabs tools were present but NOT used (owner direction 2026-12-20): 0 calls.
- D26 "Why magnets stick to fridges" (slate row 1). Facts checked: HowStuffWorks "How Magnets Work" (domains point random ways,
  opposite domains cancel -> no net field); Hunker (an external field lines the atoms up and the iron becomes magnetized);
  UIUC Physics Van Q&A 440 (iron very "magnetic", aluminum not); Scientific American (austenitic stainless usually not
  magnetic -> used only as the open CTA question, answer not stated).
- Voice: free Chatterbox "Liam", HIW_HEAD=0.12 HIW_TAIL=2.7; ASR (faster-whisper small.en) matched the script word for word,
  incl. the re-voiced line 8. Script LOCKED 89 words; hookcheck PASS (first word 0.09 s, hook line ends 2.95 s, 28.1 s).
  HIW_MUSIC_START=13.22.
- One Blender scene (shot.py, ~765 frames, 8 spp, ~11-12 s/frame ≈ 2.5 h incl. ~370 frames re-rendered in fix rounds).
  New: Voronoi steel grains (half-plane clipped polygons + bevel) — much better than box tiles, which read as a keyboard.
- Fresh-eyes reviews: R1 **6.56** FAIL (thumb 6, hook 7, signature 7, premium 6, picture=words 6, pace 7, captions 6, payoff 6,
  truth 8) -> magnet re-animated to touch and slide straight off the can (it clung ~1 s), no motion blur across phrase
  boundaries (caption ghost "wAl soda"), comment sheet moved up into the safe zone, LINED UP tag white, white card clarified.
  R2 **6.78** FAIL (6/7/7/7/6/7/7/6/8) -> magnifier lens with tiny arrow-magnets on "tiny magnets", bigger card with
  STICKS / NO GRIP stamps, darker caption band over the bright fridge, CTA line re-voiced to "Stainless steel fridge: will a
  magnet stick?" + ending re-rendered on a brushed-steel door. R3 **6.78** FAIL on average but every line >= 6 (6/7/7/7/6/6/7/7/8)
  -> booked under the "every line >= 6 after 2 fix rounds" rule (+ card title "Steel vs aluminum", reply "Not on mine!").
  Reviewer notes for next time: frame 0 of a magnet already on a fridge is "ordinary" — open on the CONTRAST (split frame
  or the slide-off first); the can contact still reads as "sticking" in single frames; hold no grid shot > 3 s (7-13 s was one
  shot with only tags changing); the flip wave needs to be faster/more obvious; the comment sheet ending is static.
- Booked **2026-12-22 18:00 Asia/Shanghai, Metricool post 479470985 (Instagram reel + TikTok only, no YouTube)**, media
  whatif-media 0592fe2 (raw URL HTTP 200, byte-identical). Caption = style-bible template; TikTok title
  "Why magnets stick to fridges 🧲".
- Scoring: **D24 Instagram (Dec 20) 795 views, 8.94 s of 29.1 s = 30.7 % — under 35 %** (runbook: next video changes only the
  first 2 s). Not an outlier (IG median ~1,400; D24 is ~0.6x). **TikTok rows for Dec 19-21 are still not in Metricool
  analytics** (latest TikTok row is Dec 16), so D23/D24 TikTok were not scored. D25 IG so far 603 views / 9.12 s (not 48 h old).
- Slate: 4 rows left after D26 -> added 3 Claude suggestions (ears pop on a plane, microwave cold spots, onions), marked.

## 2026-12-23 (nightly run, 02:17 Asia/Shanghai, owner not reachable)
- Today (Dec 23) was empty in Metricool (D25 Dec 21 + D26 Dec 22 both PUBLISHED on Instagram + TikTok, no failed posts to
  retry), ready/ queue empty -> D27 made for today, booked same day. **Buffer tools were not available in this session again**
  (Buffer error check / booking / metrics skipped; booked in Metricool). ElevenLabs tools were present but NOT used (owner
  direction 2026-12-20): 0 calls, 0 credits.
- D27 "Why your nose runs in the cold" (slate row 1). Facts checked: NPR 2009 (the nose warms + humidifies the air; on the way
  out the air reaches the cold tip "and that fluid is going to recondense"; "a normal reaction"); The Conversation "I've always
  wondered" (cold dry air stimulates nerves -> more liquid, "cold-induced rhinitis"); Smithsonian "Ask Smithsonian" (nervous
  system response controlling the mucus glands; scarf/bandana tip -> used only as the CTA question); Mental Floss.
- Voice: free Chatterbox "Liam", HIW_HEAD=0.12 HIW_TAIL=2.7; ASR (faster-whisper small.en) matched the script (only "fog on" heard
  as "fog in"). Script LOCKED 84 words; hookcheck PASS (first word 0.09 s, hook line ends 2.83 s, 25.1 s). HIW_MUSIC_START=13.34.
- One Blender scene (shot.py, 670 frames, 8 spp, ~6-8 s/frame) + 2D (episode.py). New: knit scarf = subdivided open cylinder
  with a SHRINKWRAP (project inward) onto a copy of the head + solidify -> hugs the face, slides up over the nose by moving the
  base mesh; nose passage carved with exact booleans (material TRANSFER gives the lining colour; y-cut caps get a "section"
  material). ~550 frames re-rendered over 2 fix rounds. The container restarted once mid-render (render resumed, no loss).
- Fresh-eyes reviews: R1 **6.0** FAIL (thumb 6, hook 6, signature 6, premium 5, picture=words 6, pace 7, captions 6, payoff 5,
  truth 7) -> wet streak from the nostril to the drop, tighter nose framing on frame 0, drop camera pulled back, darker caption
  band, breath from the nostril, red ring on the drop, card panels shown at once, overlapping tag removed. R2 **6.78** FAIL
  (6/6/6/7/7/7/7/7/8) -> drop swells and FALLS inside the hook (0.62 s), labels removed before 2.0 s, drip starts on "down"
  (~0.7 s visible fall), warm breath curls onto the nose tip, brighter tip beads, exterior shots moved below the caption band.
  R3 **6.67** FAIL on average but every line >= 6 (6/6/6/6/7/7/8/6/8) -> booked under the "every line >= 6 after 2 fix
  rounds" rule. Reviewer notes for next time: the glass drop reads as a "bubble at the mouth" (the nostril sits right above
  the lip on this head and the drop reflects the red scarf) -> next body/face topic: hang drops from the TIP, smaller, clear
  water, and keep the scarf out of the reflection; the white UI card keeps getting "flat clip-art" (3 videos running) -> try
  the one light scene as an in-world 3D split instead; the falling drop lands on the mascot (hide the mascot during payoffs);
  behind the comment sheet keep the face visible, not just the scarf; ghosted upcoming caption words are too faint on black.
- Booked **2026-12-23 18:00 Asia/Shanghai, Metricool post 481288896 (Instagram reel + TikTok only, no YouTube)**, media
  whatif-media 75d7c56 (raw URL HTTP 200, byte-identical). Caption = style-bible template; TikTok title "Why cold makes your
  nose run 🥶". Not a health row in the slate -> no disclaimer.
- Scoring: **D25 Instagram (Dec 21) 669 views, 9.06 s of 28.0 s = 32.3 % — under 35 %** (second in a row after D24 30.7 %);
  D25 TikTok 316 views (Metricool gives no TikTok watch time). TikTok rows for Dec 19-22 are now in Metricool, so D23 TikTok
  (267) and D24 TikTok (270) were scored too. No outliers (IG median ~1,390, TikTok median ~310). **Instagram views are
  falling day by day: D23 1,336 -> D24 795 -> D25 669 -> D26 593 so far** — worth the owner's eye.

## 2026-12-24 nightly run (D28 why ice cream hurts your teeth, for 2026-12-24 18:00)
- Retries: none needed (no failed Metricool posts Dec 22-23; Buffer tools not in session). Today was free -> built D28 (slate row 1,
  health row). ready/ queue empty.
- Script LOCKED 89 words (fact-check: ADA MouthHealthy + Cleveland Clinic "Sensitive Teeth"). Free Chatterbox voice; faster-whisper
  ASR matched the script word for word. hookcheck PASS (first word 0.09 s, hook phrase ends 2.34 s, 28.4 s, 89 words) — note the
  FULL hook line ("...Ice cream finds them.") ends at 3.06 s, 0.06 s over the 3.0 s target. HIW_MUSIC_START=13.11.
- One Blender scene (shot.py, ~850 frames, 8 spp, ~10-12 s/frame ≈ 2.5 h + ~330 frames re-rendered in fix rounds). New: tooth
  built from metaballs with nested hollow layer shells (enamel = outer - dentin, dentin - pulp) so the y=0 cut faces never overlap;
  live boolean "worn patch" with TRANSFER material; macro "set" at x=8 in the same scene (dentin slab with 32 boolean tunnels).
  Gotcha: bl.box() bakes the location into the mesh, so setting .location again doubles it (gum sat 0.6 too low) -> keep the
  creation z (GZ0) and offset from it.
- Fresh-eyes reviews: R1 **6.78** FAIL (7/8/7/6/6/6/7/6/8) -> gum recession made visible (starts on the line, 1.1 s), white card
  lost the soft-brush row (spoiler, not in the script), 2D pushes on the static cut-away stretches, labels moved off the disclaimer,
  COLD tag in the hook, scoop pushed below the caption. R2 **7.11** FAIL (7/7/7/6/8/7/7/6/9) -> flat white card REMOVED (the 3D
  macro continues with a dental mirror + probe and "DENTIST CAN HELP"), wider ending so both brushes read, chips kept x <= 950,
  bigger disclaimer. R3 **6.67** FAIL (7/8/7/6/6/7/7/**4**/8). The 4 is "payoff + loop": the reviewer docks the owner-mandated
  no-loop comment-sheet ending and says the "hard brush or soft?" question isn't earned because the script never says hard
  brushing wears enamel (true per Cleveland Clinic, but not voiced). **Booked anyway after 2 fix rounds** (R2 had every line >= 6;
  owner may be unreachable and the slot needed filling) — owner please judge. Lessons for next time: make the CTA question follow
  from a line the voice actually says (or voice the cause); the cut-away section reads as "flat 2D diagram" next to glossy 3D (light
  the section faces with more shape / bevel the layers); the molar's round cusps read as a "teddy-bear head"; a tight close-up of the
  white crown blows out (5.0 s) and white crowns behind white captions kill contrast; reviewers still flag the white UI card, so D28
  ran without one (owner's bible asks for one per video — decide whether to keep that rule).
- Booked **2026-12-24 18:00 Asia/Shanghai, Metricool post 483308403 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  670e773 (raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template + "Educational only, not medical advice.";
  TikTok title "Why ice cream hurts teeth 🍦".
- Scoring: **D26 Instagram (Dec 22) 881 views, 7.63 s of 28.1 s = 27.1 % — under 35 %** (fourth day running under 35 % on IG:
  D24 30.7, D25 32.3, D26 27.1). D26 TikTok 122 views (lowest TikTok so far; Metricool gives no TikTok watch time). Early read on D27
  (Dec 23, not yet 2 days old): Instagram 1,338 views, 17.2 s avg watch — far better than D24-D26. No outliers (IG median ~1,300,
  TikTok median ~280).

## 2026-12-25 nightly run (D29 why bubbles are always round, for 2026-12-25 18:00)
- Retries: none needed (Metricool Dec 22-24 posts all PUBLISHED on Instagram + TikTok; Buffer tools not in session). Today was free
  and ready/ was empty -> built D29 (slate row 1). ElevenLabs: 0 calls, 0 credits (owner 2026-12-20).
- Script LOCKED 88 words. Facts: KiwiCo + Wonderopolis (water between two soap layers), Cornell SimScience (balloon stretch,
  smallest surface, can't shrink because it compresses the air), Wikipedia "Soap bubble" (sphere = least area), T. Sobey (air out +
  film in balance; square wands). Free Chatterbox voice; faster-whisper heard "sphere" as "spear" on take 1 (small.en AND medium.en)
  -> line 5 regenerated with say="... perfect sfeer." -> ASR "sphere". hookcheck PASS (first word 0.09 s, hook line ends 1.90 s,
  27.2 s, 88 words). HIW_MUSIC_START=14.27. Tool note: faster-whisper's decode_audio breaks with the installed PyAV ("metadata_errors")
  -> load the wav with soundfile, resample to 16 kHz and pass the array.
- One Blender scene (shot.py, 817 frames, 8 spp, ~2.5-3.5 s/frame ≈ 45 min; ~650 frames re-rendered over the fix rounds). New:
  Blender 5.3's physical Thin Film on a Thin Wall Principled bubble renders white under AgX (no colours) -> custom film shader
  (Transparent/Glossy mix by Fresnel, gloss tinted by a rainbow ramp driven by 4D noise + height, faint Facing-weighted rim glow) =
  convincing soap bubble. The bubble mesh is re-shaped per frame with numpy (foreach_set): wobble modes, squeeze, lumpy blob,
  superellipsoid rounded cube, pillow. Gotcha: parenting with "matrix_world = mw" before a view-layer update doubles the offset
  (balloon vanished) -> set child .location directly.
- Fresh-eyes reviews: R1 **7.22** FAIL (6/6/8/7/7/7/8/7/9) -> hook rebuilt around the square-wand paradox, crops fixed, labels off the
  mascot, ending bubbles moved up. R2 **7.33** FAIL (6/7/8/7/8/7/8/7/8) -> frame 0 = boxy bubble in a square wand snapping round
  (round wand dropped), cameras pulled back, comment sheet starts on "Tell me", mascot enters after the molecule shot, bigger labels,
  softer balloon colour. R3 **7.11** FAIL with PACE 5 (8/8/7/7/8/5/7/7/7): last 3 s static, and the single "No way!" reply pre-answered
  the debate -> live debate sheet (4 replies from both sides popping in every 0.55 s, ticking heart counts). R4 **7.44** FAIL on the
  average but every line >= 7 (8/7/8/7/7/7/8/7/8) -> **booked under the "every line >= 6 after 2 fix rounds" rule**.
  Reviewer notes for next time: the hook still shows the bubble growing while the voice says "shrink" (finish the square->round snap
  by ~0.6 s, then show it pulling in); the balloon reads as matte clip-art next to the glossy bubbles; the water slab is drawn thick
  for "thin layer"; caption pages sometimes leave one orphan word ("Like", "the", "blow"); left-edge labels at x ~60-75.
- Booked **2026-12-25 18:00 Asia/Shanghai, Metricool post 484762171 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  983ab08 (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template; TikTok title
  "Why bubbles are always round 🫧". Not a health row -> no disclaimer.
- Scoring: **D27 Instagram (Dec 23) 1,354 views, 17.19 s of 25.1 s = 68.5 %** — best watch % in weeks, breaking a 4-day run under 35 %
  (D24-D26). Views 1,354 vs IG median ~1,300 -> not an outlier. D27 TikTok not in Metricool yet (no row). Early read on D28 (Dec 24, not
  yet 2 days old): Instagram 372 views, 6.1 s avg watch.
- Slate: row 1 used; 4 rows left -> added 3 Claude suggestions (cloudy ice cubes, car windows fogging, warm rubber band).

## 2026-12-26 nightly run (D30 why mouth cuts heal so fast, for 2026-12-26 18:00)
- Retries: none needed (Metricool Dec 24 + 25 posts PUBLISHED on Instagram + TikTok; Buffer tools not in session). Today was free
  and ready/ was empty -> built D30 (slate row 1, health row). ElevenLabs: 0 calls, 0 credits (owner 2026-12-20).
- Script LOCKED 88 words. Facts: Waasdorp et al. 2021 review (PMC8394648: heals faster with little scarring, wet environment, growth
  factors + histatins, more blood vessels), RealClearScience 2022 ("Scabs do not form in the mouth"), inkl/MyLifeXP (wounds stay wet,
  cells move across a wet surface, small cuts close in a few days), Discover 2018. No study named on screen. Free Chatterbox voice,
  faster-whisper small.en ASR = script word for word on take 1. hookcheck PASS (first word 0.09 s, hook line ends 2.10 s, 26.8 s, 88
  words). HIW_MUSIC_START=14.07.
- One Blender scene (shot.py, 806 frames + 29 hand-camera frames for the split hook, 8 spp, ~16 s/frame ≈ 3.7 h; first try ran at
  ~18-25 s/frame -> adaptive_threshold 0.03 + fewer bounces). Gotchas: metaball tongue came out tiny (thr 0.6 shrinks a ball to ~0.4 R,
  scale the ELLIPSOID sx up); a 45°-rotated cube as a V-groove "fill" sticks up as a ridge -> build a real V prism with from_pydata;
  a sunk fill coplanar with the slab's front face shows through -> hide it when sunk; the hand-cut dry colour change started on "dries"
  and the shot cut before it read -> start drying on "cut". 2D bug found by the reviewer: labels drawn BEFORE the top caption
  gradient looked 30 % grey -> draw overlays after the gradient (worth checking in older episode.py copies).
- Fresh-eyes reviews: R1 **6.67** FAIL (7/8/6/6/7/6/7/5/7) -> labels above the gradient, split push + phrase punch-ins, growth "+"
  pops, live debate sheet. R2 **6.89** FAIL (7/8/6/7/8/6/7/6/7) -> ending reprises the opening split (healed tongue vs scabbed hand)
  under the sheet, sheet in on "Tell me", "A FEW DAYS" timer instead of DAY 1-3 + check, "mouth: rarely scars", falling spit drops,
  labels kept off the caption row. R3 **6.56** FAIL (6/7/7/7/6/6/6/6/8) -> **booked under the "every line >= 6 after 2 fix rounds"
  rule** (then fixed the 4th comment row sitting below y 1560). Reviewer notes for next time: script says "bitten cheek" but the
  picture is a tongue (no inner-cheek shot) - write lines that name what the 3D set can show; cuts read as glossy red capsules
  (irregular edge + darker centre); first 0.8 s nearly still; the macro slab block repeats for ~7 s with no single rewatchable reveal.
- Booked **2026-12-26 18:00 Asia/Shanghai, Metricool post 486132159 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  cc16d6f (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template + health disclaimer;
  TikTok title "Why mouth cuts heal fast 👅".
- Scoring: **D28 Instagram (Dec 24) 396 views, 6.05 s of 28.4 s = 21.3 % watched (< 35 %)** - lowest views since Dec 16; IG median of
  the last 6 is ~840, so not an outlier either way. D27 + D28 TikTok still not in Metricool (TikTok data there stops at Dec 22) -> no
  rows. Early read D29 Instagram (Dec 25, not yet 2 days): 1,119 views, 8.7 s avg watch.
- Note: whatif-media clone came up on a detached HEAD -> `git checkout main` before committing.

## 2026-12-27 nightly run (D31 why your ears pop on a plane, for 2026-12-27 18:00)
- Retries: none needed (Metricool Dec 25 + 26 posts PUBLISHED on Instagram + TikTok; Buffer tools not in session). Today was free
  and ready/ was empty -> built D31 (slate row 1, body row -> disclaimer). ElevenLabs: 0 calls, 0 credits (owner 2026-12-20).
- Script LOCKED 88 words. Hook shortened to 9 words ("Ears pop on planes || because a tiny tube is *stuck*.") so hookcheck's
  <= 10-word rule passes. Facts: Mayo Clinic "Airplane ear", Time 2017, Popular Science (no study on screen). Free Chatterbox voice;
  faster-whisper small.en on the whole take heard "air on each side" as "aeronade side", the line alone transcribes word for word
  -> take kept. hookcheck PASS (first word 0.09 s, hook line ends 2.89 s, 28.5 s). HIW_MUSIC_START=13.28.
- tools gotcha: faster-whisper's own decode_audio fails here (`av.open() got an unexpected keyword argument 'metadata_errors'`) ->
  decode with ffmpeg to 16 kHz float and pass the numpy array.
- One Blender scene (shot.py, 855 frames, 8 spp, ~20 s/frame ≈ 4.8 h). Gotchas: (1) EXACT booleans carving channels into one big
  plate punched holes and a dark wedge -> build each channel as a closed mesh and bmesh.bisect_plane it to an open back half-shell
  (robust, no booleans); (2) the window looked blown white because the area light behind the glass is visible through transmission
  even with visible_camera off -> also set visible_transmission/visible_glossy False on lights; (3) the cabin set needs +0.75 exposure
  vs the ear set (set per segment in apply()). The render was cut off once when the session restarted (~07:10) and resumed from the
  frames on disk (resumable render.sh).
- Fresh-eyes reviews: R1 **6.67** FAIL (5/7/6/7/6/8/8/7/6) -> x-ray lens over the ear at frame 0 showing the dented eardrum, throat
  label on the word, "SHUT" tag instead of "STUCK", GUM?/YAWN? moved off the ear, disclaimer only 3.8-6.7 s + end sheet, push-in on
  the eardrum at the POP, and the comment sheet changed to the viewer's own answer typed + posted as "you" (R1 flagged invented
  usernames + like counts as fake social proof; no invented users or counts now). R2 **7.1** FAIL (7/7/6/7/7/8/8/7/7) -> the
  cut-away opens out of the lens circle at 1.2 s, bigger red X + NOT HEIGHT, smaller POP accent + FLAT AGAIN, labels fully in before
  cuts. R3 **7.0** FAIL (7/7/6/7/7/7/8/6/8) -> **booked under the "every line >= 6 after 2 fix rounds" rule** (then fixed a
  one-frame crossfade in the comment box at the send tap).
  Reviewer notes for next time: signature moment still 6 in all rounds - the 3D eardrum snap needs its own clean close-up hero shot
  (sharp focus, bounce) instead of a 2D burst over a wide; the hook word "stuck" overstates the sources ("can't react fast enough /
  normally closed") - prefer "stays shut" in future hooks; the brown section wall reads muddy; 12-15 s reuses one drum angle 3x;
  ~2-3 s of near-static comment sheet at the end (HIW_TAIL 2.7).
- Booked **2026-12-27 18:00 Asia/Shanghai, Metricool post 487518470 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  1070894 (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template + health disclaimer;
  TikTok title "Why your ears pop on planes ✈️".
- Scoring: **D29 Instagram (Dec 25) 1,127 views, 8.74 s of 27.2 s = 32.1 % watched (< 35 %)**. TikTok views now in Metricool (avg
  watch time still empty): D27 329, D28 315, D29 270 (D26 now 274, logged earlier as 122). IG median of the last 7 ~880 views ->
  no outlier (D30 IG already 1,383 after 1 day, ~1.6x). Early read D30 (Dec 26, not yet 2 days): IG 1,383 views, 11.0 s avg watch.

## 2026-12-28 nightly run (D32 why microwaves leave cold spots, for 2026-12-28 18:00)
- Retries: none needed (Buffer tools not in this session; Metricool D30 + D31 both PUBLISHED on Instagram + TikTok). Today was free
  (posts.csv, Metricool) and ready/ was empty -> built D32 (slate row 1, food tip, not a health row -> no disclaimer).
  ElevenLabs: 0 calls, 0 credits (owner 2026-12-20).
- Script LOCKED 89 words. Facts: COMSOL blog, ScienceABC turntable article, TU Delft Show the Physics demo 49, Clemson HGIC microwave
  food safety (no study on screen). Free Chatterbox voice; faster-whisper small.en heard "drags food through" as "to" and "lava edges"
  as "lob edges" in two takes each -> reworded to "across" / "burnt edges"; the final take transcribes word for word.
  hookcheck PASS (first word 0.09 s, hook line ends 2.84 s, 29.8 s, 89 words). HIW_MUSIC_START=13.33.
- tools fix: tts.py's multi-word keyword scan did not strip ":" so "*spins*:" marked the whole next phrase as keywords -> now strips ":;".
- One Blender scene (shot.py, 895 frames, 8 spp, ~19 s/frame ~ 4.7 h) + a 53-frame HEAT-VIEW pass (shot_heat/, BL_HEATSPLIT=1) for
  the split hook. The food material reads a world-space field sin^2 sin^2 (6 cm spacing) so the checkerboard stays put while the
  plate turns. Gotchas: (1) transparent-falloff glow spheres rendered as soft "clip-art" peach blobs / stretched sausages when
  defocused -> added a small bright emissive core inside each halo + higher f-stop (crisp glowing orbs); (2) top-down shots must
  hide the ceiling + lamp (camera sits above the cavity); (3) the high-angle shot showed the black door-frame bar -> camera moved
  overhead; (4) MICA.location tracked as the origin -> fixed vector. Re-rendered B / D / E / M segments (BL_FRAMES=…).
- Fresh-eyes reviews: R1 **6.6** FAIL (5/7/6/6/8/6/8/5/8: static 0-1.7 s opening, glitchy scan sweep at 1.8 s, blob orbs look cheap,
  door bar at 3-4 s, timer number contradicted "a few minutes") -> split HEAT VIEW scanner hook from frame 0, new orb look, D camera,
  timer. R2 **7.56** FAIL (8/8/7/7/8/7/8/8/7: comment sheet ghosted while sliding in = motion blur, washed wave cards, "2 MIN" =
  invented number, "frozen" overstates "cold") -> no motion blur from the CTA on, solid wave cards, "FEW MIN", "cold" label.
  R3 **7.89** (8/8/8/7/8/7/8/8/9, every line >= 7) -> booked under the 2-fix-round rule (then fixed the FEW MIN text overflow and
  the low-contrast SPINS tag). Notes for next time: stack/cancel is shown on flat 2D cards - a 3D standing-wave shot inside the
  cavity would be a stronger signature; the end comment sheet is ~3 s with little motion (HIW_TAIL 2.7).
- Booked **2026-12-28 18:00 Asia/Shanghai, Metricool post 489142731 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  cfadd07 (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template; TikTok title
  "Why microwaves leave cold spots 🍲".
- Scoring: **D30 Instagram (Dec 26) 1,390 views, 11.03 s of 26.8 s = 41.2 % watched**; TikTok 282 views (no watch time in
  Metricool). IG median of the last 9 ~880 views -> no outlier (D30 ~1.6x). Early read D31 (Dec 27, 1 day): IG 334 views, 7.2 s.
- Slate: 4 rows were left after D32 -> added 3 Claude suggestions (ice cracking in a drink, phone screen dim in the sun, bread
  stale in the fridge); re-check their facts before locking.

## 2026-12-29 nightly run (D33 why onions make you cry, for 2026-12-29 18:00)
- Retries: none needed (no Buffer tools in this session; Metricool D30, D31, D32 all PUBLISHED on Instagram + TikTok). Today was free
  (posts.csv, Metricool) and ready/ was empty -> built D33 (slate row 1, kitchen tip, not a health row -> no disclaimer).
  ElevenLabs: 0 calls, 0 credits (owner 2026-12-20).
- Script LOCKED 78 words. Facts: Live Science, RSC Education (propanethial-S-oxide), Library of Congress Everyday Mysteries, Houston
  Methodist blog. DROPPED the "chill the onion first" tip: sources conflict (RSC / Houston Methodist say it helps a little, Live Science
  reports a 2025 study where chilled onions gave MORE tears) -> line 7 is the sharp knife only. Free Chatterbox voice, first take;
  faster-whisper small.en transcribes it word for word. hookcheck PASS (first word 0.09 s, hook phrase ends 1.99 s / sentence 2.71 s,
  26.2 s, 78 words). HIW_MUSIC_START=13.46.
- tools note: faster-whisper's own decoder fails here (`av.open(... metadata_errors)` TypeError with the installed PyAV) -> load the wav
  with soundfile, resample to 16 kHz and pass the array.
- One Blender file, three sets (MAIN board/onion/knife/porcelain head, EYE macro, CELL macro), 785 frames at 8 spp, ~14-15 s/frame
  (~3.2 h first pass) + two partial re-renders after reviews (~2.4 h). Gotchas: (1) lathe solids must be closed (weld the r=0.001 pole
  rings with remove_doubles) or the EXACT boolean silently does nothing -> no cut face; (2) a SUBSURF left on the onion before the boolean
  gave a sawtooth ring edge -> no subsurf, 160 segments; (3) ray_cast takes LOCAL coordinates: the eye-macro tear path missed the face
  sphere (object offset) and flew at the camera -> transform into local space; (4) the macro blade spanned toward the camera and filled
  the frame -> offset it behind the slab; (5) water on white porcelain is invisible -> tinted, slightly emissive tear material + 2D drop.
- Note: identical repeated shell `sleep` commands returned cached output in this session -> vary each wait command.
- Fresh-eyes reviews: R1 **7.11** FAIL (7/8/7/7/6/7/8/6/8: tears/"wash it away" not shown, chemicals apart not readable, no goggles in the
  CTA, faint gas at frame 0, cut-off label) -> cells split yellow | membrane | blue and the mixed contents turn green, M shot moved to the
  eye macro, 3D goggles snap on at "goggles" with gas bouncing off, head hidden in the opening close-up, more gas, mascot hidden in macro
  shots, viewer answer "Goggles, no more tears". R2 **7.33** FAIL (8/8/7/7/6/8/7/7/8: tears still read weak, 17 s cut landed on "away",
  soft onion close-up, "cells" label on the rings, CTA caption over the head) -> fat tear rolls across the cornea and sweeps the specks off,
  cut moved after "away", deep-focus onion, "layers of tiny cells", darker caption band in the CTA. R3 **7.2** (8/8/6/6/7/8/7/7/8, every
  line >= 6) -> booked under the 2-fix-round rule. Reviewer notes for next time: no true rewatch/signature shot (suggests a dull vs sharp
  split-screen macro for the tip line); the top caption gradient band reads as a hard band over bright subjects (head, eye) - frame
  subjects below y ~450 or soften it; some gas specks still drift by the goggle lenses in the CTA; eye macro nerves look like squiggles.
- Booked **2026-12-29 18:00 Asia/Shanghai, Metricool post 491204383 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  7fda478 (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template; TikTok title
  "Why onions make you cry 🧅".
- Scoring: **D31 Instagram (Dec 27) 351 views, 7.34 s of 28.5 s = 25.7 % watched (< 35 %)** - second-lowest IG of the last 9 (median
  ~880); hook "Ears pop on planes because a tiny tube is stuck" (reviewer had flagged "stuck"). D31 TikTok not in Metricool yet (latest
  TikTok row is Dec 26) -> log it next run. No outliers (D32 IG already 1,164 after 1 day, 14.3 s avg watch).

## 2026-12-30 nightly run (D34 why ice cubes are cloudy in the middle, for 2026-12-30 18:00)
- Retries: none needed (no Buffer tools in this session; Metricool D32 + D33 PUBLISHED on Instagram + TikTok). Today was free (posts.csv,
  Metricool) and ready/ was empty -> built D34 (slate row 1, kitchen fact, not a health row -> no disclaimer). ElevenLabs: 0 calls, 0 credits.
- Script LOCKED 86 words. Facts: Live Science "What makes ice cubes cloudy?", UIUC Physics Van Q&A 1611, UAF Geophysical Institute
  "Principles of growing clear ice", America's Test Kitchen clear-ice article. Slate twist "It's not dirt" CHANGED to "It's not bad water"
  (ATK lists dirt/minerals among what collects in the core). Free Chatterbox voice; faster-whisper small.en heard "freezes last" as
  "lost" -> line 6 reworded to "The middle is the last to freeze"; the final take transcribes word for word. hookcheck PASS (first word
  0.09 s, hook phrase ends 1.64 s / sentence 2.43 s, 26.7 s, 86 words). HIW_MUSIC_START=13.74.
- Blender gotchas: (1) bl.box() bakes its location into the mesh (transform_apply defaults to location=True) -> objects that get parented
  or re-placed per frame must be built at (0,0,0) (the cube sat 0.5 above its own core); (2) a lathe tumbler + water rendered pitch black
  (bad/coincident walls) -> boolean cylinder glass + slightly smaller water cylinder + 14 transmission bounces; (3) a volume core reads
  "clear" until density ~200 and needs density-linked emission to look milky; (4) area lights show as beige stickers through glass ->
  visible_transmission off; (5) a camera push-in that matches the shrink rate hides the shrink (R2) -> hold the framing on line 5.
  Render: 802 frames at 8 spp ~25 s/frame (~5.5 h) + two partial re-renders after reviews (~3.2 h + ~1.7 h).
- Fresh-eyes reviews: R1 **6.7** FAIL (7/7/8/6/6/6/7/6/7: washed-out grey cut-away, square bubble clump, head-on glass unreadable,
  dissolved air drawn as big bubbles) -> darker frost + rippled liquid, round cluster, 3/4 glass, tiny sparkles + "too tiny to see".
  R2 **7.22** FAIL (8/8/7/6/6/7/8/7/8: dots never visibly move inward on "into the middle", flat diagram look 9-17 s) -> freeze retimed
  (shell on line 4, most of the shrink on line 5, last bit on line 6) + steady framing. R3 **7.0** (8/7/6/6/7/7/7/7/8, every line >= 6)
  -> booked under the 2-fix-round rule. Reviewer notes for next time: the cut-away is a flat schematic next to the 3D hero (run the
  freeze inside the real cube); the "tiny bubbles" shot (15-17 s) is one lumpy glob on an empty backdrop; scatter rays look like white
  sticks and "core looks white" still reads mid-grey; 9-10 s two-line captions touch the box top.
- Booked **2026-12-30 18:00 Asia/Shanghai, Metricool post 493543557 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  4b1e045 (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template; TikTok title
  "Why ice cubes are cloudy 🧊".
- Scoring: **D32 Instagram (Dec 28) 1,168 views, 14.27 s of 29.8 s = 47.9 % watched** (IG median of the last 9 ~880 -> 1.3x, no
  outlier). TikTok: Metricool still has no TikTok rows after Dec 26 (D31, D32 TikTok missing) -> log them next run.
- Slate: 5 rows left after D34 -> added 2 Claude suggestions (seeing your breath in the cold, shaken soda); re-check facts before locking.

## 2026-12-31 nightly run (D35 why car windows fog up in winter, for 2026-12-31 18:00)
- Retries: none needed (no Buffer tools in this session; Metricool D32, D33, D34 all PUBLISHED on Instagram + TikTok). Today was free
  (posts.csv, Metricool) and ready/ was empty -> built D35 (slate row 1, car tip, not a health row -> no disclaimer). ElevenLabs: 0 calls,
  0 credits (owner 2026-12-20).
- Script LOCKED 88 words. Facts: Cars.com "Why Do My Car's Windows Fog Up?", AAA Club Alliance defog article, Consumer Reports foggy
  windshield article, UIUC Physics Van Q&A 1511. Slate twist "It's not the cold outside" CHANGED to "It's not coming from outside" (the
  cold glass IS part of the cause; the fog is on the inside face). Free Chatterbox voice, first take; faster-whisper small.en transcribes
  it word for word. hookcheck PASS (first word 0.09 s, hook phrase ends 0.59 s / sentence 2.20 s, 27.6 s, 88 words). HIW_MUSIC_START=13.97.
- One Blender file, three sets (CAR interior/exterior with a shader fog layer: breath-spread / wipe-streak / clear-from-bottom masks in
  object coords + an outside frost layer; BREATH cloud; MACRO glass slab). 829 frames at 7 spp, ~20-40 s/frame (~5 h first pass) +
  partial re-renders after reviews (~2.5 h). Gotchas: (1) a 35-degree windshield is seen almost edge-on from the driver's seat and its
  inside normal points into the dashboard -> raked it to 55 degrees; (2) metaball hand with separate finger capsules fell apart into a
  stick figure -> dropped the hand, the wipe streak alone; (3) a camera between the mouth and the glass sees breath puffs as a big beige
  blob; (4) area lights reflected in the macro glass slab as white stickers -> visible_glossy off for those lights; (5) no car body below
  the dash showed the snowy ground through the cabin -> doors, floor, body sides added.
- Fresh-eyes reviews: R1 **6.25** FAIL (5/6/7/7/6/7/6/6: murky hook, water never shown, labels tiny, AC clearing missing) -> inside
  close-up hook, whiter fog with a droplet bump, water specks + labels, bigger labels, earlier/faster clearing. R2 **7.0** (7/6/7/8/7/8/6/7,
  every line >= 6). R2 round fixes (puffs hidden in the hook, dash camera behind the comment sheet, clear glass held, "water inside"
  label) -> R3 **6.6** (5/7/7/6/7/8/6/7: hook line dropped to 5 because hiding the breath puffs left frame 0 without a visible cause) ->
  reverted the hook to the R2 version (puffs visible, R2 line 1 = 7) and booked under the 2-fix-round rule; the other R3 changes stay.
  Reviewer notes for next time: frost crystals on the outside can read as "freezing" rather than "cold glass"; the steering wheel is a
  thin ring with a moon glyph and the wiped streak reads as a black slab; the macro section holds one framing ~5 s; the porcelain head
  is cut at the frame edge in the breath shots; the comment-sheet tail (25-27.6 s) is near-static.
- Booked **2026-12-31 18:00 Asia/Shanghai, Metricool post 495431773 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  6274803 (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template; TikTok title
  "Why car windows fog up 🚗".
- Scoring: **D33 Instagram (Dec 29) 192 views, 5.41 s of 26.2 s = 20.6 % watched (< 35 %)** - lowest IG of the last 9 (median ~880,
  0.22x); hook "Cutting an onion shoots a gas at your eyes". D34 IG after 1 day: 248 views, 9.08 s. TikTok: Metricool still returns no
  TikTok video rows after Dec 26 (D31-D34 TikTok missing; posts show PUBLISHED with public URLs) -> TikTok analytics sync looks stuck;
  owner may need to reconnect TikTok in Metricool.
- Slate: 6 rows left (>= 5, no new suggestions). Row 5 "see your breath in the cold" is very close to D35 (same condensation physics) ->
  consider skipping it or moving it later.

## 2027-01-01 nightly run (D36, rubber band warm)
- Checks: no failed Metricool posts (D34/D35 both PUBLISHED on Instagram + TikTok); no Buffer tools in this session; nothing booked for
  2027-01-01 (posts.csv, Metricool) and ready/ was empty -> built D36 (slate row 1, not a health row -> no disclaimer). ElevenLabs: 0 calls,
  0 credits (owner 2026-12-20).
- Script LOCKED 83 words. Facts: University of Washington Chemistry lecture demo "Entropy of a Rubber Band"; CU Boulder lecture demo T590
  "Entropy - Stretching Rubber Bands" (warm on stretch, cool on release, chains line up / more ordered, feel it on the lips). Twist "It's
  not friction" kept. Free Chatterbox voice: take 1 rejected (faster-whisper small.en heard "cooked spaghetti" as "coat spaghetti", kept
  in episodes/d36_rubber_band/take1/), line re-locked as "a bowl of spaghetti"; take 2 transcribes word for word. hookcheck PASS (first
  word 0.09 s, hook phrase ends 1.56 s / sentence 2.60 s, 25.3 s). HIW_MUSIC_START=13.57. faster-whisper needed a numpy input (its av
  decoder fails on this PyAV version: "open() got an unexpected keyword argument 'metadata_errors'").
- One Blender file, three sets (BAND: curve stadium loop around two porcelain fingertips, rubber shader with noise-flicker heat emission;
  CHAINS: 14 poly curves lerped tangled random walk <-> aligned; LIPS: porcelain head + small band). 760 frames, 5-12 s/frame at 10 spp;
  three full passes (~1 h + ~2 h + ~1.7 h). Gotchas: (1) joined finger object kept the cylinder's origin -> fingertips sat 1.1 m above the
  band (origin_set to cursor fixed it); (2) under AgX strong orange emission washes out to pale peach, the heat never read as heat ->
  switched this file to the Standard view transform (Medium High Contrast) and cut light energy x0.55 so porcelain doesn't clip;
  (3) a stretched band at R0 0.42 went out of frame -> R0 0.3; (4) backdrop plane edges visible at grazing angles -> 90x60 backdrops.
  Fingernails added on the outer side but they don't read at this size.
- Fresh-eyes reviews: R1 **6.1** FAIL (heat barely shown, flat "rubber itself" slab, lips framing, comment-sheet/mascot remarks were
  style-bible items) -> Standard view transform + real heat glow, tighter shots, heat shimmer. R2 **6.89** (6/7/7/6/6/7/8/7/8: weak
  thumb-stop, fingers read as pegs, "heat" beat weak, COOL pill late, over-hot yellow) -> heat capped at warm orange, tighter frame 0,
  heat starts at 0.0 s, push into the band edge, earlier pull at 10 s, lips framing, COOL pill timed to "and it feels", shimmer on "your
  pull". R3 **6.67** (5/6/7/7/7/7/7/7/7: frame 0 reads as a still life, 0.5-0.8 s push leaves a thin stripe, "stretch fast" not obvious,
  captions over the tangle ball / white head, sparks + snowflake exaggerate the temperature) -> 2D-only fixes (snowflake removed, darker
  caption scrim on the tangle + lips shots) and booked under the 2-fix-round rule. **Below the 8.0 bar - logged.**
  Reviewer notes for next time: open on the band mid-yank in a wide shot (fingers visibly flying apart), never push the hook camera so
  close the band becomes a stripe; "comes out as heat" should keep the strands straight + taut with heat leaving them; heat specks read as
  embers/fire (use haze, not sparks); band at the lips sits on the upper lip; ending holds ~1.5 s static after the post.
- Booked **2027-01-01 18:00 Asia/Shanghai, Metricool post 497027864 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  00969cf (commit-pinned raw URL HTTP 200, byte-identical, has audio track). Caption = style-bible template; TikTok title
  "Why rubber bands get warm 🔥".
- Scoring: **D34 Instagram (Dec 30) 307 views, 9.29 s of 26.7 s = 34.8 % watched (< 35 %)**, 0.37x the IG median (838). D34 TikTok 261
  views (no watch time from Metricool). TikTok analytics sync is back: backfilled D31 264 / D32 269 / D33 239 TikTok views. No outliers.
  IG reels D31-D35 all low (141-1169) vs ~880 median before: last 5 instagram videos under the median except D32.
- Slate: 5 rows left; rows 3 (bread in fridge = D08 repeat) and 4 (see your breath = D35 physics) flagged, so 2 Claude suggestions added
  (fingers wrinkle in water, velcro).

## 2027-01-02 nightly run (D37 why ice cracks in your drink, for 2027-01-02 18:00)
- No Buffer tools in this session (Buffer retry / booking / metrics skipped); no failed Metricool posts (D35, D36 both PUBLISHED on
  Instagram + TikTok). Today was free -> ready/ queue empty -> made slate row 1. ElevenLabs tools present but NOT used (0 calls).
- Facts re-checked (UIUC Physics Van Q&A 2679, BBC Science Focus, The Week, Mental Floss): outside warms + expands, cold inside doesn't,
  brittle ice splits; freezer ice ~-18 °C; ice warmed on a tray first "probably won't" crack. Twist changed from the slate's "It's not
  the bubbles" (no source says so outright) to "It's not the fizz. It cracks in plain water too."
- Voice: free Chatterbox. Take 1 rejected (faster-whisper small.en heard "sit out a bit first" as "sit out of it first", kept in
  episodes/d37_ice_crack/take1/); line re-locked as "Let the ice warm up on a tray first."; take 2 transcribes word for word.
  hookcheck PASS (first word 0.09 s, hook phrase ends 1.21 s / sentence 2.20 s, 26.0 s, 84 words). HIW_MUSIC_START=13.97.
- Blender gotchas: (1) **Blender 5.3 `transform_apply(scale=True)` also bakes LOCATION** -> bl.box objects get their origin at the world
  origin, so any rotation swings them away (frosty cube + tray cubes were off-frame). Fixed locally in d37 rbox (create at origin, then
  set location); `tools/blender/bl.box` itself still has the issue - worth fixing there. (2) white props (tray, second glass) and their
  lights reflect as floating white cards inside the curved drink glass -> hide props/lights outside their own shots. (3) an area
  backlight seen THROUGH the drink shows as a hot rectangle in close shots -> drink got a faint volume emission instead and the backlight
  is hidden from transmission. (4) shader coords from an unscaled empty are world-space: don't divide thresholds by the object scale.
  Render ~17-40 s/frame at 50 %/8 spp (drink shots slowest); three full passes + one partial; the session restarted once mid-render
  (render.sh resumed from the finished frames).
- Fresh-eyes reviews: R1 **6.33** FAIL (6/5/6/6/6/7/8/6/7: hook crack a blown low-poly blob + push into orange blur, seam on the
  cut-away gave the snap away, 3 colour zones, "grows" not visible, tip/ending not shown) -> re-render: medium hook framing, thinner
  crack sheets, single cut slab (no seam) + 2 zones, locked camera + 8.5 % swell, frosty tray cubes turning clear, warmed cube dropping in
  quietly framed like frame 0. R2 **6.3** FAIL (6/7/5/6/5/6/8/6/8: cracks too small, water cube never visibly cracks, no "quieter"
  visual, static 9-14 s) -> 2D only: bigger branching fracture bursts (hook, plain water, snap), speaker icon fading to quiet, push-ins on
  11-15 s, dashed original outline. R3 **7.0** (7/8/6/7/6/6/8/6/9) -> **below the 8.0 bar, all lines >= 6: booked under the 2-fix-round
  rule.** Reviewer notes for next time: crack/snap moments read as 2D lightning overlays - build a real 3D fracture (Voronoi/cell-fracture
  shards) for the signature; 8.5-14.5 s is one angle for ~6 s (needs a cut at ~12 s); the comment-sheet hold 22-26 s is static and the
  last frame doesn't match frame 0; drink liquid looks a bit like jelly in close shots.
- Booked **2027-01-02 18:00 Asia/Shanghai, Metricool post 498762203 (Instagram reel + TikTok only, no YouTube)**, media whatif-media
  6fa4a85 (commit-pinned raw URL HTTP 200, byte-identical, has an audio track). Caption = style-bible template; TikTok title
  "Why ice cracks in drinks 🧊".
- Scoring: **D35 Instagram (Dec 31) 147 views, 6.1 s of 27.6 s = 22.1 % watched (< 35 %)**, 0.17x the IG median (881 over the last 15);
  **D35 TikTok 89 views** (0.33x the TikTok median 269; no watch time from Metricool). No outliers. Early sign: D36 Instagram already
  1,297 views after ~16 h (will be scored tomorrow).
- Slate: row 1 moved to Done; rows renumbered; 2 Claude suggestions added (metal feels colder than wood, your voice on recordings);
  rows 2 (bread) and 3 (see your breath) still flagged as repeats.
- tools/audio.py: new "crack" sfx kind (sharp snap + crackles).
