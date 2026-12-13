# Turns the official Godot web editor page into the Sethuraman Studios Mobile "studio" page.
import sys
src, dst, sw_src, sw_dst = sys.argv[1:5]
s = open(src, encoding="utf-8").read()
def rep(a, b):
    global s
    if a not in s:
        sys.exit("patch failed, missing: " + a[:60])
    s = s.replace(a, b, 1)
rep('<title>Godot Engine Web Editor (4.7.2.stable.official)</title>', '<title>Sethuraman Studios Mobile - Studio</title>')
rep('<meta name="apple-mobile-web-app-title" content="Godot">', '<meta name="apple-mobile-web-app-title" content="Sethuraman">')
rep('<link id="-gd-engine-icon" rel="icon" type="image/png" href="favicon.png">', '<link id="-gd-engine-icon" rel="icon" type="image/png" href="../icon.png">')
rep('<link rel="apple-touch-icon" type="image/png" href="favicon.png">', '<link rel="apple-touch-icon" type="image/png" href="../apple-touch-icon.png">')
rep('<link rel="manifest" href="manifest.json">', '<link rel="manifest" href="../manifest.json">\n<script>try { if (sessionStorage.getItem("ss_ok") !== "1") { location.replace("../index.html"); } } catch (e) {}</script>')
rep('<div id="tabs-buttons">', '<div id="tabs-buttons">\n<button class="btn tab-btn" onclick="location.href=\'../index.html\'">&#8962; Sethuraman Studios</button>')
rep('<script src="godot.editor.js"></script>', open("studio_head.js", encoding="utf-8").read() + '\n<script src="godot.editor.js"></script>')
rep("""	if (missing.length || localStorage.getItem('welcomeModalDismissed') !== 'true') {
		document.getElementById('welcome-modal').style.display = 'block';
		document.getElementById('welcome-modal-dismiss').focus();
	}""", """	if (missing.length && !window.crossOriginIsolated && sessionStorage.getItem('ss_coi') !== '1' && 'serviceWorker' in navigator) {
		sessionStorage.setItem('ss_coi', '1');
		navigator.serviceWorker.ready.then(function () { location.reload(); });
		setTimeout(function () { location.reload(); }, 4000);
		return;
	}
	if (missing.length) { document.getElementById('welcome-modal').style.display = 'block'; return; }
	sessionStorage.removeItem('ss_coi');
	ssAutoStart();""")
rep("function preloadZip(target) {", open("studio_start.js", encoding="utf-8").read() + "\nfunction preloadZip(target) {")
open(dst, "w", encoding="utf-8").write(s)
w = open(sw_src, encoding="utf-8").read()
for a, b in [('const CACHED_FILES = ["godot.editor.html"', 'const CACHED_FILES = ["index.html"'),
             ("const CACHE_VERSION = '4.7.2.stable.official';", "const CACHE_VERSION = '4.7.2.stable.official-ss1';")]:
    if a not in w:
        sys.exit("sw patch failed")
    w = w.replace(a, b)
open(sw_dst, "w", encoding="utf-8").write(w)
print("studio page ready")
