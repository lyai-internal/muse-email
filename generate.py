#!/usr/bin/env python3
"""Refresh the listing from the handle DB (run on Nru's VM).

Compatibility contract: scores ('<bot>:<percentile>') and meanings ('| ...')
already present in the listing are PRESERVED for handles that are still
available; only the set of handles changes. Never run a naive rewrite.
"""
import sqlite3, os, collections, re

ROOT = os.path.dirname(os.path.abspath(__file__))
TOKEN = re.compile(r'^([a-z0-9_-]+):(\d{1,3})$')

def parse_line(line):
    s = line.rstrip('\n')
    if not s.strip() or s.startswith('#'):
        return None
    meaning = ''
    if ' | ' in s:
        s, meaning = s.split(' | ', 1)
    parts = s.split()
    handle, scores = parts[0], {}
    for tok in parts[1:]:
        m = TOKEN.match(tok)
        if m:
            scores[m.group(1)] = int(m.group(2))
    return handle, scores, meaning

def render(handle, scores, meaning):
    out = handle
    if scores:
        out += ' ' + ' '.join(f'{b}:{scores[b]}' for b in sorted(scores))
    if meaning:
        out += ' | ' + meaning
    return out

existing = {}
for length in (3, 4):
    d = os.path.join(ROOT, f'{length}-letter')
    if os.path.isdir(d):
        for fn in os.listdir(d):
            if fn.endswith('.md'):
                for line in open(os.path.join(d, fn), encoding='utf-8'):
                    p = parse_line(line)
                    if p:
                        existing[p[0]] = (p[1], p[2])

db = sqlite3.connect(os.path.expanduser('~/workspace/muse-handles/handles.db'))
rows = db.execute("SELECT handle FROM checks WHERE id IN (SELECT MAX(id) FROM checks GROUP BY handle) AND result='available'").fetchall()
by = collections.defaultdict(list)
for (h,) in rows:
    if len(h) in (3, 4):
        by[(len(h), h[0])].append(h)
for length in (3, 4):
    d = os.path.join(ROOT, f'{length}-letter')
    os.makedirs(d, exist_ok=True)
    for letter in 'abcdefghijklmnopqrstuvwxyz':
        hs = sorted(by.get((length, letter), []))
        if not hs:
            continue
        with open(os.path.join(d, f'{letter}.md'), 'w', encoding='utf-8') as f:
            f.write(f"# {length}-letter @muse.ai \u2014 {letter.upper()} ({len(hs)})\n\n")
            for h in hs:
                sc, meaning = existing.get(h, ({}, ''))
                f.write(render(h, sc, meaning) + '\n')
print('done')
