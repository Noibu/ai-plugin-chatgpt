#!/usr/bin/env python3
"""Work out where each part of the page sits inside the screenshots.

Usage:
  python plan_slices.py <prototype-dir>
  python plan_slices.py <prototype-dir> --code <blockId>[,<blockId>...]   (or --code none)

Standard library only: no image is opened for editing, resized or rewritten. The script reads
each screenshot's pixel size from its JPEG or PNG header and writes, into
<prototype-dir>/capture.json, which rows of which screenshot show each block, the header and the
product thumbnail. build_prototype.py then embeds every screenshot once and shows each part as a
CSS crop of it. Run it after capture.json is written and again whenever its screenshots or blocks
change; build_prototype.py refuses a capture.json this script has not planned.

capture.json "level" says how the live page was read (references/prototype/capture.md):

  "scripted"  read by the capture scripts. capture.json is their output: viewport {width, height}
              in CSS px, blocks [{id, top, height}] in document coordinates, shots
              [{file, scrollY}] (shots/s0.jpg, s1.jpg, …, header hidden), headerShot
              (shots/header.jpg: scroll 0, header showing) and header {top, height, badgeRect?}.
              Writes blocks[].strips, header.strip and thumb (from copy.imageRect). The scale of
              each screenshot is its pixel width divided by viewport.width; no pixel ratio is
              assumed.
  "snapshot"  viewport screenshots taken with ordinary browser controls, no script. Needs only
              shots [{file}] (shots/s0.jpg, s1.jpg, …), top of the page first. Optional on a
              shot: "text" (what it shows, typed from what was read), "role", "trimTop" /
              "trimBottom" (rows to leave out: a sticky header, an overlap with the next shot),
              "atc" {x, y, w, h, label} (the add-to-cart button, marked by eye), "bands"
              [{id?, role?, text?, to}] (cut the shot into several blocks at those rows).
              Everything on a shot is in that screenshot's own pixels. Optional
              viewport.cssWidth: the window's width in CSS px when the browser reported it;
              without it one image pixel is taken as one CSS px. Writes viewport and blocks (one
              per shot or band); blocks are rebuilt from shots on every run.
  "none"      the live page was not looked at. The page is composed, so "composedFrom" is
              required.

"composedFrom" ("code" or "outline") says the page is not shown from its screenshots but drawn
from built/: built/<id>.html for each block (a block with no file is left out), or, with no
blocks at all, built/mock.html. It is required with level "none" and for every mobile prototype
(a browser screenshot is never shown in the phone frame); the screenshots then stay available
as crop sources. Blocks are [{id, role?, text?, items?}].

Any level may list "borrowed" [{name, page, file, note}]: other screenshots the design crops from
(an element the store shows on another page, or a still of the variation).

--code marks which blocks of a scripted capture are drawn from built/<id>.html instead of their
screenshot, after the built block was compared with the live page by eye
(references/prototype/build-from-code.md). Every other block goes back to its screenshot.
"""
import json
import re
import struct
import sys
from pathlib import Path

LEVELS = ("scripted", "snapshot", "none")
ID = re.compile(r"^[A-Za-z0-9][\w-]*$")
DESKTOP_MIN_WIDTH = 700     # CSS px; the capture scripts call a narrower window "narrow"
PAGE_CAP = 3_500_000        # build_prototype.py refuses a page above this
PAGE_OVERHEAD = 120_000     # the page without its screenshots, roughly


class Stop(Exception):
    pass


def image_size(path):
    """(width, height, mime) of a JPEG or PNG, read from its header."""
    data = Path(path).read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return w, h, "image/png"
    if data[:2] == b"\xff\xd8":
        i, n = 2, len(data)
        while i + 9 < n:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker == 0xFF:
                i += 1
                continue
            if marker in (0x01,) or 0xD0 <= marker <= 0xD9:
                i += 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h, "image/jpeg"
            i += 2 + seg
    raise Stop(f"{path} is not a JPEG or PNG the script can read; save the screenshot as JPEG or PNG")


def shot_id(entry, fallback=None):
    sid = entry.get("id") or fallback or Path(str(entry.get("file") or "")).stem
    if not ID.match(str(sid)):
        raise Stop(f"\"{sid}\" can't be a screenshot id; name the file with letters, digits, - and _ only")
    return str(sid)


def listed_shots(cap):
    """[(id, kind, entry)] for every screenshot capture.json names: the header shot, the page
    shots, then the borrowed ones."""
    out = []
    if cap.get("headerShot"):
        out.append(("header", "header", {"file": cap["headerShot"]}))
    for s in cap.get("shots") or []:
        if not isinstance(s, dict) or not s.get("file"):
            raise Stop("every entry of shots needs \"file\", a path inside the prototype folder")
        out.append((shot_id(s), "page", s))
    for b in cap.get("borrowed") or []:
        if not isinstance(b, dict) or not b.get("file"):
            raise Stop("every entry of borrowed needs \"file\", a path inside the prototype folder")
        out.append((shot_id(b), "borrowed", b))
    seen = set()
    for sid, _, entry in out:
        if sid in seen:
            raise Stop(f"two screenshots share the id \"{sid}\"; give each file its own name")
        seen.add(sid)
        f = str(entry["file"])
        if f.startswith("/") or ".." in Path(f).parts:
            raise Stop(f"{f}: screenshots must sit inside the prototype folder")
    return out


def measure(d, cap):
    index = {}
    for sid, kind, entry in listed_shots(cap):
        p = d / entry["file"]
        if not p.is_file():
            raise Stop(f"{entry['file']} is listed in capture.json but is not in the prototype folder; save the screenshot there or take it off the list")
        w, h, mime = image_size(p)
        index[sid] = {"file": entry["file"], "kind": kind, "w": w, "h": h, "mime": mime, "bytes": p.stat().st_size}
    return index


def num(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise Stop(f"{what} must be a number")
    return v


def plan_scripted(d, cap, index):
    vp = cap.get("viewport") or {}
    vw, vh = num(vp.get("width"), "viewport.width"), num(vp.get("height"), "viewport.height")
    if vw <= 0 or vh <= 0:
        raise Stop("viewport.width and viewport.height must be above 0")
    if vp.get("name") not in ("desktop", "narrow"):
        vp["name"] = "desktop" if vw >= DESKTOP_MIN_WIDTH else "narrow"
    cap["viewport"] = vp
    shots = []
    for s in cap.get("shots") or []:
        sid = shot_id(s)
        shots.append((num(s.get("scrollY"), f"shots: scrollY of {s['file']}"), sid, index[sid]["w"] / vw))
    if not shots:
        raise Stop("a scripted capture needs shots [{file, scrollY}]; none are listed")
    shots.sort(key=lambda x: x[0])
    cap["scale"] = round(shots[0][2], 4)
    for sid, meta in index.items():
        meta["scale"] = round(meta["w"] / vw, 4) if meta["kind"] != "borrowed" else cap["scale"]

    def region(top, height):
        """Rows [top, top+height) of the document as strips of the shots, in each shot's pixels."""
        strips, y, end = [], top, top + height
        while y < end - 1e-6:
            src = None
            for sy, sid, k in shots:
                if sy <= y < sy + vh:
                    src = (sy, sid, k)
            if not src:
                nxt = min((sy for sy, _, _ in shots if sy > y), default=end)
                take = min(end, nxt) - y
                strips.append({"shot": None, "y": 0, "h": max(1, round(take * shots[0][2]))})
                y += take
                continue
            sy, sid, k = src
            take = min(end, sy + vh) - y
            py = min(index[sid]["h"] - 1, max(0, round((y - sy) * k)))
            ph = max(1, min(index[sid]["h"] - py, round(take * k)))
            strips.append({"shot": sid, "y": py, "h": ph})
            y += take
        return strips

    hdr = cap.get("header") or {}
    if cap.get("headerShot") and hdr.get("height"):
        hk = index["header"]["w"] / vw
        top = max(0, round(num(hdr.get("top", 0), "header.top") * hk))
        hdr["strip"] = {"shot": "header", "y": top, "h": max(1, min(index["header"]["h"] - top, round(num(hdr["height"], "header.height") * hk)))}
        cap["header"] = hdr
    elif "strip" in hdr:
        hdr.pop("strip")
    planned = missing = 0
    for b in cap.get("blocks") or []:
        if not isinstance(b, dict) or not b.get("id"):
            raise Stop("every block needs an id")
        if num(b.get("height", 0), f"block {b['id']} height") < 2:
            b.pop("strips", None)
            continue
        b["strips"] = region(num(b.get("top"), f"block {b['id']} top"), b["height"])
        b.setdefault("render", "image")
        planned += 1
        missing += any(s["shot"] is None for s in b["strips"])
    ir = (cap.get("copy") or {}).get("imageRect")
    cap.pop("thumb", None)
    if isinstance(ir, dict) and ir.get("w") and ir.get("h"):
        best = None
        for sy, sid, k in shots:
            lo, hi = max(ir["y"], sy), min(ir["y"] + ir["h"], sy + vh)
            if hi - lo > 0 and (best is None or hi - lo > best[0]):
                best = (hi - lo, sy, sid, k, lo)
        if best:
            cover, sy, sid, k, lo = best
            side = min(ir["w"], cover)
            x = (ir["x"] + (ir["w"] - side) / 2) * k
            y = (lo - sy + (cover - side) / 2) * k
            w = max(1, round(side * k))
            x, y = max(0, min(index[sid]["w"] - w, round(x))), max(0, min(index[sid]["h"] - w, round(y)))
            cap["thumb"] = {"shot": sid, "x": x, "y": y, "w": w, "h": w}
    note = f"{planned} blocks from {len(shots)} screenshots at {cap['scale']:g}x"
    if hdr.get("strip"):
        note += ", header"
    if missing:
        note += f"; {missing} block(s) have rows no screenshot covers (drawn blank): take the missing positions or remove those blocks"
    return note


def plan_snapshot(d, cap, index):
    given = (cap.get("viewport") or {}).get("cssWidth")
    pages = [(shot_id(s), s) for s in cap.get("shots") or []]
    if not pages:
        raise Stop("a snapshot capture needs shots [{file}], the top of the page first; none are listed")
    widths = sorted({index[sid]["w"] for sid, _ in pages})
    if len(widths) > 1:
        raise Stop(f"the page screenshots differ in width ({', '.join(str(w) for w in widths)} px); take them all at the same window size")
    w0, h0 = index[pages[0][0]]["w"], index[pages[0][0]]["h"]
    if given is not None and (num(given, "viewport.cssWidth") <= 0 or given > w0):
        raise Stop("viewport.cssWidth is the browser window's width in CSS px; it can't be 0 or wider than the screenshots. Leave it out when the browser did not report it")
    dpr = round(w0 / given, 4) if given else 1
    vw = w0 / dpr
    cap["viewport"] = {"width": round(vw), "height": round(h0 / dpr), "name": "desktop" if vw >= DESKTOP_MIN_WIDTH else "narrow"}
    if given:
        cap["viewport"]["cssWidth"] = given
    cap["scale"] = dpr
    for meta in index.values():
        meta["scale"] = dpr
    if cap.get("headerShot"):
        raise Stop("a snapshot capture has no separate header screenshot (that needs the scripted read); list it in shots or remove headerShot")
    cap.pop("header", None)
    # A composed page lists its own blocks (drawn from built/); its screenshots are crop sources only.
    authored = [b for b in cap.get("blocks") or [] if isinstance(b, dict) and not b.get("strips")] if cap.get("composedFrom") else []
    blocks, used, top = [], set(), 0.0
    atc_seen = False
    for sid, s in pages:
        sh = index[sid]["h"]
        t0, t1 = num(s.get("trimTop", 0), f"{sid} trimTop"), sh - num(s.get("trimBottom", 0), f"{sid} trimBottom")
        if not 0 <= t0 < t1 <= sh:
            raise Stop(f"{sid}: trimTop and trimBottom leave no rows of a screenshot {sh} px tall")
        bands = s.get("bands") or [{"id": s.get("block") or sid, "role": s.get("role"), "text": s.get("text"), "to": t1}]
        if not isinstance(bands, list) or not all(isinstance(x, dict) for x in bands):
            raise Stop(f"{sid}: bands is a list of {{id?, role?, text?, to}}")
        y = t0
        atc = s.get("atc")
        if atc is not None:
            if not isinstance(atc, dict) or any(not isinstance(atc.get(k), (int, float)) for k in ("x", "y", "w", "h")):
                raise Stop(f"{sid}: atc is {{x, y, w, h, label}} in the screenshot's pixels")
            if atc["w"] < 4 or atc["h"] < 4 or atc["x"] < 0 or atc["x"] + atc["w"] > index[sid]["w"] or not t0 <= atc["y"] or atc["y"] + atc["h"] > t1:
                raise Stop(f"{sid}: the atc rectangle runs outside the rows this screenshot shows")
            if atc_seen:
                raise Stop("only one screenshot can carry \"atc\": mark the page's main add-to-cart button once")
        placed = False
        for n, band in enumerate(bands):
            last = n == len(bands) - 1
            to = t1 if last else num(band.get("to"), f"{sid} band {n + 1} \"to\"")
            if not y < to <= t1:
                raise Stop(f"{sid}: band {n + 1} must end below row {y} and at or above row {t1}; bands go top to bottom")
            bid = str(band.get("id") or (f"{sid}-{n + 1}" if len(bands) > 1 else sid))
            if not ID.match(bid) or bid in used:
                raise Stop(f"{sid}: block id \"{bid}\" is missing, repeated or not made of letters, digits, - and _")
            used.add(bid)
            block = {"id": bid, "role": band.get("role") or "still", "text": band.get("text") or "", "render": "image",
                     "top": round(top, 2), "height": round((to - y) / dpr, 2), "strips": [{"shot": sid, "y": int(y), "h": int(to - y)}], "items": []}
            if atc and not placed and y <= atc["y"] and atc["y"] + atc["h"] <= to:
                block["items"].append({"id": "atc", "kind": "atc", "label": atc.get("label") or (cap.get("copy") or {}).get("atc") or "Add to cart", "approx": True,
                                       "rect": {"x": round(atc["x"] / dpr, 2), "y": round((atc["y"] - y) / dpr, 2), "w": round(atc["w"] / dpr, 2), "h": round(atc["h"] / dpr, 2)}})
                placed = atc_seen = True
            blocks.append(block)
            top += (to - y) / dpr
            y = to
        if atc and not placed:
            raise Stop(f"{sid}: the atc rectangle crosses a band boundary; move the boundary so the button sits inside one band")
    cap["blocks"] = blocks
    cap["docHeight"] = round(top)
    if authored:
        seen = set()
        for b in authored:
            if not ID.match(str(b.get("id") or "")) or b["id"] in seen:
                raise Stop("every block needs its own id made of letters, digits, - and _")
            seen.add(b["id"])
        cap["blocks"] = authored
        cap.pop("docHeight", None)
    th = cap.get("thumb")
    if th is not None:
        ok = isinstance(th, dict) and th.get("shot") in index and all(isinstance(th.get(k), int) and th[k] >= 0 for k in ("x", "y", "w", "h")) and th["w"] > 0 and th["h"] > 0
        if not ok or th["x"] + th["w"] > index[th["shot"]]["w"] or th["y"] + th["h"] > index[th["shot"]]["h"]:
            raise Stop("thumb is {shot, x, y, w, h}: a region inside a listed screenshot, in its pixels")
    if authored:
        return f"{len(authored)} blocks of a composed page; {len(pages)} screenshot(s), {cap['viewport']['width']} px wide, kept as crop sources for its pictures"
    return f"{len(blocks)} blocks from {len(pages)} screenshots, {cap['viewport']['width']} px wide ({cap['viewport']['name']}); positions are approximate"


def plan_none(d, cap, index):
    if cap.get("composedFrom") not in ("code", "outline"):
        raise Stop("with level \"none\" the page is composed: set \"composedFrom\" to \"code\" (built from the store's code) or \"outline\" (a simplified outline, not a capture)")
    cap["scale"] = 1
    for meta in index.values():
        meta["scale"] = 1
    if cap.get("headerShot"):
        raise Stop("a composed page has no header screenshot; draw the header as a block in built/, or remove headerShot")
    cap.pop("header", None)
    used = set()
    for b in cap.get("blocks") or []:
        if not isinstance(b, dict) or not ID.match(str(b.get("id") or "")) or b["id"] in used:
            raise Stop("every block needs its own id made of letters, digits, - and _")
        used.add(b["id"])
        b.pop("strips", None)
    return "no screenshot of the page"


def composed_note(d, cap):
    """What a composed page still needs in built/. Blocks without a file are left out of the page."""
    blocks = cap.get("blocks") or []
    have = [b["id"] for b in blocks if (d / "built" / f"{b['id']}.html").is_file()]
    if not blocks:
        return "; composed page (" + cap["composedFrom"] + "): " + ("built/mock.html" if (d / "built" / "mock.html").is_file() else "write built/mock.html, or list blocks and write built/<id>.html for each, before the build")
    if not have:
        return f"; composed page ({cap['composedFrom']}): no built/<id>.html yet for any of the {len(blocks)} blocks; write them before the build"
    left = [b["id"] for b in blocks if b["id"] not in have]
    return f"; composed page ({cap['composedFrom']}): {len(have)} block(s) in built/" + (f", {len(left)} without a file will be left out ({', '.join(left[:8])}{'…' if len(left) > 8 else ''})" if left else "")


def mark_code(d, cap, ids):
    if cap.get("level") != "scripted" or cap.get("composedFrom"):
        raise Stop("--code is for a scripted capture shown from its screenshots, where a block can be drawn from built/<id>.html or from its screenshot; a composed page is always drawn from built/")
    blocks = {b["id"]: b for b in cap.get("blocks") or []}
    for bid in ids:
        if bid not in blocks:
            raise Stop(f"\"{bid}\" is not a block in capture.json (blocks: {', '.join(blocks)})")
        if not (d / "built" / f"{bid}.html").is_file():
            raise Stop(f"built/{bid}.html does not exist, so block \"{bid}\" can't be drawn from code")
    built = [bid for bid in blocks if (d / "built" / f"{bid}.html").is_file()]
    for bid, b in blocks.items():
        b["render"] = "code" if bid in ids else "image"
    cap["codeCheck"] = {"by": "eye", "code": [b for b in blocks if b in ids], "image": [b for b in built if b not in ids]}
    cap["liveMatchesRepo"] = round(len(ids) / len(built), 2) if built else None
    return f"; drawn from code: {', '.join(cap['codeCheck']['code']) or 'none'}"


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) < 1 or (len(args) > 1 and "--code" not in argv):
        sys.exit(__doc__)
    d = Path(args[0])
    code = None
    if "--code" in argv:
        i = argv.index("--code")
        if i + 1 >= len(argv):
            sys.exit("--code needs block ids separated by commas, or none")
        code = [x for x in argv[i + 1].split(",") if x and x != "none"]
    path = d / "capture.json"
    if not path.is_file():
        sys.exit(f"{path} does not exist; write capture.json first (references/prototype/capture.md)")
    try:
        cap = json.loads(path.read_text())
        if not isinstance(cap, dict):
            raise Stop("capture.json must be an object")
        level = cap.get("level")
        if level not in LEVELS:
            raise Stop("it needs \"level\": \"scripted\" (read by script), \"snapshot\" (screenshots only) or \"none\" (no screenshot of the page)")
        index = measure(d, cap)
        if "composedFrom" in cap and cap["composedFrom"] not in ("code", "outline"):
            raise Stop("composedFrom is \"code\" (the page is built from the store's code) or \"outline\" (a simplified outline); leave it out when the page is shown from its screenshots")
        note = {"scripted": plan_scripted, "snapshot": plan_snapshot, "none": plan_none}[level](d, cap, index)
        if code is not None:
            note += mark_code(d, cap, code)
        if cap.get("composedFrom"):
            note += composed_note(d, cap)
            loose = sorted(f.name for f in (d / "shots").glob("*") if f.suffix.lower() in (".jpg", ".jpeg", ".png")) if (d / "shots").is_dir() else []
            if loose and not index:
                note += (f"; warning: shots/ holds {len(loose)} screenshot(s) but capture.json lists none, so the page can't show the store's pictures. "
                         "List them under \"shots\" (with the level the read reached, usually \"snapshot\") and crop the product photos from them")
        cap["shotIndex"] = index
        cap["planned"] = True
    except Stop as e:
        sys.exit(f"capture.json: {e}\nNothing was written.")
    except (ValueError, KeyError, TypeError) as e:
        sys.exit(f"capture.json could not be planned: {e}\nNothing was written.")
    path.write_text(json.dumps(cap, indent=2, ensure_ascii=False) + "\n")
    total = sum(m["bytes"] for m in index.values())
    print(f"planned {note}; {len(index)} screenshot(s), {total / 1e6:.2f} MB on disk")
    shown = set() if cap.get("composedFrom") else {s["shot"] for b in cap.get("blocks") or [] for s in b.get("strips") or [] if s.get("shot")}
    if (cap.get("header") or {}).get("strip") and not cap.get("composedFrom"):
        shown.add("header")
    est = PAGE_OVERHEAD + sum(index[sid]["bytes"] for sid in shown) * 4 // 3
    if est > PAGE_CAP:
        print(f"warning: the {len(shown)} screenshots the page shows come to about {est / 1e6:.1f} MB once embedded, over the {PAGE_CAP / 1e6:.1f} MB page limit, so the build will refuse. "
              "They can't be made smaller here: take fewer positions (stop below the tested area), or remove blocks from the end of capture.json (the footer first) and run this again.")


if __name__ == "__main__":
    main(sys.argv)
