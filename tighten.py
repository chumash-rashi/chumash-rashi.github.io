"""Second, stricter pass: replace any wrong answer that could be argued for. Usage: python tighten.py Miketz ..."""
import sys, json, os
from concurrent.futures import ThreadPoolExecutor
sys.argv, names = sys.argv[:1], sys.argv[1:]
from rewrite_brief import ask, strip, plain, block, niqqud_all
PROMPT = """לפניך שאלות על רש״י. התשובה הראשונה נכונה. בדוק כל אחת משתי התשובות השגויות בחומרה: האם תלמיד יכול לטעון שגם היא נכונה? למשל: מתאימה לפשט הפסוק (כגון "מרעה" כפירוש "אחו"), קרובה במשמעות לנכונה, תוצאה או חלק ממנה, נכונה לפי פירוש אחר, או נשמעת כמעט כמוה (כגון "בריאות" מול "שובע" כסמל של פרות יפות). אם כן, החלף אותה בתשובה שגויה בעליל, מאותו סוג אבל רחוקה לגמרי במשמעות, במילה אחת או שתיים. שלוש התשובות רחוקות זו מזו במשמעות, לא רק מהנכונה אלא גם זו מזו: לא מילים קרובות (כגון ״גלות״ מול ״שעבוד״, ״נשכח״ מול ״נגנז״), לא אותה מילה פותחת בכולן (כגון ״תחילת ה...״), ובמספרים – מספרים רחוקים מאוד. אל תשנה את השאלה ואת התשובה הנכונה. אל תחזיר שאלות שאין בהן מה לתקן.
החזר JSON בלבד: [{"qid":"...","wrong":["...","..."],"en":["...","..."]}] (שתי התשובות השגויות, גם אם רק אחת הוחלפה, בעברית בלי ניקוד, ותרגומן לאנגלית). אם אין מה לתקן: []"""
for name in names:
    page, work = f'Rashi-{name}.html', f'_sef/brief_{name}'
    html = open(page, encoding='utf-8', newline='').read()
    data = block(html, 'DATA', '[')[0]
    P = {f"{x['id']}#{j}": (x, p) for x in data for j, p in enumerate(x['points'])}
    keys = list(P)
    def run(i):
        path = f'{work}/t{i:03}.json'
        if os.path.exists(path): return json.load(open(path, encoding='utf-8'))
        out = ask(PROMPT, [{'qid': k, 'pasuk': plain(P[k][0]['pasuk_html']), 'rashi': plain(P[k][0]['rashi_he']),
                            'q': strip(P[k][1]['q']), 'options': [strip(o) for o in P[k][1]['options']]} for k in keys[i:i + 25]])
        out = [o for o in out if o.get('qid') in keys[i:i + 25] and len(o.get('wrong', [])) == 2 and len(o.get('en', [])) == 2
               and all(0 < len(w.split()) <= 3 for w in o['wrong']) and strip(P[o['qid']][1]['options'][0]) not in o['wrong'] and o['wrong'][0] != o['wrong'][1]]
        json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
        return out
    with ThreadPoolExecutor(8) as pool:
        fixes = [o for r in pool.map(run, range(0, len(keys), 25)) for o in r]
    nik = niqqud_all(sorted({strip(w) for o in fixes for w in o['wrong']}), f'{work}/niqqud.json')
    for o in fixes:
        x, p = P[o['qid']]
        # unchanged wrong answers keep their vowels
        old = {strip(t): t for t in p['options'][1:]}
        p['options'][1:] = [old.get(strip(w)) or nik[strip(w)] for w in o['wrong']]
    dump = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
    _, a, b = block(html, 'DATA', '[')
    html = html[:a] + dump(data) + html[b:]
    EN, a, b = block(html, 'EN', '{')
    for o in fixes:
        i, j = o['qid'].rsplit('#', 1)
        if i in EN and int(j) < len(EN[i].get('p', [])):
            EN[i]['p'][int(j)]['o'][1:] = o['en']
    html = html[:a] + dump(EN) + html[b:]
    open(page, 'w', encoding='utf-8', newline='').write(html)
    print(f'{name}: tightened {len(fixes)} of {len(keys)}', flush=True)
