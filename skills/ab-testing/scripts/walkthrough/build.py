#!/usr/bin/env python3
"""Build the walkthrough scripts from src/.

Every generated file is ONE async expression,

    (async () => { ...helpers...; try { ...stage... } catch (e) { ...scriptError... } })()

with no top-level `await`, so it can be passed unchanged to an approved in-page evaluate call
that awaits the promise and returns its value. The promise resolves to one JSON string: the
script's whole result. The same string is left on `window.__nw`, so a host that cuts a long
return value can read it again from the page.

Two kinds of file come out of src/, both written next to this file:

* A single script (SINGLES): one stage.

* A per-page bundle (BUNDLES): the stages that always run together on one page, in order, in
  one evaluation. The shared helpers go in once instead of once per stage. Each stage runs in
  its own try/catch, so one failing stage never loses the others, and the bundle resolves to
  ONE JSON object keyed by stage name ({"probe_theme": {...}, "read_home": {...}, ...}).

Every file is self-contained (it carries the helpers it uses), so nothing depends on another
script having run first and a store's CSP cannot break the read. No file throws: an error
comes back as {"scriptError": ..., "stage": ...}.

A result enters a model's context, so each stage has a size cap in characters (CAPS, else
DEFAULT_CAP), enforced by nwPack in src/_common.js. A bundle's result is at most the sum of
its stages' caps.

Comment lines and blank lines are dropped from the output to keep the files small. The code
itself is left as written, never minified: a plugin directory's security scan can hold
minified code for manual review. Comments belong in src/.

A stage that only ever runs inside a bundle gets no single file (read_policy, dismiss_consent,
settle_capture, capture_blocks, shoot_prep).

Run from anywhere:

    python3 -B scripts/walkthrough/build.py           rebuild the generated files
    python3 -B scripts/walkthrough/build.py --check   write nothing; fail if they are stale
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"

SINGLES = [
    "read_home", "probe_theme", "read_collection", "read_pdp", "add_to_cart", "read_cart",
    "click_checkout", "read_checkout_entry", "restore_cart",
    # The prototype's reference capture: after the capture bundle, one shoot_next per scroll
    # position, then unshoot. shoot_header is shoot_next's first step on its own.
    "shoot_header", "shoot_next", "unshoot",
]
# Output file -> the stages it runs, in order.
BUNDLES = {
    "home": ["probe_theme", "read_home", "read_policy"],
    "pdp_cart": ["read_pdp", "add_to_cart"],
    # The prototype's reference capture of one page, and the two-stage settle used before a
    # screenshot of any other page (a borrowed element).
    "capture": ["dismiss_consent", "settle_capture", "probe_theme", "capture_blocks", "shoot_prep"],
    "settle": ["dismiss_consent", "settle_capture"],
}
# Result size caps, in characters of JSON. The page reads share the default; a stage whose
# result is small by nature gets a tighter one.
DEFAULT_CAP = 6000
CAPS = {"probe_theme": 800, "click_checkout": 600, "read_checkout_entry": 3000, "restore_cart": 4000,
        "dismiss_consent": 900, "settle_capture": 700, "capture_blocks": 9000, "shoot_prep": 900,
        "shoot_header": 300, "shoot_next": 1500, "unshoot": 500}
HELPER_RE = re.compile(r"^const (\w+) = ", re.M)
ERR = "String(e && e.message || e).slice(0, 200)"


def strip(text: str) -> str:
    """Drop comment-only lines and blank lines. Code lines are kept exactly as written."""
    return "\n".join(l for l in text.splitlines() if l.strip() and not l.strip().startswith("//"))


def split_helpers(common: str) -> dict[str, str]:
    """Map helper name -> its full `const name = ...;` statement (top-level only)."""
    starts = [(m.start(), m.group(1)) for m in HELPER_RE.finditer(common)]
    helpers = {}
    for i, (pos, name) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(common)
        helpers[name] = strip(common[pos:end]) + "\n"
    return helpers


def needed(texts: list[str], helpers: dict[str, str]) -> list[str]:
    want, queue = set(), list(texts)
    while queue:
        text = queue.pop()
        for name in helpers:
            if name not in want and re.search(rf"\b{name}\b", text):
                want.add(name)
                queue.append(helpers[name])
    return [n for n in helpers if n in want]  # keep definition order


def cap(name: str) -> int:
    return CAPS.get(name, DEFAULT_CAP)


def single(name: str, body: str, helpers: dict[str, str]) -> str:
    # The stage body calls emit(out): pack to this stage's cap, leave on window.__nw, return whole.
    prelude = "".join(helpers[n] for n in needed([body, "nwPack nwSend"], helpers))
    return ("(async () => {\n"
            f"{prelude}"
            f"const emit = (o, m = {cap(name)}) => nwSend(nwPack(o, m));\n"
            f"try {{\n{body}\n}} catch (e) {{ "
            f"return nwSend(JSON.stringify({{ scriptError: {ERR}, stage: '{name}' }})); }}\n"
            "})()\n")


def bundle(stages: list[str], bodies: dict[str, str], helpers: dict[str, str]) -> str:
    """One evaluation for one page: each stage packs its own result, the bundle returns them together."""
    names = needed([bodies[s] for s in stages] + ["nwPack nwSend"], helpers)
    parts = ["(async () => {\n", "".join(helpers[n] for n in names),
             "const nwParts = [];\n"
             "const nwStage = async (name, cap, fn) => {\n"
             "  let s;\n"
             f"  try {{ s = await fn((o, m = cap) => nwPack(o, m)); }} catch (e) {{ s = JSON.stringify({{ scriptError: {ERR}, stage: name }}); }}\n"
             "  try { JSON.parse(s); } catch (e) { s = JSON.stringify({ scriptError: 'stage returned no JSON result', stage: name }); }\n"
             "  nwParts.push(JSON.stringify(name) + ':' + s);\n"
             "};\n"]
    for s in stages:
        parts.append(f"await nwStage('{s}', {cap(s)}, async (emit) => {{\n{bodies[s]}\n}});\n")
    parts.append("return nwSend('{' + nwParts.join(',') + '}');\n})()\n")
    return "".join(parts)


def build() -> dict[str, tuple[str, str, int]]:
    """Return {file name: (text, source description, result cap)} for every generated file."""
    helpers = split_helpers((SRC / "_common.js").read_text())
    stages = sorted({s for group in BUNDLES.values() for s in group} | set(SINGLES))
    bodies = {n: strip((SRC / f"{n}.js").read_text()) for n in stages}
    out = {}
    for name in SINGLES:
        out[name] = (single(name, bodies[name], helpers), f"src/_common.js + src/{name}.js", cap(name))
    for name, group in BUNDLES.items():
        source = "src/_common.js + " + " + ".join(f"src/{s}.js" for s in group)
        out[name] = (bundle(group, bodies, helpers), source, sum(cap(s) + len(s) + 4 for s in group) + 2)
    files = {}
    for name, (code, source, limit) in out.items():
        header = (f"// GENERATED by build.py from {source}. Do not edit by hand: change src/ and run build.py. "
                  f"One async expression; it resolves to the result as one JSON string "
                  f"(at most {limit} characters), also left on window.__nw.\n")
        files[f"{name}.js"] = (header + code, source, limit)
    return files


def main(argv: list[str]) -> int:
    files = build()
    on_disk = {p.name for p in HERE.glob("*.js")}
    if "--check" in argv:
        stale = [n for n, (text, _, _) in files.items() if not (HERE / n).is_file() or (HERE / n).read_text() != text]
        extra = sorted(on_disk - set(files))
        for n in stale:
            print(f"stale: {n}")
        for n in extra:
            print(f"not generated by build.py: {n}")
        if not stale and not extra:
            print(f"up to date: {len(files)} generated files")
        return 1 if stale or extra else 0
    for n, (text, source, limit) in files.items():
        (HERE / n).write_text(text)
        print(f"{n:24s} {len(text):6d} bytes  result <= {limit:5d} chars  {source}")
    for n in sorted(on_disk - set(files)):
        (HERE / n).unlink()
        print(f"removed {n} (no longer generated)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
