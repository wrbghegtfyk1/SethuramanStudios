<script>
// Games must come in through "Bring a game to the iPad" on the home screen, which checks they aren't too strong.
window.addEventListener('drop', function (e) {
	const items = e.dataTransfer ? Array.from(e.dataTransfer.items || []) : [];
	const files = e.dataTransfer ? Array.from(e.dataTransfer.files || []) : [];
	const isFolder = items.some(function (it) { const en = it.webkitGetAsEntry ? it.webkitGetAsEntry() : null; return en && en.isDirectory; });
	const isGame = files.some(function (f) { return /\.zip$/i.test(f.name) || f.name === 'project.godot'; });
	if (isFolder || isGame) {
		e.preventDefault(); e.stopImmediatePropagation();
		alert('To bring a game onto the iPad, go back to the Sethuraman Studios home screen and use "Bring a game to the iPad".\n\nIt checks the game first - big AAA games are too strong for the iPad.');
	}
}, true);
</script>
