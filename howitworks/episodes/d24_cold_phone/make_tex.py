"""screen textures for the Blender phone (lock screen with the 30% battery)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
W, H = 720, 1520
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)
def lock(level, path, warm=False):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    a = np.array([18, 30, 70]); b = np.array([70, 20, 90]) if not warm else np.array([120, 50, 30])
    g = (1 - y)[..., None] * a + y[..., None] * b + 30 * np.exp(-((x - 0.3) ** 2 + (y - 0.25) ** 2) / 0.05)[..., None]
    im = Image.fromarray(np.clip(g, 0, 255).astype("uint8"), "RGB"); d = ImageDraw.Draw(im)
    d.text((W / 2, 230), "6:41", font=font("InterDisplay-Bold.otf", 190), fill="white", anchor="mm")
    d.text((W / 2, 360), "Sunday, December 20", font=font("Inter-Medium.otf", 40), fill=(230, 230, 240), anchor="mm")
    # big battery icon
    bx0, by0, bw, bh = 150, 640, 380, 190
    d.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), 38, outline="white", width=14)
    d.rounded_rectangle((bx0 + bw + 10, by0 + 60, bx0 + bw + 40, by0 + bh - 60), 10, fill="white")
    fw = int((bw - 40) * level / 100)
    col = (255, 214, 10) if level <= 30 else (52, 199, 89)
    d.rounded_rectangle((bx0 + 20, by0 + 20, bx0 + 20 + fw, by0 + bh - 20), 22, fill=col)
    d.text((W / 2, 960), f"{level}%", font=font("InterDisplay-Black.otf", 170), fill="white", anchor="mm")
    # status bar
    d.text((W - 60, 50), f"{level}%", font=font("Inter-SemiBold.otf", 34), fill="white", anchor="rm")
    im.save(path)
lock(30, "tex/screen30.png")
lock(30, "tex/screen30w.png", warm=True)
# dead screen: black with a tiny faint empty battery (phone shut down)
im = Image.new("RGB", (W, H), (0, 0, 0)); im.save("tex/black.png")
