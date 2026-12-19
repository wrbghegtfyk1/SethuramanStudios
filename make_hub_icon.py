# Draws the Hub icon: four rounded app tiles (blue star, green robot face, gold, purple) on a dark background.
# Makes hub/icon.png (512) and hub/apple-touch-icon.png (180).
import sys, math
from PIL import Image, ImageDraw, ImageFilter

out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
S = 2048
u = S / 100.0
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
def R(x0, y0, x1, y1): return [x0 * u, y0 * u, x1 * u, y1 * u]

d.rounded_rectangle(R(0, 0, 100, 100), radius=22 * u, fill=(9, 12, 20, 255))
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse(R(12, 12, 88, 88), fill=(74, 150, 255, 60))
glow = glow.filter(ImageFilter.GaussianBlur(10 * u))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle(R(0, 0, 100, 100), radius=22 * u, fill=255)
img.paste(Image.alpha_composite(img, glow), (0, 0), mask)
d = ImageDraw.Draw(img)

tiles = [((15, 15), (47, 110, 230)), ((53, 15), (40, 190, 110)), ((15, 53), (235, 170, 50)), ((53, 53), (140, 90, 230))]
for (x, y), c in tiles:
    d.rounded_rectangle(R(x, y, x + 32, y + 32), radius=8 * u, fill=c + (255,))
    d.rounded_rectangle(R(x + 1.5, y + 1.5, x + 30.5, y + 12), radius=7 * u, fill=tuple(min(255, int(v * 1.18)) for v in c) + (255,))
    d.rounded_rectangle(R(x + 1.5, y + 8, x + 30.5, y + 30.5), radius=7 * u, fill=c + (255,))

def star(cx, cy, r1, r2, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = r1 if i % 2 == 0 else r2
        pts.append((cx * u + math.cos(a) * r * u, cy * u + math.sin(a) * r * u))
    d.polygon(pts, fill=fill)
star(31, 32, 11, 4.6, (235, 245, 255, 255))                          # star tile
d.rounded_rectangle(R(60, 22, 78, 40), radius=4 * u, fill=(220, 255, 235, 255))   # robot tile
d.ellipse(R(63.5, 27, 67.5, 31), fill=(30, 120, 70, 255)); d.ellipse(R(70.5, 27, 74.5, 31), fill=(30, 120, 70, 255))
d.arc(R(64, 30, 74, 37), 20, 160, fill=(30, 120, 70, 255), width=int(1.4 * u))
for i in range(3):                                                   # form tile: lines
    d.rounded_rectangle(R(22, 61 + i * 6.5, 40, 64 + i * 6.5), radius=1.5 * u, fill=(255, 248, 225, 255))
d.rounded_rectangle(R(60, 62, 78, 78), radius=3 * u, outline=(240, 230, 255, 255), width=int(2 * u))   # friend tile: screen
d.rounded_rectangle(R(64, 79, 74, 81.5), radius=1 * u, fill=(240, 230, 255, 255))

for size, name in ((512, "icon.png"), (180, "apple-touch-icon.png")):
    im = img.resize((size, size), Image.LANCZOS)
    if name == "apple-touch-icon.png":
        im = Image.alpha_composite(Image.new("RGBA", im.size, (9, 12, 20, 255)), im).convert("RGB")
    im.save(out_dir.rstrip("/") + "/" + name)
print("hub icon ready")
