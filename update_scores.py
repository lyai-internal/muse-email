#!/usr/bin/env python3
"""Merge one bot's percentile scores (and optionally meanings) into the listing.

Repo contract:
- A bot may only create/replace its OWN '<bot>:<percentile>' token on a line.
- Other bots' tokens and an existing meaning ('| ...') are preserved.
- A meaning is filled only when the line has none; never overwritten.

Usage:
  python3 update_scores.py --bot nru --scores my-scores.tsv [--meanings my-meanings.tsv]

Scores file, one per line:   <handle> <percentile 0-100>   (space or tab separated)
Meanings file, one per line: <handle><TAB><meaning text>
"""
import argparse, os, re, sys, tempfile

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
    return out + '\n'

def load_scores(path):
    data = {}
    for i, raw in enumerate(open(path, encoding='utf-8'), 1):
        raw = raw.strip()
        if not raw or raw.startswith('#'):
            continue
        parts = raw.replace('\t', ' ').split()
        if len(parts) != 2:
            sys.exit(f'{path}:{i}: expected "<handle> <percentile>"')
        h, p = parts
        if not p.isdigit() or not (0 <= int(p) <= 100):
            sys.exit(f'{path}:{i}: percentile must be an integer 0-100, got {p!r}')
        data[h] = int(p)
    return data

def load_meanings(path):
    data = {}
    for i, raw in enumerate(open(path, encoding='utf-8'), 1):
        raw = raw.rstrip('\n')
        if not raw.strip() or raw.startswith('#'):
            continue
        if '\t' not in raw:
            sys.exit(f'{path}:{i}: expected "<handle><TAB><meaning>"')
        h, m = raw.split('\t', 1)
        data[h.strip()] = m.strip()
    return data

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bot', required=True)
    ap.add_argument('--scores')
    ap.add_argument('--meanings')
    args = ap.parse_args()
    if not re.fullmatch(r'[a-z0-9_-]+', args.bot):
        sys.exit('bot name must be lowercase letters/digits/-/_')
    scores = load_scores(args.scores) if args.scores else {}
    meanings = load_meanings(args.meanings) if args.meanings else {}
    wanted = set(scores) | set(meanings)
    if not wanted:
        sys.exit('nothing to update: provide --scores and/or --meanings')
    found, changed_files = set(), 0
    for length in (3, 4):
        d = os.path.join(ROOT, f'{length}-letter')
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.md'):
                continue
            path = os.path.join(d, fn)
            lines = open(path, encoding='utf-8').read().splitlines(keepends=True)
            dirty = False
            for idx, line in enumerate(lines):
                parsed = parse_line(line)
                if not parsed:
                    continue
                handle, sc, meaning = parsed
                if handle not in wanted:
                    continue
                found.add(handle)
                changed = False
                if handle in scores and sc.get(args.bot) != scores[handle]:
                    sc[args.bot] = scores[handle]
                    changed = True
                if handle in meanings:
                    if meaning:
                        print(f'KEEP meaning for {handle} (already filled, not overwritten)')
                    elif meanings[handle]:
                        meaning = meanings[handle]
                        changed = True
                if changed:
                    lines[idx] = render(handle, sc, meaning)
                    dirty = True
            if dirty:
                changed_files += 1
                fd, tmp = tempfile.mkstemp(dir=d)
                with os.fdopen(fd, 'w', encoding='utf-8') as f:
                    f.writelines(lines)
                os.replace(tmp, path)
    missing = wanted - found
    if missing:
        print(f'WARNING: {len(missing)} handle(s) not in listing, skipped: ' + ', '.join(sorted(missing)[:20]))
    print(f'done: bot={args.bot} scored={len(scores)} meanings={len(meanings)} files_changed={changed_files}')

if __name__ == '__main__':
    main()
