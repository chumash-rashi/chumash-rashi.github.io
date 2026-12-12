"""Run before publishing: python check_vowels.py
Lists quoted words in questions/answers whose vowels differ from the pasuk. Some hits are fine (e.g. pausal forms).
It does not check unquoted words or words that are not in the pasuk."""
import json, re, glob, sys, unicodedata
sys.stdout.reconfigure(encoding='utf-8')
letters = lambda s: re.sub(r'[^א-ת]', '', s)
def vowels(w):  # per letter: set of vowel points only (no dagesh, taamim, meteg)
    out = []
    for c in w:
        if 'א' <= c <= 'ת': out.append(set())
        elif out and ('ְ' <= c <= 'ֻ' or c == 'ׇ'): out[-1].add(c)
    return out
def split(s): return [w for w in re.split(r'[\s־]+', re.sub(r'<[^>]+>', '', s)) if letters(w)]
total = 0
for f in sorted(glob.glob('Rashi-*.html') + glob.glob('Mivchan-*.html')):
    data = json.loads(re.search(r'const DATA = (\[.*?\]);\s*\n', open(f, encoding='utf-8').read(), re.S).group(1))
    hits = []
    for x in data:
        pw = split(x['pasuk_html'])
        mark = split(' '.join(re.findall(r'<mark>(.*?)</mark>', x['pasuk_html'])))
        for j, p in enumerate(x['points']):
            for where, s in [('q', p['q'])] + [(f'opt{i}', o) for i, o in enumerate(p['options'])]:
                # only words the text quotes: inside quote marks
                for quoted in re.findall(r'(?:^|[\s(])[\'"׳״‘“]([^\'"׳״’”]{2,60})[\'"׳״’”](?=$|[\s?.,:)\-—])', s):
                    for w in split(quoted):
                        same = [v for v in pw if letters(v) == letters(w)]
                        # differ on any letter (ignoring last letter, where pause forms vary) where both have a vowel
                        if same and all(any(a and b and a != b for a, b in list(zip(vowels(w), vowels(v)))[:-1]) for v in same):
                            hits.append((x['id'], j, where, w, same[0], letters(w) in map(letters, mark)))
    total += len(hits)
    print(f, len(hits))
    for h in hits: print('  ', h)
print('total', total)

# letters carrying more than one vowel (garbled words)
stacked = 0
for f in sorted(glob.glob('Rashi-*.html') + glob.glob('Mivchan-*.html')):
    data = json.loads(re.search(r'const DATA = (\[.*?\]);\s*\n', open(f, encoding='utf-8').read(), re.S).group(1))
    for x in data:
        for p in x['points']:
            for w in ' '.join([p['q'], *p['options']]).split():
                if re.search('[א-ת][\u05bc\u05c1\u05c2]*[\u05b0-\u05bb\u05c7][\u05bc\u05c1\u05c2]*[\u05b0-\u05bb\u05c7]', w) and 'ירושל' not in re.sub('[^א-ת]', '', w):
                    stacked += 1; print(f, x['id'], 'stacked vowels:', w)
print('stacked', stacked)
