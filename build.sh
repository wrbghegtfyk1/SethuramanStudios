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
touch _site/.nojekyll
ls -la _site _site/studio _site/templates
