"""Checks which pasuk words are highlighted. Run before publishing: python check_marks.py

Fails if a highlight differs from what mark_dh gives, if nothing is highlighted, or if a
headword repeats in its pasuk and nobody has confirmed which occurrence is right.
  --fix      rewrite highlights that differ (look at the printed changes)
  --approve  record the current choice for repeated words, after checking each against Rashi
"""
import json, re, glob, io, sys
from mark_dh import mark_dh, repeated

sys.stdout.reconfigure(encoding='utf-8')
REVIEWED = 'highlight_reviewed.json'
# no matching words in this pasuk (the comment is filed under a neighbouring verse's words)
NO_MARK = {'12:2.4', '12:2.5'}
try:
    reviewed = json.load(open(REVIEWED, encoding='utf-8'))
except FileNotFoundError:
    reviewed = {}
fix, approve = '--fix' in sys.argv, '--approve' in sys.argv
words = lambda h: ' | '.join(re.findall(r'<mark>(.*?)</mark>', h)) or '(nothing)'
def before(h):  # how many words precede each highlight
    parts = h.replace('</mark>', '').split('<mark>')[:-1]
    return [len(re.sub(r'<[^>]+>', '', ''.join(parts[:k + 1])).replace('־', ' ').split()) for k in range(len(parts))]
problems = 0
for f in sorted(glob.glob('Rashi-*.html')):
    h = io.open(f, encoding='utf-8', newline='').read()
    data = json.loads(re.search(r'const DATA = (\[.*?\]);\s*\n', h, re.S).group(1))
    prev, changed = {}, False
    for x in data:
        i, old, key = x['id'], x['pasuk_html'], (x['ch'], x['v'])
        new = mark_dh(old, x['dh'], prev.get(key), i)
        if new != old:
            print(f'{f} {i} {x["dh"]}: highlights {words(old)}, expected {words(new)} at word(s) {before(new)} (now {before(old)})')
            if fix:
                at = h.index(f'"{i}"', h.index('const DATA = '))
                for asc in (False, True):
                    o, n = (json.dumps(s, ensure_ascii=asc)[1:-1] for s in (old, new))
                    p = h.find(o, at)
                    if 0 <= p < at + 2000:
                        h, changed = h[:p] + n + h[p + len(o):], True
                        break
                else:
                    sys.exit(f'could not rewrite {i}')
            else:
                problems += 1
        cur = new if fix else old
        prev[key] = cur
        if '<mark>' not in cur and i not in NO_MARK:
            print(f'{f} {i} {x["dh"]}: nothing highlighted (add to highlight_overrides.json)')
            problems += 1
        if repeated(cur, x['dh']):
            if approve:
                reviewed[i] = before(cur)
            elif reviewed.get(i) != before(cur):
                print(f'{f} {i} {x["dh"]}: repeated word, check word(s) {before(cur)} against Rashi: {x["rashi_he"][:150]}')
                problems += 1
    if changed:
        io.open(f, 'w', encoding='utf-8', newline='').write(h)
        print('rewrote', f)
if approve:
    json.dump(reviewed, open(REVIEWED, 'w', encoding='utf-8'), indent=1)
print(problems, 'problem(s)')
sys.exit(1 if problems else 0)
