#!/usr/bin/env python3
"""Build a practice test (Mivchan-<Name>.html) for a parsha whose Rashi-<Name>.html already exists.
Usage: python gen_mivchan.py miketz Miketz מקץ
Three versions of about 16 four-choice questions each, 7 points a question. A second model answers every
question without the key; questions where it disagrees or sees two right answers are dropped.
"""
import sys, re, json, time, random, subprocess, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor
from add_niqqud import call as niqqud

name, Name, heb = sys.argv[1], sys.argv[2], sys.argv[3]
strip = lambda s: re.sub(r'[֑-ׇ]', '', s)

WRITE = """אתה מחבר מבחן חזרה בחומש עם רש״י, ברמה של מבחן שבועי למבוגרים. תקבל רשימת רש״י (מזהה, פסוק, לשון רש״י) מחלק אחד של הפרשה.
כתוב בדיוק 18 שאלות אמריקאיות שמפוזרות על פני כל החלק, כל אחת על רש״י אחר, ובחר רש״י שיש בו פרט שקל לטעות בו.

תמהיל הסוגים (השדה "type"):
- "perush" (4 שאלות): מה פירוש מילה או ביטוי לפי רש״י. המסיחים: פירושים שנראים נכונים לפי הפשט.
- "prat" (6 שאלות): פרט מדויק: מתי, מי, כמה, איזה, באיזה לשון. המסיחים: פרטים קרובים מאוד.
- "lama" (5 שאלות): למה, או מה בא הכתוב ללמדנו.
- "minayin" (2 שאלות): היכן מרומז / מנין לנו. ארבע התשובות הן ציטוטים קצרים מפסוקים.
- "lo" (1 שאלה): איזה מאלו אינו לפי רש״י.

כללים:
- בדיוק 4 תשובות; הראשונה היא הנכונה. רק אחת נכונה לפי רש״י. אם רש״י מביא שני פירושים, אל תשים את השני כמסיח.
- המסיחים סבירים ומפתים, באורך דומה לנכונה. מותר "כל הנ״ל" או "לא נתפרש", ולפעמים כתשובה הלא נכונה.
- כתוב שאלות ותשובות משלך בעברית תקנית וקצרה, בלי ניקוד.
- "explain": משפט או שניים: מה אומר רש״י, ומה מפתה לטעות.

החזר JSON בלבד, בלי גדרות קוד: [{"id":"...","type":"...","q":"...","options":["נכונה","...","...","..."],"explain":"..."}]"""

SOLVE = """לפניך שאלות אמריקאיות על רש״י, עם לשון הפסוק והרש״י. לכל שאלה בחר את התשובה הנכונה לפי רש״י בלבד.
אם יש יותר מתשובה אחת נכונה, או אף אחת, או שהשאלה אינה ברורה, כתוב "ok": false.
החזר JSON בלבד, בלי גדרות קוד: [{"id":"...","pick":0,"ok":true}] כאשר pick הוא מספר התשובה (0 עד 3)."""

def ask(system, payload):
    last = None
    for a in range(3):
        try:
            # no shell: on Windows a timeout would kill only the shell and then wait forever on the orphaned model process
            p = subprocess.run([shutil.which('claude'), '-p', '--model', 'opus', '--effort', 'medium', '--tools', '', '--strict-mcp-config', '--setting-sources', '',
                                '--system-prompt', 'Follow the task in the user message exactly and output only what it asks.'],
                               input=system + '\n\n=== INPUT JSON ===\n' + json.dumps(payload, ensure_ascii=False),
                               capture_output=True, text=True, encoding='utf-8', cwd=tempfile.gettempdir(), timeout=600)
            assert p.returncode == 0, (p.stderr or p.stdout)[:200]
            return json.loads(re.search(r'\[.*\]', p.stdout, re.S).group(0))
        except Exception as ex:
            last = ex; print('retry', a, str(ex)[:200], flush=True); time.sleep(5 * (a + 1))
    raise RuntimeError(f'model call failed: {last}')

html = open(f'Rashi-{Name}.html', encoding='utf-8').read()
data = json.loads(re.search(r'const DATA = (\[.*?\]);\s*\n', html, re.S).group(1))
by_id = {x['id']: x for x in data}
order = {x['id']: i for i, x in enumerate(data)}
src = lambda x: {'id': x['id'], 'pasuk': strip(re.sub(r'</?mark>', '', x['pasuk_html'])), 'rashi': strip(x['rashi_he'])}

n = len(data)
def make(part):
    out = ask(WRITE, [src(x) for x in part])
    print('written', len(out), flush=True)
    out = [o for o in out if o['id'] in by_id and len(o['options']) == 4 and len(set(o['options'])) == 4]
    blind = []
    for i, o in enumerate(out):
        perm = random.sample(range(4), 4)
        o['right'] = perm.index(0)
        blind.append({**src(by_id[o['id']]), 'id': str(i), 'q': o['q'], 'options': [o['options'][j] for j in perm]})
    ans = {a['id']: a for a in ask(SOLVE, blind)}
    good = [o for i, o in enumerate(out) if ans.get(str(i), {}).get('ok') and ans[str(i)]['pick'] == o['right']]
    print(f'part: wrote {len(out)}, kept {len(good)}', flush=True)
    return good

with ThreadPoolExecutor(3) as pool:
    qs = [o for part in pool.map(make, [data[i * n // 3:(i + 1) * n // 3] for i in range(3)]) for o in part]
qs = sorted(qs, key=lambda o: order[o['id']])

texts = [t for o in qs for t in [o['q']] + o['options']]
vowelled = [v for i in range(0, len(texts), 15) for v in niqqud(None, texts[i:i + 15])]
nik = dict(zip(texts, vowelled))

out = []
for i, o in enumerate(qs):
    x = by_id[o['id']]
    out.append({'id': o['id'], 'test': i % 3, 'type': o['type'], 'pasuk_html': x['pasuk_html'], 'rashi_he': x['rashi_he'],
                'explain': o['explain'], 'points': [{'q': nik[o['q']], 'options': [nik[t] for t in o['options']]}]})

page = open('mivchan_template.html', encoding='utf-8').read()
version = re.search(r"APP_VERSION='([^']+)'", html).group(1)
page = (page.replace('__DATA__', json.dumps(out, ensure_ascii=False).replace('</', '<\\/'))
            .replace('__HEB__', heb).replace('__NAME__', Name).replace('__VERSION__', version))
open(f'Mivchan-{Name}.html', 'w', encoding='utf-8', newline='\n').write(page)
print('questions', len(out), 'per test', [sum(q['test'] == t for q in out) for t in range(3)])
