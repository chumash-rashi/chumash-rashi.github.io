"""Give words quoted from the pasuk the pasuk's own vowels. Usage: python quote_vowels.py Miketz ..."""
import json, re, sys
letters = lambda s: re.sub(r'[^א-ת]', '', s)
clean = lambda w: re.sub(r'[^א-תְ-ׇֻּׁׂ]|[ֽ־ֿ׀׃-׆]', '', w)
QUOTED = re.compile(r'((?:^|[\s(])[\'"׳״‘“])([^\'"׳״’”]{2,60})(?=[\'"׳״’”](?:$|[\s?.,:)\-—]))')
for name in sys.argv[1:]:
    page = f'Rashi-{name}.html'
    html = open(page, encoding='utf-8', newline='').read()
    a = html.find('[', html.find('const DATA'))
    data, b = json.JSONDecoder().raw_decode(html, a)
    n = 0
    for x in data:
        pw = {}
        for w in re.split(r'[\s־]+', re.sub(r'<[^>]+>|&\w+;', ' ', x['pasuk_html'])):
            pw.setdefault(letters(w), clean(w))
        def fix(s):
            def sub(m):
                global n
                parts = re.split(r'([\s־]+)', m.group(2))
                for i, w in enumerate(parts):
                    v = pw.get(letters(w))
                    if v and re.search('[ְ-ֻ]', v):
                        new = v + re.search(r'[.…,?!:]*$', w).group(0)
                        n += new != w
                        parts[i] = new
                return m.group(1) + ''.join(parts)
            return QUOTED.sub(sub, s)
        for p in x['points']:
            p['q'], p['options'] = fix(p['q']), [fix(o) for o in p['options']]
    html = html[:a] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + html[b:]
    open(page, 'w', encoding='utf-8', newline='').write(html)
    print(name, n, 'quoted words revowelled')
