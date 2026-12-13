// Start the editor straight away, with the game zip the home screen handed over (if any)
function ssTakeHandoff() {
	return new Promise(function (resolve) {
		let req;
		try { req = indexedDB.open('ss-mobile', 1); } catch (e) { resolve(null); return; }
		req.onupgradeneeded = function () { req.result.createObjectStore('handoff'); };
		req.onerror = function () { resolve(null); };
		req.onsuccess = function () {
			const t = req.result.transaction('handoff', 'readwrite');
			const st = t.objectStore('handoff');
			const g = st.get('zip');
			g.onsuccess = function () { const v = g.result; st.delete('zip'); t.oncomplete = function () { resolve(v || null); }; };
			g.onerror = function () { resolve(null); };
		};
	});
}
function ssAutoStart() {
	ssTakeHandoff().then(function (zip) {
		let buf = null;
		if (zip) { const u8 = zip instanceof Uint8Array ? zip : new Uint8Array(zip); buf = u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength); }
		startEditor(buf);
	});
}
