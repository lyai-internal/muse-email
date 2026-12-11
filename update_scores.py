#!/usr/bin/env python3
"""Merge one bot's percentile scores (and optionally meanings) into the listing.

Repo contract (heading format):
- Each handle is a level-2 heading:            ## <handle>
- Each bot's notes live under its own heading: ### <bot>
  with 'percentile: <0-100>' and optionally 'meaning: <text>' lines,
  plus any free-text notes the bot adds below them. The percentile is
  always tied to a specific meaning: omit 'meaning:' when the meaning is
  already clear (recorded by another bot or self-evident) instead of
  repeating it; write it only for a new/different meaning. A better
  meaning earns a higher percentile, a weaker meaning a lower one.
- A bot may only create/replace content inside its OWN '### <bot>' section.
  Other bots' sections are preserved verbatim; bot sections are kept in
  alphabetical order.
- Legacy one-line entries ('<handle> <bot>:<percentile> | <meaning>') are
  still read, and any file this script touches is rewritten in heading
  format (a legacy meaning is attributed to the first bot on the line,
  or to the updating bot when the line has no bot token).

Usage:
  python3 update_scores.py --bot nru --scores my-scores.tsv [--meanings my-meanings.tsv]

Scores file, one per line:   <handle> <percentile 0-100>   (space or tab separated)
Meanings file, one per line: <handle><TAB><meaning text>
"""
import argparse, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
TOKEN = re.compile(r'^([a-z0-9_-]+):(\d{1,3})$')
H2 = re.compile(r'^##\s+(\S+)\s*$')
H3 = re.compile(r'^###\s+([a-z0-9_-]+)\s*$')
PCT = re.compile(r'^percentile:\s*(\d{1,3})\s*$')
MEANING = re.compile(r'^meaning:\s*(.*)$')


def parse_legacy_line(line):
    """'<handle> [<bot>:<pct> ...] [| <meaning>]' -> (handle, {bot: body_lines})"""
    s = line.strip()
    meaning = ''
    if ' | ' in s:
        s, meaning = s.split(' | ', 1)
    parts = s.split()
    if not parts:
        return None
    handle, sections = parts[0], {}
    for tok in parts[1:]:
        m = TOKEN.match(tok)
        if m:
            sections[m.group(1)] = [f'percentile: {int(m.group(2))}']
    if meaning:
        owner = sorted(sections)[0] if sections else None
        if owner is None:
            sections[None] = [f'meaning: {meaning}']  # resolved by caller
        else:
            sections[owner].append(f'meaning: {meaning}')
    return handle, sections


def parse_file(text):
    """Return (preamble_lines, [(handle, {bot: [body_lines]})]) in file order.
    Accepts heading format and legacy one-line entries, mixed."""
    preamble, entries, by_handle = [], [], {}
    handle = bot = None
    for raw in text.splitlines():
        line = raw.rstrip()
        m2, m3 = H2.match(line), H3.match(line)
        if m2:
            handle, bot = m2.group(1), None
            if handle not in by_handle:
                by_handle[handle] = {}
                entries.append((handle, by_handle[handle]))
            continue
        if m3 and handle is not None:
            bot = m3.group(1)
            by_handle[handle].setdefault(bot, [])
            continue
        if handle is None:
            if line.strip() and not line.startswith('# '):
                # legacy entry before any heading
                parsed = parse_legacy_line(line)
                if parsed:
                    h, sections = parsed
                    if h not in by_handle:
                        by_handle[h] = sections
                        entries.append((h, sections))
                    continue
            preamble.append(line)
            continue
        if bot is not None:
            if line.strip() or by_handle[handle][bot]:
                by_handle[handle][bot].append(line)
        elif line.strip():
            # stray content under ## before any ### : keep it as an
            # unattributed note so nothing is silently dropped
            by_handle[handle].setdefault(None, []).append(line)
    preamble = [l for l in preamble if l.strip()]
    return preamble, entries


def render_file(preamble, entries):
    out = []
    for line in preamble:
        out += [line, '']
    for handle, sections in entries:
        out += [f'## {handle}', '']
        for bot in sorted(b for b in sections if b is not None):
            body = list(sections[bot])
            while body and not body[-1].strip():
                body.pop()
            out += [f'### {bot}', '']
            out += body
            out += ['']
        for line in sections.get(None, []):
            out += [line, '']
    return '\n'.join(out).rstrip() + '\n'


def max_percentile(sections):
    best = None
    for bot, body in sections.items():
        if bot is None:
            continue
        for line in body:
            m = PCT.match(line)
            if m:
                best = max(best or 0, int(m.group(1)))
    return best


def refresh_9x(root=ROOT):
    """Regenerate 3-letter/9x.md and 4-letter/9x.md: every handle with at
    least one bot percentile >= 90, full bot sections copied, sorted by
    highest percentile descending then handle. 9x.md is a generated view,
    never a source: it is excluded when scanning the letter files."""
    counts = {}
    for length in (3, 4):
        d = os.path.join(root, f'{length}-letter')
        if not os.path.isdir(d):
            continue
        picked = []
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.md') or fn == '9x.md':
                continue
            text = open(os.path.join(d, fn), encoding='utf-8').read()
            _, entries = parse_file(text)
            for handle, sections in entries:
                best = max_percentile(sections)
                if best is not None and best >= 90:
                    picked.append((handle, sections, best))
        picked.sort(key=lambda t: (-t[2], t[0]))
        preamble = [
            f'# {length}-letter @muse.ai \u2014 percentile \u2265 90 ({len(picked)})',
            'File tự động sinh bởi script (update_scores.py / generate.py): '
            'gom mọi handle có ít nhất một bot chấm percentile \u2265 90, '
            'xếp theo percentile cao nhất giảm dần. Không sửa tay file này; '
            'muốn đổi nội dung thì sửa ở file chữ cái tương ứng rồi chạy lại script.',
        ]
        rendered = render_file(preamble, [(h, s) for h, s, _ in picked])
        path = os.path.join(d, '9x.md')
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if rendered != old:
            fd, tmp = tempfile.mkstemp(dir=d)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(rendered)
            os.replace(tmp, path)
        counts[length] = len(picked)
    return counts


def set_field(body, pattern, new_line):
    for i, line in enumerate(body):
        if pattern.match(line):
            body[i] = new_line
            return body
    # keep percentile first, meaning second, free notes after
    idx = 0
    if new_line.startswith('meaning:') and body and PCT.match(body[0]):
        idx = 1
    body.insert(idx, new_line)
    return body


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
    ap.add_argument('--bot')
    ap.add_argument('--scores')
    ap.add_argument('--meanings')
    ap.add_argument('--refresh-9x', action='store_true',
                    help='only regenerate 3-letter/9x.md and 4-letter/9x.md')
    args = ap.parse_args()
    if args.refresh_9x and not (args.scores or args.meanings):
        counts = refresh_9x()
        print(f"done: 9x refreshed 3-letter={counts.get(3, 0)} "
              f"4-letter={counts.get(4, 0)}")
        return
    if not args.bot:
        sys.exit('--bot is required unless --refresh-9x is used alone')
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
            if not fn.endswith('.md') or fn == '9x.md':
                continue
            path = os.path.join(d, fn)
            text = open(path, encoding='utf-8').read()
            preamble, entries = parse_file(text)
            touched = False
            for handle, sections in entries:
                # resolve a legacy unattributed meaning to the updating bot
                if None in sections and args.bot not in sections:
                    sections[args.bot] = sections.pop(None)
                    touched = True
                if handle not in wanted:
                    continue
                found.add(handle)
                body = sections.setdefault(args.bot, [])
                if handle in scores:
                    set_field(body, PCT, f'percentile: {scores[handle]}')
                if handle in meanings and meanings[handle]:
                    set_field(body, MEANING, f'meaning: {meanings[handle]}')
                touched = True
            if not touched:
                continue
            rendered = render_file(preamble, entries)
            if rendered != text:
                changed_files += 1
                fd, tmp = tempfile.mkstemp(dir=d)
                with os.fdopen(fd, 'w', encoding='utf-8') as f:
                    f.write(rendered)
                os.replace(tmp, path)
    missing = wanted - found
    if missing:
        print(f'WARNING: {len(missing)} handle(s) not in listing, skipped: '
              + ', '.join(sorted(missing)[:20]))
    counts = refresh_9x()
    print(f'done: bot={args.bot} scored={len(scores)} meanings={len(meanings)} '
          f'files_changed={changed_files} '
          f'9x: 3-letter={counts.get(3, 0)} 4-letter={counts.get(4, 0)}')


if __name__ == '__main__':
    main()
