import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender")); sys.path.insert(0, HERE)
import bl, bpy, cat
sc = bl.reset()
bl.studio(key=(2.0, -3.0, 3.5), energy=500, rim_color=(0.55, 0.75, 1.0), floor=False)
R = cat.build()
V = os.environ.get("V", "a")
if V == "a":   # upright, 3/4 view
    cat.pose(R, 1, 0, 0, 0, 0, 0)
    cam = bl.camera((1.4, -3.6, 0.7), (0.1, 0, 0.05), lens=50)
elif V == "b":  # upside down, bent, front tucked, back out
    R["root"].rotation_euler = (math.pi, 0, 0)
    cat.pose(R, 1, 60, -8, 30, 1, -1)
    cam = bl.camera((1.2, -3.4, 0.5), (0.0, 0, 0.0), lens=50)
if V == "c":   # head close-up 3/4 front
    cat.pose(R, 1, 0, 0, 0, 0, 0)
    cam = bl.camera((2.2, -1.6, 0.6), (0.45, 0, 0.2), lens=60)
elif V == "d":
    cat.pose(R, 1, 0, 0, 0, 0, 0)
    cam = bl.camera((0.3, -4.2, 0.5), (0.0, 0, 0.05), lens=50)
bl.still("test", 1)
os.rename("test/test_0001.png", f"test/cat_{V}.png")
