# Nightly scheduled-task prompt (premium, day-ahead) — written 2026-12-09, to replace the 2026-12-02 prompt once the owner approves
See the RUNBOOK_HIW.md top section. Summary of the change vs the old prompt:
- Each run makes TOMORROW's video and books it for tomorrow 18:00 (today was booked by the previous run).
- Shot list + one signature moment in prompt.md before the script is locked.
- 1-2 Blender hero shots per video (tools/blender/, bpy in /home/claude/bpyenv), rig3d.py for 3D turns, cross-sections with
  depth, motion blur on.
- Fresh-eyes review gate (tools/REVIEW.md, tools/contact.py) before booking; scores logged.
- Video attached in Buffer by URL ({video:{id:null,url:<pinned raw URL>}}) because upload_asset needs extra permissions.
- Scoring also flags near-zero views on a platform (possible block/claim).
