# ★★★★★★★★★ OWNER DIRECTION 2026-12-20 — FREE VOICE ONLY, INSTAGRAM + TIKTOK ONLY (overrides everything below)
- **Voice:** the free Chatterbox voice (`python3 ../../tools/tts.py`, HIW_HEAD=0.12 HIW_TAIL=2.7) for every video. Do NOT use
  ElevenLabs at all (no speech, no credits), even when its tools are available. This replaces the 2026-12-15 "voice stays Mark" note.
- **Channels:** book Instagram (reel) + TikTok only. Never book YouTube (Buffer or Metricool). D24 (2026-12-20) was the last
  YouTube upload.

# OWNER NOTE 2026-12-15 — VOICE STAYS THE SAME
The voice is ALWAYS ElevenLabs "Mark - Natural Conversations" (UgBBYS2sOqTuMpoF3BR0, eleven_v4, one take), even when we copy
another creator's style (owner is studying @speedy_devv's reels to raise quality: copy their visuals/pacing/hooks, never their voice).

# ★★★★★★★★ OWNER DIRECTION 2026-12-15 (afternoon) — REPLICATE THE speedy_devv STYLE BIBLE 1:1 (howitworks/STYLE_BIBLE.md)
Read STYLE_BIBLE.md in full; it is the visual spec now and wins over every section below where they disagree. Owner's choices:
- **Voice:** final videos = ElevenLabs Mark (one take, script locked). **Prototypes / tests / format experiments = the free
  Chatterbox voice** (`python3 ../../tools/tts.py`) — never spend ElevenLabs credits until the video is locked ("fixed cut").
- **Mascot: OUR OWN** presenter in the same role (bottom-centre, cropped at the waist, 22-28 % of frame height, slides up at
  ~5-8 s, one pose per beat: present / point up / shield eyes / binoculars-or-look / stop hand / wave / thumbs up). It must NOT
  copy his look (no brown quiff + green mirrored sport sunglasses + red tee). Assets: howitworks/mascot/ (see README there).
- **Ending: the bible's CTA ending, NO loop.** Last ~3 s = fake Instagram comment sheet (binary question, a comment typing the
  one-word answer, send tapped) OR share sheet (named person, "Sent"); mascot waves / thumbs up; last frame is a static CTA.
  The script's last line should SAY the CTA ("Genius or mistake? Tell me in the comments.").
- **Layout layers:** captions top ~25 % (baseline y ~ 350), subject in the middle ~45 %, bottom ~30 % kept for the mascot +
  Instagram's own UI. Hook = 3 different shots in 3 s (hero wide 0-1.2 s, exploded labelled layer stack 1.2-2.4 s, a scale
  shot 2.4-3 s). Then 3-4 explain beats (hero close-up / fake UI or macro / comparison / big-number reveal), shot change on
  each caption phrase. One white UI scene per video to break the dark rhythm.
- **Captions:** engine `BibleCaptions` (spec in STYLE_BIBLE.md "Captions spec"): grey earlier words, white current word, the
  PAYOFF word of each phrase (script *keywords*) in a thin blue box with 2 handle dots, fade+de-blur entry, crisp first word.
- **Post caption template:** hook question word for word + "More how-it-works every day." + "Follow for more." — no hashtags.
- Length stays 25-33 s (the bible's "25-33 s version" checklist). Fresh-eyes review = REVIEW.md + the bible's checklist.

# ★★★★★★★ OWNER DIRECTION 2026-12-15 — "UP THE QUALITY": THE @speedy_devv RULES (overrides anything below it disagrees with)
Owner asked to raise quality by copying what works for @speedy_devv (292k followers; touchscreen 18.4M, phone keyboard 10.9M,
Elon "Terafab" 8.0M, open server 3.3M, gaming-PC build 1.6M). Full research: reports/speedy_devv_breakdown.txt.
Copy their visuals, pacing, hooks, captions and endings. NEVER their voice: ours stays ElevenLabs Mark (note above).
Length stays 25-33 s (their winners run 69-92 s, but they win despite length; our watch % data favours short).
1. **Frame 0 has a readable caption word, fully visible at 0.0 s** (no fade-in): use engine `SelectCaptions` (first word
   shown from frame 0). Voice starts on frame 0 (HIW_HEAD stays 0.12, captions don't wait for it).
2. **Hook question finished by 3.0 s, 8-13 words** (~4 words/s). hookcheck still applies.
3. **Hook with stakes**: a thing the viewer owns or uses daily (phone, screen, PC, fridge, earbuds), a famous name, money,
   danger, a superlative, or "what if". Never a plain "how does X work" with no tension.
4. **3 distinct images by 3.0 s** (a cut or a big visual change every 1-1.5 s in the hook), then a change at least every 3 s.
5. **Signature = the EXPLODED VIEW at ~1.5 s**: the hero splits into labelled layers/parts (their #1 screenshot moment
   in every winner). Plan it in prompt.md for every video: which parts, in what order, with thin white leader-line labels.
6. **Captions = their look**: top-centre, word by word, CURRENT word bold white inside a thin blue "selected text box"
   with corner handles, earlier words grey, max 4 words per line, phrases hard-cut (no crossfade). Engine: `SelectCaptions`.
   (This replaces Captions(solid=True) for new episodes.)
7. **Labels**: small white sans or mono text with thin leader lines to the part, or dark rounded tags. Never on top of the
   object, never yellow-on-cream. Max 1 dark background + 1-2 accent colours per scene.
8. **Hero look**: glossy product-shot lighting (key + strong rim), hard-surface objects rendered clean; avoid milky
   frosted x-ray bodies and blobby metaball anatomy (D21/D22 reviewers: "blob on a peg neck", "milky blobs"). Body topics:
   a clean stylised cut-away or an exploded stack of layers instead of a see-through mannequin.
9. **End with comment fuel**: last ~2 s show a two-sided question visually (scale / VS split / YES-NO) and the caption
   asks it ("Genius or mistake? Tell me in the comments"). The Buffer caption asks the same question. A small debatable
   or "you forgot X" detail is fine (never a false fact).
10. **Topics**: prefer everyday devices and famous-name / what-if stakes over niche internals (their dev-tool reels sit at
   50-300k, device + famous-name reels at 1M+). Keep the owner's "super common, I've always wondered" rule.
Not adopted yet (owner decision pending): a recurring 3D mascot entering from the bottom edge (~8 s and at the end).

# ★★★★★★ OWNER DIRECTION 2026-12-09 — PREMIUM QUALITY ("hella outstanding", overrides anything below it disagrees with)
Owner after D15 (3D plane window): "the 3D visuals wow — put more effort into quality, the kind that makes people want to watch."
Everything in the HOOK-FIRST section below still applies (hook rules, 8 lines, voice, credits rule, gate). On top of it:
- **Day-ahead:** each nightly run makes TOMORROW's video and books it right away for tomorrow 18:00 (+08:00) on all three
  channels. Today's slot was booked by the previous night. If today is somehow empty, first book a ready/ video; only if
  there is none, make one for today (same quality bar) and then still make tomorrow's.
- **Signature moment (plan it first):** write `prompt.md` with a shot list BEFORE the script is locked: 6-9 shots, each
  tied to a line, and ONE signature moment people would rewatch (D15: the window turns and comes apart into 3 panes;
  D16: the egg's coat lights up and a quarter slides away). The hook shot and the signature moment get the most care.
- **3D everywhere:** `rig3d.py` (real-time shaded 3D: lathe / prism / box solids, smooth shading, depth sort, explode,
  contact shadows) for turn-and-take-apart moves; drawn macro cross-sections get depth (a visible top face, like a cut
  slice) instead of flat bands (see D16 `cross_section`).
- **Blender hero shots (recommended, measured 2026-12-09):** `/home/claude/bpyenv` (setup.sh installs it). Cycles on CPU
  only (no GPU; Eevee in software is slower and worse): 50 % size, 8-10 samples + denoise ≈ 15-25 s/frame. So 1-2 hero
  shots per video, 4-7 s each (≈ 30-80 min of rendering, in the background while you build the 2D parts). Write
  `shot_x.py` with `tools/blender/bl.py` (egg/box/cylinder, materials, studio lights, camera keys timed from timings.json,
  boolean cut-aways), render ONE test frame first (`BL_TEST=<frame> bash ../../tools/blender/render.sh shot_x.py`), LOOK
  at it, fix, then render the sequence in the background (`BL_SPP=8 bash ../../tools/blender/render.sh shot_x.py`;
  one shot at a time; `shot_x/DONE` when finished). Composite with `Seq(f"{D}/shot_x", t0)` in episode.py and put the
  docu accents / captions on top. Don't run test frames while a sequence renders (it halves the speed).
  Reference: `episodes/d16_eggs_fridge` (shot_a split hook, shot_b cut-away, cross-section, motion blur).
- **Polish:** motion blur is on in every render (`motion_blur_frame`, HIW_MB=3), `light_sweep` on reveals, `soft_shadow`
  under drawn objects, sfx on every visual hit, slow push-ins on every shot (nothing static).
- **Fresh-eyes review (gate):** after the build, `python3 tools/contact.py <upload.mp4> sheet.png 1.0` (+ a 0.25 s sheet of
  the first 4 s) and spawn ONE separate reviewer agent with only the script, the sheets and `tools/REVIEW.md`. Pass =
  every line ≥ 7 and average ≥ 8; else fix the named problems, rebuild and re-review (max 2 rounds). Log the scores.
- Time budget per night: plan 20 min, voice + timings 5 min, Blender 30-80 min (background), 2D build 60-90 min, review
  20 min. Start the Blender render as early as possible.

# ★★★★★ OWNER DIRECTION 2026-12-02 — HOOK-FIRST FORMAT (overrides the docu-collage look and the script notes below)
Plan doc (read it): https://claude.ai/artifact/TmnpmW4UbBEBbmHyxoG4Em ("Hook-First Shorts Plan"). Cadence stays 1 Short a day at
18:00 Asia/Shanghai on TikTok + Instagram + YouTube via Buffer (section below). Episode ids continue D09, D10, …
(posts.csv), folders `howitworks/episodes/dNN_slug/` (LAB engine, not docu), media `dNN-<slug>.mp4`.
Why: our lab-look videos (Nov 17–23) got ~1,400 median Instagram views; paper/docu got 110–170. Viewers leave in 5–8 s.
- **Topics:** take the next row of the slate in TOPICS.md "Next up" (hook line + frame 1 + twist are written there).
  Re-check every fact with web search before locking the script. Health rows: "Educational only, not medical advice."
- **Hook formula:** frame 0.0 s = the thing itself, full frame, ALREADY MOVING (no title card, no document page, no tab).
  First spoken word by 0.3 s; hook line ≤ 10 words, ends by 3.0 s; claim (+ question), names a visible personal thing.
  Never correct a belief nobody holds ("your phone isn't broken"). Line 2 = the twist ("It's not X.") with a red marker strike.
- **Script:** script.py SENTENCES (lab format: `cap` with *keywords*, `||` phrase breaks, `gap`). 8 lines, 75–90 words,
  25–33 s, ONE question answered once, payoff last, hard cut within 0.5 s, last frame matches the first shot.
- **Visuals (lab engine `engine.py`):** dark background for hook + inside views; ONE hero subject filling 50–70 % of the
  width, centred y 500–1400; one continuous outside-to-inside zoom into the cross-section; word-by-word Captions
  (engine `Captions`, top third); smooth motion at 30 fps; a change every 1.5 s, a cut/new camera move at least every 3 s;
  no frame more than half bare background; max 3 colours per scene. Docu ACCENTS only: red marker X / strike-through,
  red outlined stamp ("MYTH"), white callout line + yellow label, yellow "HOW IT WORKS" tab from 2.0 s (bottom-left,
  y ≈ 1490–1546). No document pages, no beige paper backgrounds, no 12-pose stepping on the hero.
- **Reference:** `episodes/test_hookfirst_knuckles/episode.py` (owner-approved test of the first 8 s: finger mid-bend at
  0.0 s, POP on "popping", bone + red X + MYTH stamp, push into the joint, callout). It imports hiw15's drawn parts; copy
  what you need into your own episode (hero, marker_x, stamp, series_tab, frame()). Older lab references: hiw15 (joint,
  pressure gauge, 20-min clock), hiw22, hiw18. D09 = the knuckle remake (worked example script in the plan doc).
- **CREDITS RULE (owner 2026-12-02): ElevenLabs credits are spent ONLY on the one final voice take of a video that is being posted.** Never for tests, drafts, previews, images or video generation. Tests and experiments use the free Chatterbox voice (tools/tts.py) and free assets (Pixabay props/photos, our own renders).
- **Voice:** ElevenLabs "Mark" exactly as the 2026-11-30 section below (ONE take, eleven_v4, check credits first; budget
  ≈ 450–550 credits per Short now). Download to `vo_full.mp3`, then `python3 ../../tools/el_timings.py` → vo_raw.wav +
  timings.json (check the printed ASR matches the script). Fallback when ElevenLabs is unavailable or < 1,500 credits:
  `python3 ../../tools/tts.py` (free Chatterbox "Liam") — note it in the summary.
- **Gate (all must pass before booking):** `python3 ../../tools/hookcheck.py` (timing/length/word checks) + LOOK at stills at
  0.0, 1.0, 2.0 s and every 2 s: mute test (frames 0 and 1 make sense without reading), motion on frame 1, no lesson
  signals before 2.0 s, hero ≥ half the width in hook/inside shots, no empty frames, every spoken word captioned inside
  the safe zone (x 60–1020, y 280–1560). Fix and re-check until all pass.
- **Build:** `HIW_MUSIC_START=<16.05 − end of hook line + 0.12> bash howitworks/tools/build.sh <episode dir> dNN_slug`
  (renders, mixes voice + Timeless + sfx, makes `dNN_slug_upload.mp4`). Check frames + audio track, then publish (§3).
- **Scoring:** for posts 2 days old, read Buffer metrics (views, averageTimeWatched for TikTok/Instagram) and append a row
  to `reports/scores.csv` (date, episode, platform, views, watch_s, length_s, watch_pct). Watch % < 35 → next video changes
  only the first 2 s; outlier ≥ 3× median → two more of that hook type within a week. Note misses in issues.md.

# ★★★★ OWNER DIRECTION 2026-11-30 — 1 SHORT A DAY, ELEVENLABS VOICE (overrides the cadence + voice notes below)
- **Cadence: ONE Short a day at 18:00 Asia/Shanghai (+08:00)** on TikTok, Instagram AND YouTube, all three booked in Buffer
  (`customScheduled`, `dueAt …T18:00:00+08:00`). 18:00 = Metricool's best-time peak for the account (10:00 is second).
  With 1/day the Buffer YouTube cap (2 per 24 h) is no longer a problem; if Buffer ever refuses YouTube, book it in Metricool
  (blogId 7912984) at 18:00 as described below. The 12:00 / 15:30 / 19:00 slots are retired (last used 2026-11-30).
- **Voice: ElevenLabs "Mark - Natural Conversations"**, voice_id `UgBBYS2sOqTuMpoF3BR0`, model `eleven_v4`, ONE take
  (`creative_generate_speech`, `generations_count: 1`). Never make extra takes or retry a generation unless the owner asks.
  Cost ≈ 1 credit per character; plan = 39,428 credits/month → budget ≈ 600–750 credits per Short. Check
  `account_get_usage` first; if fewer than ~1,500 credits are left, use Chatterbox (paper/tts_voice.py) and log it.
  **Lock the script (lines.json) BEFORE generating**: fact-check, count words/chars, then generate the whole script as one prompt.
  Download the mp3 with curl from the generation's content_url/master_url (elevenlabsusercontent.com is allowed), save as
  `vo_full.mp3`, then `python3 ../../split_vo.py vo_full.mp3` (faster-whisper word timestamps → `vo_N.wav` per line +
  `words.json`). Time every beat with `wt(line, word_index)` — see `docu/episodes/d07_fridge/episode.py` (the new reference).
- **Length**: ~35–45 s, 8 lines / ~100–120 words, hook question first, payoff last. Visual quality first ("every Short must be good").
- **Music**: Timeless instrumental baked in. Set `K.music_start` so the beat drop (≈16.05 s into the track) lands right after
  the hook question; quiet bed `K.music_gain = (0.34, 0.15)`, ducks under the voice, `K.music_fade = 1.6`.
  (Known risk: YouTube Content ID claims on Timeless — owner chose to keep it baked in.)
- **SFX**: soft boom (`impact2`) at 0.0, whoosh on scene changes (`default_sfx`), chime (`ding1`) on the big number,
  `riser` (paper/sfx/riser.mp3) 1.2 s before the payoff + `impact2` boom on it. All quieter than the voice.
- Long-form videos stay on the free Chatterbox voice.

# ★★★ OWNER DIRECTION 2026-11-29 — NEW FORMAT: DOCU-COLLAGE (Vox-inspired). Read `howitworks/docu/README.md` FIRST.
It replaces the paper-cutout format for every NEW episode (ids D01, D02…, folders `howitworks/docu/episodes/dNN_slug`,
media files `dNN-<slug>.mp4`). Voice, props fetcher, slots, ready/ queue, Buffer + Metricool booking, retries and logging
below are unchanged.

# ★★ OWNER DIRECTION 2026-11-23 — NEW FORMAT: PAPER CUTOUT. Read `howitworks/paper/README.md` FIRST.
Every NEW episode is made with the paper-cutout kit (`howitworks/paper/`, reference `paper/episodes/p01_onions`), voice 2
"bubbly presenter", funk music bed + lots of sound effects, real Pixabay photo props fetched automatically by the GitHub
Action (no human needed). Episode ids P01, P02… The "2.5D lab" look below is retired for new episodes; everything about
slots, the ready/ queue, Buffer + Metricool booking, retries and logging below still applies.

# HOW DOES IT WORK? — nightly runbook (owner direction 2026-11-16, overrides the WHAT IF / Jeremy notes)

**3 videos a day**, posted at **12:00, 15:30 and 19:00 Asia/Shanghai (+08:00)** on TikTok, Instagram and YouTube via Buffer.
**No Jeremy.** Narrated (Kokoro `af_heart`), build-captions, 2.5D "lab" look. The Timeless instrumental plays **very quietly**
under the voice (owner wants it subtle). Everything renders here in the cloud.


## ★ YOUTUBE 19:00 GOES THROUGH METRICOOL (owner approved 2026-11-22) — read this before booking
Buffer's FREE plan caps YouTube Shorts at **2 per channel per rolling 24 h** (a Buffer "fair use" limit, not YouTube's;
support.buffer.com/article/646-daily-posting-limits). The 3rd YouTube post of the day ALWAYS fails in Buffer with
"The daily posting limit for this channel has been reached". The YouTube channel itself is verified.
- Book TikTok + Instagram for all 3 slots in Buffer as before, and YouTube for 12:00 and 15:30 in Buffer
  (keep the +5 min offset only if a YouTube upload from Buffer at the same slot yesterday is < 24 h old).
- Book the **19:00 YouTube post in Metricool**: `createScheduledPost`, blogId `7912984`, providers `[{"network":"youtube"}]`,
  `publicationDate {dateTime:"YYYY-MM-DDT19:00:00", timezone:"Asia/Shanghai"}`, `autoPublish: true`, media = the raw
  whatif-media URL, `youtubeData {title:"… #shorts", type:"short", privacy:"public", category:"EDUCATION", madeForKids:false}`.
  Put the Metricool post id in the YouTube column of posts.csv as `metricool:<id>`.
- **Never retry a YouTube "daily posting limit" error in Buffer** — book that Short in Metricool instead (an evening slot,
  e.g. 21:00 / 22:30) and note it in issues.md. Backlog already moved 2026-11-22 (see issues.md).

## ★ RETRY FAILED POSTS (owner direction 2026-11-20) — do this FIRST every run
List Buffer posts from the last 2 days with status `error` and retry each one (edit_post with the same assets,
`mode: shareNow`), then re-check its status a minute later.
- Generic "unknown error": just retry (worked for HIW07 YouTube on 2026-11-20).
- YouTube "The daily posting limit for this channel has been reached": this is Buffer's free-plan cap (2 Shorts / 24 h).
  Do NOT retry it in Buffer — re-book that Short in Metricool (see the section above) and log it.
- Log every retry and result in reports/issues.md.

## ★ VOICE (owner direction 2026-11-19): Chatterbox "Liam", NOT Kokoro
Owner: Kokoro is "WAY too fake and AI generated" and the voice must be free (no ElevenLabs). `setup.sh` now installs
Chatterbox (open-source, MIT) in `/home/claude/cbx` and `tts.py` uses it automatically (male voice cloned from the
synthetic reference `assets/voices/liam_ref.wav`, exaggeration 0.7, cfg 0.4). ~8x slower than real time on 2 CPUs
(~4 min per episode). Write scripts in a bubbly, casual, talking-to-a-friend tone ("Okay!", "Relax!", "yep"). Kokoro is
only a fallback if Chatterbox can't be installed — log that in issues.md. `HIW_SPEED` does not apply to Chatterbox.
Reference: `episodes/hiw10_find_the_c` (challenge hook "If you can find the C in 5 seconds… you might be a genius!").

## ★ STANDARD FORMAT from 2026-11-17 (owner approved, reference: `episodes/hiw04_dandruff`)
**"What is this?"** — every video now follows this shape (it overrides the older 55 s structure):
- **Hook 0–2 s:** an extreme, unrecognisable close-up of something everyday, boxed with a Figma selection box, voice
  "What is this?" (or a close variant). **Reveal at ~2 s** with a fast zoom out ("It's dandruff. Up close.").
- **A visual shift every ~2 s:** zoom in/out, cut to a new set, pill pop, counter, wipe. Every phrase start gets the
  small 3 % "cut punch" (see `cut_punch()` in hiw04) so the frame never feels static. Snappy: 35–45 s, ~110–130 words,
  voice speed `HIW_SPEED=0.96`.
- Myth-bust / "Not exactly." turn, chapter switch DARK → WHITE → DARK, ≥ 3 sourced numbers, honest footnotes.
- **Perfect loop:** the last spoken line is just **"So,"** so it plays straight into "…what is this?" The last frame must be
  identical to frame 1 (make the hook shot's motion periodic in DUR, like `macro_flake_pose()`). Build with
  `HIW_LOOP=1 HIW_HEAD=0.12 HIW_TAIL=0.18` (no music fades, tiny head/tail silence):
  `HIW_SPEED=0.96 HIW_HEAD=0.12 HIW_TAIL=0.18 python3 ../../tools/tts.py` then `HIW_LOOP=1 howitworks/tools/build.sh …`.
- Topics: SUPER common everyday experiences with something odd people genuinely question (see the owner rule at the top of TOPICS.md). Hook can be the mystery close-up OR the relatable weird moment as a question ("Why does orange juice taste awful after brushing?"), shown in the first second.
- **Owner direction 2026-11-17 (evening): NO studies at all.** Only basic, useful facts people can use or repeat
  (what it is, why it happens, what to do). No "in one study", no scientists, no study numbers, no source footnotes on
  screen (still research + fact-check, and keep sources as comments at the top of episode.py). Quality of the visuals
  stays premium: detailed, good-looking objects and textures (see hiw05 denim/rivets/pocket watch).
- **App UI safe area** (TikTok "Following/For You" bar, Reels/Shorts header, right-hand like/comment/share/follow
  column, bottom username/description/sound): captions now sit lower automatically (engine: 1 line at y 400,
  2 lines from y 362). Keep every pill/number/key object inside x 60–920 and y 300–1440 (`SAFE_*` in engine.py).
  Check with `python3 howitworks/tools/safezone.py still.png` (overlay is for checking only — never render UI into a video).
- **Music:** the Timeless bed is now clearly audible under the voice (`HIW_MUSIC_DB` default -11, lighter ducking).
- **Owner direction 2026-11-17: less "sciencey", smoother, cleaner.** Plain everyday words (no study names, Latin or
  anatomy terms on screen or in the voice; say "in one study" not "Kaczorowski 2002"). Clean, simple, smooth shapes on
  soft gradient backgrounds (see `episodes/hiw03b_brain_freeze`), ONE short pill at a time, no HUD, max 2 tiny footnotes
  (source + "not medical advice"). **Every ~2 s a new frame or a new element must appear** — never hold a static shot.

Reference episodes (copy the closest one; hiw04 is the template for the standard format):
- `episodes/hiw01_blackheads` — cut-away skin block, macro skin surface, split-screen, apple inset, white-studio "fix" chapter.
- `episodes/hiw05_jeans_pocket` — **newest reference** (no studies, object topic): denim macro hook, tiny pocket, phone too big, pocket watch + chain, 1870s sepia, wristwatch, rivets, 4th-pocket twist, coins/keys/pick, loop.
- `episodes/hiw03b_brain_freeze` — **cleanest reference** (owner's preferred look): ice-cream hook, smooth head profile with camera moves, simple bar chart, white-studio twist, tongue fix, loop.
- `episodes/hiw04_dandruff` — **standard format**: mystery macro → zoom-out reveal, flake cell mosaic, scalp block with travelling cells, 1-in-2 grid, yeast macro, white-studio fix (shampoo + timer), loop back to frame 1.
- `episodes/hiw02_wrinkly_fingers` — underwater fingertip pad with growing wrinkles, side cross-section with nerve pulses
  and vessels, white-studio experiment (race bars, counter, tyre), "well, not exactly" debate, pattern-match finale.
Each folder has `prompt.md` (the full episode prompt: script, beats, JSON spec, sources) — write one for every new episode first.

## 0. Setup (fresh session)
```
bash howitworks/tools/setup.sh          # deps, Kokoro model, JetBrains Mono (~1 min)
export WHATIF_TRACK=/home/claude/whatif-studio/assets/music/main_track.mp3
```

## 1. Fill today's 3 slots (never duplicate)
- Check `reports/posts.csv` AND Buffer for posts already scheduled today at 12:00 / 15:30 / 19:00. Only fill free slots.
- **First use finished videos in `howitworks/ready/`** (listed in `ready/queue.json`, oldest first). They are already checked.
  After posting one, delete it from `ready/` and its entry from `queue.json`.
- For the remaining slots make new episodes from `howitworks/TOPICS.md` → "Next up" (top first).

## 2. Make a new episode (`howitworks/episodes/hiwNN_slug/`)
1. Research + fact-check every number with web search. Health topics: AAD/NHS/Mayo/DermNet-grade sources only.
   Debated science = say it's debated. Never invent numbers.
2. Write `prompt.md` in the same structure as the reference prompts (hook options, script with markup, beat table, JSON spec,
   sources). Script: 140–160 spoken words (~50–60 s), hook in the first second, ≥ 3 real numbers, ≥ 3 cliffhanger breaks,
   one "Well… not exactly" turn, chapter switch DARK → WHITE (→ DARK), final line loops into the first.
3. `script.py`: SENTENCES list — `cap` (on-screen, `*keyword*`, `||` phrase breaks), optional `say` (numbers as words),
   `gap` (pause after), `weights` for digit words. Then `python3 ../../tools/tts.py` inside the folder → `vo_raw.wav`, `timings.json`.
4. `episode.py`: copy the closest reference and rebuild the scenes for the topic with the shared `engine.py`
   (Captions, pill, hud, footnote, big_number, wipe, studio_dark/white, dust, vignette, grain). Every beat time comes from
   `kw(i)` / `p0(i)` (phrase index from timings), never hand-typed seconds. Keep: one keyword box per phrase coloured like
   its object, ≤ 3 pills on screen, text inside x 60–950 and y 160–1536, motion in every frame, impacts on the big beats.
5. Stills: `python3 episode.py still <t> <t> ...` for every beat → LOOK at them (nothing cut off, nothing overlapping, text
   readable, subject clear). Fix and re-check.
6. Build: `howitworks/tools/build.sh howitworks/episodes/hiwNN_slug hiwNN_slug` (~6 min; re-runnable, keeps finished chunks).
   Produces `hiwNN_slug_final.mp4` and `hiwNN_slug_upload.mp4` (< 9.3 MB, -14 LUFS). Check 4–6 frames of the upload file and
   that it has an audio track before posting.

## 3. Publish (same as RUNBOOK.md §4)
- Copy the upload file to `whatif-media/hiwNN-<slug>.mp4`, push, confirm the raw URL returns 200.
- Buffer org `6aefe0af293c0ea7295e2704`, `mode: customScheduled`, explicit `+08:00` times, `schedulingType: automatic`:
  TikTok `6aeff89b62b70b94b0b8d292` `{tiktok:{title}}` · Instagram `6aeff80962b70b94b0b8cdfb` `{instagram:{type:"reel", shouldShareToFeed:true}}` ·
  YouTube `6aeff6c162b70b94b0b8c295` `{youtube:{title:"… #shorts", categoryId:"27", madeForKids:false, privacy:"public"}}`.
- Caption: the hook question + 2 surprising facts + the comment question + (health topics) "Educational only, not medical advice"
  + 5–7 hashtags (#howitworks #science #learnontiktok #didyouknow …). Never schedule a time in the past; if a slot is
  missed, use the next free hour that day.
- Buffer free plan = max 10 queued posts per channel; 3 a day is fine as long as yesterday's have published.

## 4. Log
Append to `reports/posts.csv` (episode column = `HIWNN`), move the topic to "Done" in `howitworks/TOPICS.md`,
problems to `reports/issues.md`, commit as `Claude <noreply@anthropic.com>` and push.
