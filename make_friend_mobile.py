# Makes the FRIEND mobile edition (friend/mobile/) from the normal mobile edition:
#  - its own password (only a salted fingerprint is stored), its own sign-in, separate from the owner's
#  - no Laptop remote (that controls the owner's laptop)
#  - its own copy of the studio, which only opens after the FRIEND sign-in
import os, re, shutil, sys

OUT = "_site/friend/mobile"
FRIEND_SALT = "7a7803f66da83715bf92da7f15847b34"
FRIEND_HASH = "363cd1f155cfeefec7e4d1b87bf9e87bdd1415140ca50b8a129683b8913d1286"

def must(s, a, b, count=1):
    if a not in s:
        sys.exit("friend mobile patch failed, missing: " + a[:70])
    return s.replace(a, b, count)

os.makedirs(OUT, exist_ok=True)
s = open("index.html", encoding="utf-8").read()
s = must(s, 'const PASS_SALT = "bb32ababf79d01c701a168117ed98e4d";', 'const PASS_SALT = "%s";' % FRIEND_SALT)
s = must(s, 'const PASS_HASH = "0646b43f79aa407ef39966158ed4bc9505e009b8c175ba3970f87b2599258274";', 'const PASS_HASH = "%s";' % FRIEND_HASH)
s = must(s, "// Same password as Sethuraman Studios on the laptop.", "// The friend edition's own password.")
# friends don't use the owner's Control App codes
s = must(s, "const NEED_CONTROL_CODE = true;", "const NEED_CONTROL_CODE = false;")
# own sign-in key, so the friend sign-in never opens the owner's studio
s = s.replace('"ss_ok"', '"ssf_ok"')
if '"ss_ok"' in s or s.count('"ssf_ok"') < 3:
    sys.exit("friend mobile patch failed: sign-in key")
# no laptop remote
s = re.sub(r'\s*<button class="tile" id="tRemote">.*?</button>', "", s, count=1, flags=re.S)
s = re.sub(r'\s*<div id="mRemote" class="modal hidden">.*?</div>\s*</div>\s*</div>', "", s, count=1, flags=re.S)
s = must(s, '<button id="bToRemote">Open the Laptop remote</button>', '')
s = must(s, 'Work on this one with the laptop: open Sethuraman Studios there, or use the Laptop remote from here.', 'Work on this one on a Windows computer with the Sethuraman Studios download.')
s = must(s, 'Pick a game .zip (from the laptop remote\'s "Send to iPad").', 'Pick a game .zip.')
s = re.sub(r'\n\$\("bToRemote"\)\.onclick = .*?\n', "\n", s, count=1)
s = re.sub(r'\nfunction openRemote\(\).*?\n\};\n', "\n", s, count=1, flags=re.S)
if "tRemote" in s or "mRemote" in s or "openRemote" in s or "bGoRemote" in s:
    sys.exit("friend mobile patch failed: remote still there")
s = re.sub(r'<b>What runs where:</b>.*?</div>',
           '<b>What runs where:</b> this edition makes <b>mobile games</b>. Big <b>AAA games</b> (Forward Plus graphics) won\'t open on a phone or iPad - use the Windows download for those.\n    Your games are saved inside this app on your device. The first start downloads the editor (about 100 MB) - use Wi-Fi.\n  </div>',
           s, count=1, flags=re.S)
s = s.replace("MOBILE EDITION", "MOBILE &middot; FRIEND EDITION")
# shared files live two folders up
s = must(s, 'fetch("templates/mobile_starter.zip")', 'fetch("../../templates/mobile_starter.zip")')
s = re.sub(r'\ntry \{ if \("serviceWorker" in navigator\) navigator\.serviceWorker\.register\("sw\.js"\).*?\n', "\n", s, count=1)
s = s.replace('href="manifest.json"', 'href="manifest.json"')  # friend has its own manifest next to it
open(OUT + "/index.html", "w", encoding="utf-8").write(s)

for f in ("guard.js", "icon.png"):
    shutil.copy(f, OUT + "/" + f)
shutil.copy("_site/apple-touch-icon.png", OUT + "/apple-touch-icon.png")
m = open("manifest.json", encoding="utf-8").read()
m = must(m, '"name": "Sethuraman Studios Mobile"', '"name": "Sethuraman Studios Mobile (friend edition)"')
m = must(m, '"description": "Sethuraman Studios - mobile edition for iPad, plus the laptop remote."', '"description": "Sethuraman Studios - mobile edition for phones and iPads."')
open(OUT + "/manifest.json", "w", encoding="utf-8").write(m)

# the studio: a copy of the owner's, but it only opens after the friend sign-in
shutil.copytree("_site/studio", OUT + "/studio", dirs_exist_ok=True)
st = open(OUT + "/studio/index.html", encoding="utf-8").read()
st = must(st, 'sessionStorage.getItem("ss_ok") !== "1"', 'sessionStorage.getItem("ssf_ok") !== "1"')
st = must(st, "<title>Sethuraman Studios Mobile - Studio</title>", "<title>Sethuraman Studios Mobile - Studio (friend)</title>")
open(OUT + "/studio/index.html", "w", encoding="utf-8").write(st)
print("friend mobile edition ready")
