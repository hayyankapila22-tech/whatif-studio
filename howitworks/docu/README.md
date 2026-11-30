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

# ★ DOCU-COLLAGE format (Vox-inspired) — THE CHANNEL STANDARD from 2026-11-29 (owner: "AMAZING!!! lets post these types instead")

Every NEW episode uses this kit. Episode ids D01, D02, … (posts.csv episode column), folders `docu/episodes/dNN_slug/`,
media files `dNN-<slug>.mp4` in whatif-media. D01 glow sticks, D02 yawning, D03 fever were posted 2026-11-29 (they replaced
the paper versions P18–P20 of the same scripts). The paper kit (`howitworks/paper/`) is retired for new episodes, but its
voice tool, prop library + auto-fetcher, sound effects and music are still used by this kit.

Our own take on the documentary-explainer look. No Vox logo, name, fonts or music are used.

## The look
- Warm newsprint / engineering-grid / kraft-cardboard backgrounds with grain, fibres and faint stains.
- Real photo props turned into **halftone duotone cutouts** with torn newsprint edges and masking tape (`photo()`).
- Serif headlines (Playfair Display) with **yellow highlighter swipes** behind key words (`hl_text()`), red marker underlines.
- Clean flat **diagrams with callout lines** (`callout()`), **charts and lines that draw themselves on** (`drawon()`),
  document pages (`doc_page()`), swatch cards. Palette: ink black, grey, highlighter yellow, red, plus one topic colour.
- Motion: elements step at 12 poses/s, while the camera drifts in slowly and smoothly through each scene. Scene changes
  use a blurred zoom push-through. Grain flickers at 12 fps, with a soft vignette. The yellow "HOW IT WORKS" tab is the series label.
- Sound: calm bed (Timeless for now) + paper / marker-scratch / pop foley, fewer and softer effects than the paper format.

## Script (unchanged from the paper format)
6 lines, 20–26 s, line 1 = the hook question in the viewer's words, then a myth/twist, 2–3 plain facts (no studies),
end with a useful tip or payoff. Voice 2 "bubbly presenter" (paper/tts_voice.py). Fact-check with web search; sources in
the episode.py docstring. Health topics: "Educational only, not medical advice." on screen (last scene) + in the caption.

## Scene recipe (one scene per voice line; see d01–d03)
- Every scene: a serif headline (`hl_text`) at y≈495 (+ optional 2nd line at y≈605) with 1–2 highlighted key words,
  timed to when they are spoken. Change the background per scene (newsprint / grid / cardboard).
- Hook: a document page (`doc_page`) with a big tinted halftone photo of the subject taped on it.
- Explain with VISUAL DATA, not stickers: a labelled diagram with `callout`s, a draw-on bar/line chart (shape only —
  never invent numbers; label it illustrative in the docstring), red-string boards, swatch/index cards, checklists.
- Red marker for strike-throughs, underlines and one-word reactions ("MYTH", "SNAP", "Told you.").
- Photos via `photo(name, tint=...)` — any transparent PNG from paper/library works (they become halftone cutouts),
  so cartoon props are fine too. Fetch new props exactly as in paper/README.md (props_requests.json + GitHub Action).
- Safe zone: keep everything inside x 60–1020, y 280–1560. Headlines auto-fit to 840 px (camera push-in adds ~6%).

## Build
Same pipeline as the paper kit (reuses `paperkit` timing, mix and render). Setup: `bash howitworks/paper/setup_paper.sh`.
```
cd howitworks/docu/episodes/dNN_slug                         # copy episode.py from d01_glow_sticks (or d03_fever)
/home/claude/cbx/bin/python3 ../../../paper/tts_voice.py      # lines.json -> vo_N.wav; then silence-trim + ASR-check
python3 episode.py stills 1.0,5.0,...                        # LOOK at every scene (end of each line + mid-animations)
python3 episode.py all                                       # ~4.5 min -> dNN_slug_upload.mp4 (< 9.3 MB)
```
Don't run TTS, renders and faster-whisper at the same time (2 CPUs / 8 GB — the TTS job gets killed).
References: `episodes/d01_glow_sticks` (diagram + bar chart + line chart), `d02_yawning` (myth strike-through,
index cards, red-string board), `d03_fever` (two-column compare, dial, set-point chart, checklist).
Fonts: Libre Franklin + Playfair Display (static instances of the Google Fonts variable fonts, OFL), Special Elite (Apache).
