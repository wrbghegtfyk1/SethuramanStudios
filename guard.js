// Sethuraman Studios Mobile - "is this game too strong for the iPad?"
// Looks inside a project .zip without unpacking it all: reads the zip's table of contents,
// adds up the sizes, finds project.godot and reads which graphics mode it uses.
// Rules (same as the laptop remote):
//   - graphics must be "mobile" or "gl_compatibility". Forward Plus (the AAA mode, and Godot's default) is too strong.
//   - the game must be 150 MB or less when unpacked, with at most 4000 files.

export const MAX_MB = 150;
export const MAX_FILES = 4000;

function u16(v, o) { return v.getUint16(o, true); }
function u32(v, o) { return v.getUint32(o, true); }

async function inflateRaw(bytes) {
  const ds = new DecompressionStream("deflate-raw");
  const out = new Response(new Blob([bytes]).stream().pipeThrough(ds));
  return new Uint8Array(await out.arrayBuffer());
}

function listEntries(buf) {
  const v = new DataView(buf);
  // find "end of central directory" (searching back from the end, past any comment)
  let eocd = -1;
  for (let i = buf.byteLength - 22; i >= Math.max(0, buf.byteLength - 65557); i--) {
    if (u32(v, i) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error("That file isn't a .zip, or it's damaged.");
  let count = u16(v, eocd + 10);
  let cdOff = u32(v, eocd + 16);
  if (cdOff === 0xffffffff || count === 0xffff) throw new Error("That zip is enormous (zip64) - it's far too big for the iPad.");
  const dec = new TextDecoder();
  const entries = [];
  let p = cdOff;
  for (let n = 0; n < count; n++) {
    if (u32(v, p) !== 0x02014b50) throw new Error("That zip looks damaged.");
    const method = u16(v, p + 10), csize = u32(v, p + 20), usize = u32(v, p + 24);
    const nl = u16(v, p + 28), el = u16(v, p + 30), cl = u16(v, p + 32), local = u32(v, p + 42);
    const name = dec.decode(new Uint8Array(buf, p + 46, nl));
    entries.push({ name, method, csize, usize, local });
    p += 46 + nl + el + cl;
  }
  return entries;
}

async function readEntry(buf, e) {
  const v = new DataView(buf);
  const nl = u16(v, e.local + 26), el = u16(v, e.local + 28);
  const data = new Uint8Array(buf, e.local + 30 + nl + el, e.csize);
  if (e.method === 0) return data;
  if (e.method === 8) return inflateRaw(data);
  throw new Error("That zip uses a packing method the iPad can't read.");
}

// returns { ok, name, reason, renderer, mb, files }
export async function checkGameZip(file) {
  if (file.size > MAX_MB * 1024 * 1024) {
    return { ok: false, reason: `This file is ${Math.round(file.size / 1048576)} MB. The iPad edition can only take games up to ${MAX_MB} MB.` };
  }
  const buf = await file.arrayBuffer();
  const entries = listEntries(buf).filter((e) => !e.name.endsWith("/"));
  const total = entries.reduce((n, e) => n + e.usize, 0);
  const mb = Math.round(total / 1048576);
  const projects = entries.filter((e) => e.name === "project.godot" || e.name.endsWith("/project.godot"))
    .sort((a, b) => a.name.length - b.name.length);
  if (!projects.length) return { ok: false, reason: "There's no game inside that zip (no project.godot). Pick a zip of a Sethuraman Studios game." };
  const text = new TextDecoder().decode(await readEntry(buf, projects[0]));
  const nameMatch = text.match(/config\/name="([^"]*)"/);
  const name = nameMatch ? nameMatch[1] : "This game";
  // rendering_method.mobile etc. are overrides; we want the main setting
  const rm = text.match(/^\s*renderer\/rendering_method\s*=\s*"([^"]+)"/m);
  const renderer = rm ? rm[1] : "forward_plus";   // Godot's default when it isn't set
  const res = { name, renderer, mb, files: entries.length };
  if (renderer !== "mobile" && renderer !== "gl_compatibility") {
    return { ...res, ok: false, reason: `${name} is a big AAA game (Forward Plus graphics). It's too strong for the iPad - keep working on it on the laptop, or use the Laptop remote.` };
  }
  if (total > MAX_MB * 1024 * 1024) {
    return { ...res, ok: false, reason: `${name} is ${mb} MB unpacked. The iPad edition can only take games up to ${MAX_MB} MB.` };
  }
  if (entries.length > MAX_FILES) {
    return { ...res, ok: false, reason: `${name} has ${entries.length} files - too many for the iPad (up to ${MAX_FILES}).` };
  }
  return { ...res, ok: true };
}
