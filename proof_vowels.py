"""Proofread the vowels of every question and choice in context (e.g. אֵל vs אֶל). Usage: python proof_vowels.py Miketz ..."""
import sys, json
from concurrent.futures import ThreadPoolExecutor
from rewrite_brief import ask, strip, plain, block
sys.stdout.reconfigure(encoding="utf-8")

PROMPT = """אתה מגיה ניקוד. לפניך שאלות ותשובות מנוקדות על רש״י, עם לשון הרש״י. בדוק כל מילה לפי משמעותה בהקשר, ומצא טעויות ניקוד, למשל אֶל (מילת יחס) במקום אֵל (אלוקים), סמיכות, בניין שגוי. אל תשנה אותיות, מילים או פיסוק, ואל תדווח על הבדלי כתיב.
החזר JSON בלבד, רק את המחרוזות שיש בהן טעות: [{"n":0,"fixed":"המחרוזת המלאה המתוקנת"}]. אם אין: []"""

for name in sys.argv[1:]:
    page = f'Rashi-{name}.html'
    html = open(page, encoding='utf-8', newline='').read()
    data, a, b = block(html, 'DATA', '[')
    items = [(plain(x['rashi_he']), p) for x in data for p in x['points']]
    def run(i):
        chunk = items[i:i + 15]
        payload, texts = [], []
        for rashi, p in chunk:
            row = {'rashi': rashi, 'strings': []}
            for s in [p['q']] + p['options']:
                row['strings'].append({'n': len(texts), 's': s}); texts.append(s)
            payload.append(row)
        out = ask(PROMPT, payload, 'opus', 'low')
        # accept only changes to vowels
        return {texts[o['n']]: o['fixed'] for o in out if 0 <= o.get('n', -1) < len(texts) and strip(o['fixed']) == strip(texts[o['n']])}
    fixes = {}
    with ThreadPoolExecutor(8) as pool:
        for r in pool.map(run, range(0, len(items), 15)):
            fixes.update(r)
    for _, p in items:
        p['q'], p['options'] = fixes.get(p['q'], p['q']), [fixes.get(o, o) for o in p['options']]
    html = html[:a] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + html[b:]
    open(page, 'w', encoding='utf-8', newline='').write(html)
    print(f'{name}: {len(fixes)} strings re-vowelled')
    for k, v in fixes.items():
        print('  ', k, '->', v)
