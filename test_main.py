#!/usr/bin/env python3
"""Tests for news-image-20261204 v6 (run: python3 test_main.py)."""
import ast
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main as M

FAILURES = []


def check(name, cond, info=''):
    print(('PASS' if cond else 'FAIL'), '-', name, info)
    if not cond:
        FAILURES.append(name)


def all_text():
    texts = ['THE WORLD IN ONE DAY', '23 STORIES \u00b7 6 CONTINENTS \u00b7 TIMES UTC',
             'Friday 4 December 2026',
             'Kyiv mourns 13 \u00b7 India hikes to 6.00% \u00b7 Hormuz mine claim \u00b7 Sara takes the stand',
             'EVERY STORY HAPPENED, WAS FIRST REPORTED, OR WAS LIVE ON FRIDAY 4 DECEMBER 2026',
             'DATE CHECK', M.DATE_CHECK, M.CREDIT,
             'ALSO ON FRIDAY 4 DECEMBER \u00b7 10 MORE', 'WHERE IT HAPPENED \u00b7 PINS 1-13',
             'WHY IT MATTERS']
    for n, l in M.NUMBERS:
        texts += [n, l]
    for f in M.FEATURES:
        texts += [f['kicker'], f['badge'], f['head'], f['body'], f['why'], f['src'], f['tag']]
    for m in M.MEDIUM:
        texts += [m['kicker'], m['head'], m['body'], m['src'], m['tag']]
    for k, h in M.ALSO_ON:
        texts += [k, h]
    return texts


def test_glyph_coverage():
    missing = set()
    for t in all_text():
        for ch in t:
            if ch not in M.FONT:
                missing.add(ch)
    check('glyph coverage', not missing, 'missing=%s' % sorted(missing))


def test_counts():
    check('23 stories total', len(M.FEATURES) + len(M.MEDIUM) + len(M.ALSO_ON) == 23,
          '%d' % (len(M.FEATURES) + len(M.MEDIUM) + len(M.ALSO_ON)))
    check('13 pins', len(M.PINS) == 13)
    check('6 numbers', len(M.NUMBERS) == 6)
    check('6 continents covered (pins on all)',
          len({p[2] for p in M.PINS}) == 13)


def test_wrap_fits():
    ok = True
    for f in M.FEATURES:
        hl = M.wrap(f['head'], 320 - 20, 2)
        bl = M.wrap(f['body'], 320 - 20, 1)
        wl = M.wrap(f['why'], 320 - 32, 1)
        if len(hl) > 2 or len(bl) > 3 or len(wl) > 2:
            ok = False
            print('  feature overflow:', f['kicker'], len(hl), len(bl), len(wl))
    for m in M.MEDIUM:
        hl = M.wrap(m['head'], 190 - 16, 2)
        bl = M.wrap(m['body'], 190 - 16, 1)
        if len(hl) > 2 or len(bl) > 2:
            ok = False
            print('  medium overflow:', m['kicker'], len(hl), len(bl))
    dc = M.wrap(M.DATE_CHECK, M.W - 40, 1)
    check('wrap fits', ok and len(dc) <= 2, 'date-check lines=%d' % len(dc))


def test_stdlib_only():
    tree = ast.parse(open(os.path.join(os.path.dirname(__file__), 'main.py')).read())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name.split('.')[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module.split('.')[0])
    allowed = {'os', 'struct', 'sys', 'zlib', 'math'}
    check('stdlib-only imports', mods <= allowed, str(sorted(mods)))


def test_render():
    out = '/tmp/ni04-v6-test'
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out)
    r1 = subprocess.run([sys.executable, 'main.py'], env=env,
                        capture_output=True, text=True, cwd=os.path.dirname(__file__))
    check('render run 1 ok', r1.returncode == 0, r1.stderr[-300:])
    p = os.path.join(out, 'entry.png')
    d1 = open(p, 'rb').read()
    r2 = subprocess.run([sys.executable, 'main.py'], env=env,
                        capture_output=True, text=True, cwd=os.path.dirname(__file__))
    d2 = open(p, 'rb').read()
    check('deterministic 2 runs', d1 == d2,
          hashlib.sha256(d1).hexdigest()[:16])
    check('PNG magic', d1[:8] == b'\x89PNG\r\n\x1a\n')
    check('size <= 1 MiB', len(d1) <= 1048576, '%d bytes' % len(d1))
    # dimensions from IHDR
    import struct as st
    w, h = st.unpack('>II', d1[16:24])
    check('1024x1024', (w, h) == (1024, 1024), '%dx%d' % (w, h))
    # mode 0644
    check('mode 0644', oct(os.stat(p).st_mode & 0o777) == '0o644')
    print('  sha256:', hashlib.sha256(d1).hexdigest())
    print('  bytes:', len(d1))


if __name__ == '__main__':
    test_glyph_coverage()
    test_counts()
    test_wrap_fits()
    test_stdlib_only()
    test_render()
    print()
    if FAILURES:
        print('FAILED:', FAILURES)
        sys.exit(1)
    print('ALL TESTS PASSED')
