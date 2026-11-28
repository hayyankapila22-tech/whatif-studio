# DOCU-COLLAGE format (Vox-inspired) — TEST, not the channel standard

Built 2026-11-29 at the owner's request ("replicate the Vox editing/animation style"). The paper-cutout format
(`howitworks/paper/`) stays the standard for scheduled posts until the owner picks this one.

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

## Build
Same pipeline as the paper kit (reuses `paperkit` timing, mix and render):
```
cd howitworks/docu/episodes/dNN_slug      # lines.json + vo_N.wav (tts_voice.py from ../../../paper)
python3 episode.py stills 1.0,5.0,...     # LOOK at them
python3 episode.py all                    # ~4 min -> dNN_slug_upload.mp4
```
Reference: `episodes/d01_glow_sticks` (same script/voice as P18 for an A/B comparison).
Fonts: Libre Franklin + Playfair Display (static instances of the Google Fonts variable fonts, OFL), Special Elite (Apache).
