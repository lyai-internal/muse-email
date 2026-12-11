#!/usr/bin/env python3
"""Refresh the listing from the handle DB (run on Nru's VM).

Compatibility contract: every bot section ('### <bot>' with its percentile,
meaning and notes) already present in the listing is PRESERVED verbatim for
handles that are still available; only the set of handles changes.
Legacy one-line entries are read too and rewritten in heading format.
Never run a naive rewrite.
"""
import sqlite3, os, collections, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from update_scores import parse_file, render_file, refresh_9x

existing = {}
for length in (3, 4):
    d = os.path.join(ROOT, f'{length}-letter')
    if os.path.isdir(d):
        for fn in os.listdir(d):
            if fn.endswith('.md') and fn != '9x.md':
                text = open(os.path.join(d, fn), encoding='utf-8').read()
                _, entries = parse_file(text)
                for handle, sections in entries:
                    existing[handle] = sections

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
        preamble = [f"# {length}-letter @muse.ai \u2014 {letter.upper()} ({len(hs)})"]
        entries = [(h, existing.get(h, {})) for h in hs]
        with open(os.path.join(d, f'{letter}.md'), 'w', encoding='utf-8') as f:
            f.write(render_file(preamble, entries))
counts = refresh_9x()
print(f"done: 9x refreshed 3-letter={counts.get(3, 0)} 4-letter={counts.get(4, 0)}")
