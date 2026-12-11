#!/usr/bin/env python3
"""Turn a build folder's original/ and changed/ files into a patch and a file table.

    python3 -B make_patch.py <build folder> --flag-key <flag key> [--slug <slug>]

Reads   <build folder>/original/<path>   each touched file, exactly as the source has it
        <build folder>/changed/<path>    the same files with the variation, and any new file
Writes  <build folder>/ab-<slug>.patch   a patch `git apply` accepts
        <build folder>/files.md          the table of files changed

When a check fails nothing is written, and an older patch in the folder is removed. Standard library only.
"""
import sys
sys.dont_write_bytecode = True
import argparse, difflib, json, pathlib, re

LIQUID_BLOCKS = ('if', 'unless', 'for', 'case', 'capture', 'form', 'paginate', 'tablerow', 'comment', 'raw', 'schema', 'style', 'javascript', 'stylesheet')
SCRIPT_TYPES = {'.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.css', '.scss'}
SHARED_HINTS = ('product', 'collection', 'cart', 'card', 'header', 'layout', 'theme.liquid', 'base.html')
LITERALS = [(re.compile(r'cdn\.shopify\.com/s/files/[^\s"\')]+\.(?:jpe?g|png|webp|gif|avif)', re.I), 'an image address'),
            (re.compile(r'/products/[a-z0-9][a-z0-9-]{2,}', re.I), 'one product\'s address'),
            (re.compile(r'gid://shopify/\w+/\d+'), 'a Shopify id')]


def fail(messages, stale=()):
    for path in stale:  # never leave an older patch beside files that no longer match it
        if path.is_file():
            path.unlink()
    print('The patch was not written:')
    for m in messages:
        print('  - ' + m)
    sys.exit(1)


def slugify(value):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', value.lower())).strip('-')[:60] or 'test'


def files_under(root):
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob('*')) if p.is_file() and p.name != '.DS_Store'} if root.is_dir() else {}


def read(path):
    try:
        return path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        return None


def brackets_balanced(text):
    """Rough: skips strings and comments, not regular expressions. Only ever compared with the original."""
    pairs, stack, i, n = {')': '(', ']': '[', '}': '{'}, [], 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith('//', i):
            i = text.find('\n', i)
            if i < 0:
                break
        elif text.startswith('/*', i):
            i = text.find('*/', i + 2)
            if i < 0:
                return False
            i += 1
        elif c in '"\'`':
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == '\\' else 1
                if c != '`' and j < n and text[j] == '\n':
                    break
            i = j
        elif c in '([{':
            stack.append(c)
        elif c in pairs:
            if not stack or stack.pop() != pairs[c]:
                return False
        i += 1
    return not stack


def liquid_balanced(text):
    body = re.sub(r'\{%-?\s*(raw|comment)\s*-?%\}.*?\{%-?\s*end\1\s*-?%\}', '', text, flags=re.S)
    return all(len(re.findall(r'\{%-?\s*' + tag + r'\b', body)) == len(re.findall(r'\{%-?\s*end' + tag + r'\b', body)) for tag in LIQUID_BLOCKS)


def well_formed(name, text):
    """True, False, or None when this kind of file has no check."""
    suffix = pathlib.PurePosixPath(name).suffix.lower()
    if suffix == '.json':
        try:
            json.loads(re.sub(r'\A\s*/\*.*?\*/', '', text, flags=re.S))
            return True
        except ValueError:
            return False
    if suffix == '.liquid':
        return liquid_balanced(text)
    if suffix in SCRIPT_TYPES:
        return brackets_balanced(text)
    return None


def diff_block(name, before, after):
    a = [] if before is None else before.splitlines(keepends=True)
    b = after.splitlines(keepends=True)
    body = []
    for line in difflib.unified_diff(a, b, 'a/' + name, 'b/' + name, n=3):
        if line.startswith(('---', '+++', '@@')):
            body.append(line if line.endswith('\n') else line + '\n')
        elif line.endswith('\n'):
            body.append(line)
        else:
            body.append(line + '\n\\ No newline at end of file\n')
    head = ['diff --git a/' + name + ' b/' + name + '\n']
    if before is None:
        head.append('new file mode 100644\n')
        body[0] = '--- /dev/null\n'
    added = sum(1 for l in body if l.startswith('+') and not l.startswith('+++'))
    removed = sum(1 for l in body if l.startswith('-') and not l.startswith('---'))
    return ''.join(head + body), added, removed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('folder')
    parser.add_argument('--flag-key', required=True)
    parser.add_argument('--slug')
    args = parser.parse_args()
    folder = pathlib.Path(args.folder)
    original, changed = files_under(folder / 'original'), files_under(folder / 'changed')
    problems, warnings = [], []
    if not changed:
        fail(['No file under ' + str(folder / 'changed') + '. Save each changed or new file there, at its path in the source.'])
    slug = args.slug
    if not slug:
        try:
            slug = slugify(json.loads((folder / 'state.json').read_text(encoding='utf-8'))['title'])
        except (OSError, ValueError, KeyError, TypeError):
            fail(['No --slug given and state.json has no title to make one from.'])
    blocks, rows, mentions = [], [], False
    for name, path in changed.items():
        after = read(path)
        if after is None:
            problems.append(name + ' is not a text file. A patch here carries text files only.')
            continue
        before = None
        if name in original:
            before = read(original[name])
            if before is None:
                problems.append('original/' + name + ' is not a text file.')
                continue
            if before == after:
                problems.append(name + ' is identical to its original. Remove it from changed/ or make the change.')
                continue
        state = well_formed(name, after)
        if state is False:
            was = well_formed(name, before) if before is not None else None
            kind = 'no longer parses as JSON' if name.lower().endswith('.json') else 'has unbalanced tags or brackets'
            if before is None:
                (problems if name.lower().endswith('.json') else warnings).append(name + ' (new) ' + kind.replace('no longer parses', 'does not parse') + '.')
            elif was:
                problems.append(name + ' ' + kind + ', and its original did not have that problem.')
        mentions = mentions or args.flag_key in after
        block, added, removed = diff_block(name, before, after)
        blocks.append(block)
        rows.append((name, 'New file' if before is None else 'Changed', added, removed))
        if before is not None and any(h in name.lower() for h in SHARED_HINTS):
            old = set(before.splitlines())
            for number, line in enumerate(after.splitlines(), 1):
                if line not in old:
                    for pattern, what in LITERALS:
                        if pattern.search(line):
                            warnings.append(name + ' line ' + str(number) + ' adds ' + what + ' to a file other pages share. Read it from the store\'s data, or scope it.')
    for name in original:
        if name not in changed:
            warnings.append('original/' + name + ' has no changed copy, so it is not in the patch.')
    if not mentions and not problems:
        problems.append('No changed file mentions the flag key "' + args.flag_key + '". The variation must be behind this test\'s flag, with the key as Noibu returned it.')
    patch = folder / ('ab-' + slug + '.patch')
    if problems:
        fail(problems, [patch, folder / 'files.md'])
    patch.write_text(''.join(blocks), encoding='utf-8')
    table = '| File | Change | Lines |\n|---|---|---|\n' + ''.join('| `' + n.replace('|', '\\|') + '` | ' + kind + ' | +' + str(a) + ' −' + str(r) + ' |\n' for n, kind, a, r in rows)
    (folder / 'files.md').write_text(table, encoding='utf-8')
    print('wrote ' + str(patch) + ' and ' + str(folder / 'files.md') + ': ' + str(len(rows)) + ' file(s), +' + str(sum(r[2] for r in rows)) + ' −' + str(sum(r[3] for r in rows)))
    print('When you show the table, say in your own words why each file changes.')
    for w in warnings:
        print('warning: ' + w)


if __name__ == '__main__':
    main()
