# Draws the Sethuraman Studios star logo (blue star with a lighter centre and a soft glow) as icon.png
import math
from PIL import Image, ImageDraw, ImageFilter
S = 1024
def star(cx, cy, r_out, r_in):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
glow = Image.new('RGBA', (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow).polygon(star(512, 540, 470, 190), fill=(70, 150, 255, 170))
glow = glow.filter(ImageFilter.GaussianBlur(40))
img.alpha_composite(glow)
d = ImageDraw.Draw(img)
d.polygon(star(512, 540, 420, 170), fill=(52, 140, 255, 255))
d.polygon(star(512, 540, 230, 93), fill=(140, 195, 255, 255))
img.resize((256, 256), Image.LANCZOS).save('icon.png')
print('icon drawn')
