"""Contact sheet of a finished video for review: python3 contact.py video.mp4 out.png [every_s=1.0] [cols=8]
Grabs a frame every N seconds (plus 0.0, 0.5, 1.0), labels each with its time, writes one PNG grid."""
import subprocess, sys, json, os, tempfile
from PIL import Image, ImageDraw, ImageFont
v, out = sys.argv[1], sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 8
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)
ts = sorted(set([0.0, 0.5, 1.0] + [round(k * step, 2) for k in range(1, int(dur / step) + 1)] + [round(dur - 0.1, 2)]))
tw, th = 216, 384; d = tempfile.mkdtemp(); ims = []
for t in ts:
    f = os.path.join(d, f"{t}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", f"scale={tw}:{th}", f])
    if os.path.exists(f): ims.append((t, Image.open(f).convert("RGB")))
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (20, 20, 24)); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 16)
except Exception: font = None
for i, (t, im) in enumerate(ims):
    x, y = (i % cols) * tw, (i // cols) * (th + 22)
    sheet.paste(im, (x, y + 22)); dr.text((x + 6, y + 2), f"{t:.1f}s", fill=(255, 220, 60), font=font)
sheet.save(out); print(out, len(ims), "frames")
