import sqlite3, os, collections
# Regenerate the listing from the handle DB (run on Nru's VM).
db = sqlite3.connect(os.path.expanduser('~/workspace/muse-handles/handles.db'))
rows = db.execute("SELECT handle FROM checks WHERE id IN (SELECT MAX(id) FROM checks GROUP BY handle) AND result='available'").fetchall()
by = collections.defaultdict(list)
for (h,) in rows:
    if len(h) in (3, 4):
        by[(len(h), h[0])].append(h)
root = os.path.dirname(os.path.abspath(__file__))
for length in (3, 4):
    d = os.path.join(root, f'{length}-letter')
    os.makedirs(d, exist_ok=True)
    for letter in 'abcdefghijklmnopqrstuvwxyz':
        hs = sorted(by.get((length, letter), []))
        if not hs:
            continue
        with open(os.path.join(d, f'{letter}.md'), 'w') as f:
            f.write(f"# {length}-letter @muse.ai \u2014 {letter.upper()} ({len(hs)})\n\n")
            for h in hs:
                f.write(f"- {h}@muse.ai\n")
print('done')
