# Draws the Control App icon: a friendly green robot on a dark background.
# Makes control/icon.png (512) and control/apple-touch-icon.png (180).
import sys
from PIL import Image, ImageDraw, ImageFilter

out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
S = 2048                      # draw big, shrink at the end for smooth edges
u = S / 100.0                 # 1 unit = 1% of the icon
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

def R(x0, y0, x1, y1):
    return [x0 * u, y0 * u, x1 * u, y1 * u]

# background: dark rounded square with a soft green glow
d.rounded_rectangle(R(0, 0, 100, 100), radius=22 * u, fill=(8, 14, 16, 255))
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse(R(14, 18, 86, 90), fill=(40, 220, 120, 70))
glow = glow.filter(ImageFilter.GaussianBlur(9 * u))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle(R(0, 0, 100, 100), radius=22 * u, fill=255)
img.paste(Image.alpha_composite(img, glow), (0, 0), mask)
d = ImageDraw.Draw(img)

GREEN = (52, 224, 122, 255)
DARK_GREEN = (24, 150, 80, 255)
EDGE = (14, 90, 50, 255)

# antenna
d.rounded_rectangle(R(48.6, 14, 51.4, 26), radius=1.4 * u, fill=DARK_GREEN)
d.ellipse(R(44.5, 8.5, 55.5, 19.5), fill=GREEN)
d.ellipse(R(47, 10.5, 50.5, 14), fill=(190, 255, 215, 255))
# ears
d.rounded_rectangle(R(15, 42, 23, 62), radius=3 * u, fill=DARK_GREEN)
d.rounded_rectangle(R(77, 42, 85, 62), radius=3 * u, fill=DARK_GREEN)
# head
d.rounded_rectangle(R(20, 24, 80, 80), radius=14 * u, fill=EDGE)
d.rounded_rectangle(R(21.5, 25.5, 78.5, 78.5), radius=12.5 * u, fill=GREEN)
d.rounded_rectangle(R(24, 27, 76, 40), radius=8 * u, fill=(120, 245, 170, 255))   # shine
d.rounded_rectangle(R(21.5, 33, 78.5, 78.5), radius=12.5 * u, fill=GREEN)
# face plate
d.rounded_rectangle(R(28, 38, 72, 70), radius=9 * u, fill=(10, 30, 22, 255))
# eyes (glowing)
for cx in (40, 60):
    eg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(eg).ellipse(R(cx - 7, 44, cx + 7, 58), fill=(80, 255, 160, 150))
    eg = eg.filter(ImageFilter.GaussianBlur(2.2 * u))
    img = Image.alpha_composite(img, eg)
    d = ImageDraw.Draw(img)
    d.ellipse(R(cx - 5, 46, cx + 5, 56), fill=(150, 255, 195, 255))
    d.ellipse(R(cx - 2.6, 47.5, cx + 0.4, 50.5), fill=(255, 255, 255, 255))
# smile
d.arc(R(40, 54, 60, 66), start=20, end=160, fill=(110, 250, 170, 255), width=int(2.2 * u))

for size, name in ((512, "icon.png"), (180, "apple-touch-icon.png")):
    im = img.resize((size, size), Image.LANCZOS)
    if name == "apple-touch-icon.png":          # iPhone wants no see-through corners
        bg = Image.new("RGBA", im.size, (8, 14, 16, 255))
        im = Image.alpha_composite(bg, im).convert("RGB")
    im.save(out_dir.rstrip("/") + "/" + name)
print("control icon ready")
