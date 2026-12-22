#!/bin/bash
# GitHub runs this to build Sethuraman Studios Mobile (see .github/workflows/pages.yml)
set -e
mkdir -p _site/studio _site/templates st/MyMobileGame
pip install --quiet pillow
python3 make_icon.py
cp index.html guard.js sw.js manifest.json icon.png _site/
# the application form app (apply/)
mkdir -p _site/apply
cp apply__index.html _site/apply/index.html
cp apply__decision.html _site/apply/decision.html
cp apply__manifest.json _site/apply/manifest.json
# the Control App (control/): sign-in codes and people, locked with Face ID
mkdir -p _site/control
cp control__index.html _site/control/index.html
cp control__manifest.json _site/control/manifest.json
python3 make_control_icon.py _site/control
# the Hub (hub/): every app in one place, password + Touch ID / Face ID
mkdir -p _site/hub
cp hub__index.html _site/hub/index.html
cp hub__manifest.json _site/hub/manifest.json
python3 make_hub_icon.py _site/hub
python3 -c "from PIL import Image; Image.open('icon.png').convert('RGBA').resize((180,180)).save('_site/apple-touch-icon.png')"
# the official Godot 4.7.2 web editor, checked against its known fingerprint
curl -fsSL -o editor.zip https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable/Godot_v4.7.2-stable_web_editor.zip
echo "5e6904f3b8b6ac642a3ad3893396427c3a31581e5345a3fdc93b3c64575232a4  editor.zip" | sha256sum -c -
unzip -q editor.zip -d ed
for f in godot.editor.js godot.editor.wasm godot.editor.audio.worklet.js godot.editor.audio.position.worklet.js logo.svg favicon.png offline.html inter-regular.woff2 inter-bold.woff2; do cp "ed/$f" _site/studio/; done
python3 patch_studio.py ed/godot.editor.html _site/studio/index.html ed/service.worker.js _site/studio/service.worker.js
# the mobile game template ("starter__x" files become MyMobileGame/x)
for f in starter__*; do cp "$f" "st/MyMobileGame/${f#starter__}"; done
cp icon.png st/MyMobileGame/icon.png
(cd st && zip -qr ../_site/templates/mobile_starter.zip MyMobileGame)
# the friend edition for Windows: the sign-in screen and templates (friend_kit.zip) plus the official Godot 4.7.2 editor,
# checked against Godot's published fingerprints
mkdir -p fk _site/friend
unzip -q friend_kit.zip -d fk
# the friend edition has its own password (only its salted fingerprint is stored)
sed -i 's/bb32ababf79d01c701a168117ed98e4d/7a7803f66da83715bf92da7f15847b34/; s/0646b43f79aa407ef39966158ed4bc9505e009b8c175ba3970f87b2599258274/363cd1f155cfeefec7e4d1b87bf9e87bdd1415140ca50b8a129683b8913d1286/' "fk/Sethuraman Studios/Launcher/launcher.gd"
grep -q 363cd1f155cfeefec7e4d1b87bf9e87bdd1415140ca50b8a129683b8913d1286 "fk/Sethuraman Studios/Launcher/launcher.gd"
REL=https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable
curl -fsSL -o Godot_v4.7.2-stable_win64.exe.zip $REL/Godot_v4.7.2-stable_win64.exe.zip
curl -fsSL -o SHA512-SUMS.txt $REL/SHA512-SUMS.txt
grep " Godot_v4.7.2-stable_win64.exe.zip$" SHA512-SUMS.txt | sha512sum -c -
mkdir -p "fk/Sethuraman Studios/Godot" "fk/Sethuraman Studios/Projects"
# its pictures: the blue star icon (made above), the Windows icon and the start-up splash
for d in Launcher Templates/AAA Templates/Mobile; do cp icon.png "fk/Sethuraman Studios/$d/icon.png"; done
python3 -c "
from PIL import Image
im = Image.open('icon.png').convert('RGBA')
im.save('fk/Sethuraman Studios/Launcher/sethuraman.ico', sizes=[(256,256),(64,64),(48,48),(32,32),(16,16)])
s = Image.new('RGBA', (640, 360), (0, 0, 0, 255)); i = im.resize((200, 200)); s.paste(i, (220, 80), i)
for k in ('AAA', 'Mobile'): s.save('fk/Sethuraman Studios/Templates/%s/splash.png' % k)
"
unzip -q -o Godot_v4.7.2-stable_win64.exe.zip -d "fk/Sethuraman Studios/Godot"
(cd fk && zip -qr -9 ../_site/friend/Sethuraman-Studios-friend.zip "Sethuraman Studios")
cp friend__index.html _site/friend/index.html
# the friend mobile edition (phones and iPads): friend/mobile/
python3 make_friend_mobile.py
# friendly "not found" page that also fixes addresses typed with capitals
cp notfound__404.html _site/404.html
# the GS1 console (gs1/)
mkdir -p _site/gs1
for f in index.html manifest.json icon.png; do cp gs1__$f _site/gs1/$f; done
# iPads sometimes add a number to the name (gs1__index 3.html), so use whichever copy has the newest version inside
python3 - <<'PY'
import glob, re, shutil
def ver(f):
    m = re.search(r'name="gs1-version" content="(\d+)"', open(f, encoding="utf-8", errors="ignore").read(5000))
    return (int(m.group(1)) if m else 0, f == "gs1__index.html")
best = max(glob.glob("gs1__index*.html"), key=ver)
print("GS1 uses", best, ver(best)[0])
shutil.copy(best, "_site/gs1/index.html")
PY
touch _site/.nojekyll
ls -la _site _site/studio _site/templates
