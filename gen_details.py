#!/usr/bin/env python3
"""Add a question on every testable detail of every Rashi to an existing Rashi-<Name>.html.
Existing questions stay where they are (saved progress is keyed by position); new ones are appended.
Usage: python gen_details.py Miketz     (results are cached in _sef/details_<Name>/, so it can be rerun)
"""
import sys, os, re, json, time, random, shutil, tempfile, subprocess
from concurrent.futures import ThreadPoolExecutor
from rewrite_brief import niqqud_all

WRITE = """אתה מכין תלמיד מבוגר למבחן על חומש עם רש״י, שבו יכולים לשאול על כל פרט בכל רש״י. לכל רש״י ברשימה תקבל את הפסוק, לשון רש״י, והשאלות שכבר קיימות (existing).
המטרה: אחרי שהתלמיד יענה על כל השאלות (הקיימות והחדשות) לא יהיה בדברי הרש״י שום דבר שלא נשאל עליו.
עבור על לשון רש״י משפט אחר משפט, ולכל פרט שעדיין לא נשאל כתוב שאלה:
- המילה המדויקת שבה רש״י מפרש או מתרגם (כולל תרגום אונקלוס)
- כל מי, מתי, כמה, איפה, איזה; שמות; מספרים
- כל פירוש נוסף (דבר אחר), ומה ההבדל ביניהם, ומי אמר אותו
- למה, ומה הקושי או המילה המיותרת בפסוק שהביאו את רש״י לפרש
- הפסוק או המקור שממנו רש״י מביא ראיה, ואת מה הוא מוכיח
- כל משל, דוגמה, ברשימה: כל איבר ברשימה (למשל שמות ומשמעותם)
כללים:
- לכל שאלה בדיוק 3 תשובות, הראשונה היא הנכונה. רק אחת נכונה לפי רש״י. המסיחים מאותו סוג אבל שונים לגמרי ושגויים בלי ויכוח (לא פשט הפסוק, לא פרט קרוב, לא מילה נרדפת). שלוש התשובות רחוקות זו מזו במשמעות, לא רק מהנכונה אלא גם זו מזו: לא מילים קרובות (כגון ״גלות״ מול ״שעבוד״, ״נשכח״ מול ״נגנז״), לא אותה מילה פותחת בכולן (כגון ״תחילת ה...״), ובמספרים – מספרים רחוקים מאוד.
- כל תשובה מילה אחת או שתיים (שלוש לכל היותר) והשאלה קצרה.
- כשיש כמה פירושים או כמה פרטים, שאל גם כמה הם.
- הנכונה לא מוסיפה ולא משנה דבר על דברי רש״י. השתמש במילים של רש״י כשאפשר.
- השאלה עומדת בפני עצמה ואינה מגלה את התשובה של שאלה אחרת. בלי לשאול פעמיים אותו דבר.
- עברית תקנית וקצרה, בלי ניקוד.
- מסיח לא יצטט קטע אחר מאותו פסוק או מקור של התשובה הנכונה, ולא יאמר אותו דבר במילים אחרות.
- כשהתורה עצמה אומרת את התשובה בפסוק אחר ורש״י רק מפנה אליו, אל תציג אותה כדברי רש״י בלבד.
- אל תשאל על הלעז (המילה הצרפתית שרש״י מביא), ואל תכתוב אותה בשאלה או בתשובות.
- אל תשאל מהו המקור שעליו רש״י מסתמך או מאיזה ספר, מדרש, מסכת או דף הדברים לקוחים. שאלות על תוכן הראיה ומה היא מוכיחה מותרות.
- אם אין שום פרט שלא נשאל, אל תכתוב שאלות לאותו רש״י.
דוגמה לרמת הפירוט שהתלמיד אישר: ברש״י אחד על שמות בני בנימין (מג, ל) נכתבו 15 שאלות: מה שאל יוסף, מה ענה בנימין, כמה בנים, על שם מה כולם, שאלה נפרדת על כל שם ושם, באיזו מסכת, ומתי נכמרו רחמיו. שאלות קצרות ותשובות קצרות.
כתוב את השאלות לפי סדר דברי הרש״י.
kp חייב להיות ציטוט מדויק ורצוף מלשון רש״י, המילים שבהן נמצאת התשובה (הן יודגשו לתלמיד).
לכל שאלה: id (מזהה הרש״י), q, options, kasha (מה הקושי בפסוק, משפט אחד), answer (התשובה במשפט מלא), kp (מילות המפתח מלשון רש״י, רשימה), en: {"q":..., "o":[...]} תרגום לאנגלית באותו סדר.
החזר JSON בלבד: מערך של שאלות, בלי גדרות קוד ובלי טקסט נוסף."""

SOLVE = """לפניך שאלות על רש״י, עם לשון הפסוק והרש״י. לכל שאלה בחר את התשובה הנכונה לפי רש״י בלבד.
אם יש יותר מתשובה אחת נכונה, או אף אחת, או שהתשובה הטובה ביותר מוסיפה או משנה פרט, או שהשאלה אינה ברורה, כתוב "ok": false והסבר ב"why".
החזר JSON בלבד, בלי גדרות קוד: [{"n":0,"pick":0,"ok":true,"why":""}] כאשר pick הוא מספר התשובה (0 עד 2)."""

FIX = """השאלות הבאות על רש״י נפסלו בבדיקה (ראה why). תקן כל אחת כך שתהיה לה תשובה נכונה אחת וברורה לפי לשון רש״י, באותו מבנה בדיוק (id, q, options עם 3 תשובות והראשונה נכונה, kasha, answer, kp, en עם q ו-o). החזר JSON בלבד: מערך של השאלות המתוקנות, בלי גדרות קוד."""

name = sys.argv[1]
page = f'Rashi-{name}.html'
work = f'_sef/details_{name}'
os.makedirs(work, exist_ok=True)
strip = lambda s: re.sub(r'[֑-ׇ]', '', s)

def ask(system, payload):
    last = None
    for a in range(4):
        try:
            # no shell: on Windows a timeout would kill only the shell and then wait forever on the orphaned model process
            p = subprocess.run([shutil.which('claude'), '-p', '--model', 'opus', '--effort', 'medium', '--tools', '', '--strict-mcp-config', '--setting-sources', '',
                                '--system-prompt', 'Follow the task in the user message exactly and output only what it asks.'],
                               input=system + '\n\n=== INPUT JSON ===\n' + json.dumps(payload, ensure_ascii=False),
                               capture_output=True, text=True, encoding='utf-8', cwd=tempfile.gettempdir(), timeout=900)
            assert p.returncode == 0, (p.stderr or p.stdout)[:200]
            return json.loads(re.search(r'\[.*\]', p.stdout, re.S).group(0))
        except Exception as ex:
            last = ex; print('retry', a, str(ex)[:200], flush=True); time.sleep(10 * (a + 1))
    raise RuntimeError(f'model call failed: {last}')

def block(html, const, ch):
    a = html.find(ch, html.find('const ' + const))
    obj, b = json.JSONDecoder().raw_decode(html, a)
    return obj, a, b

html = open(page, encoding='utf-8', newline='').read()
data = block(html, 'DATA', '[')[0]
by_id = {x['id']: x for x in data}
src = lambda x: {'id': x['id'], 'pasuk': strip(re.sub(r'<[^>]+>', '', x['pasuk_html'])), 'rashi': strip(x['rashi_he'])}

def valid(o):
    try:
        return (o['id'] in by_id and len(o['options']) == 3 and len({strip(t) for t in o['options']}) == 3
                and o['q'] and len(o['en']['o']) == 3 and o['en']['q'])
    except (KeyError, TypeError):
        return False

def check(qs):
    """Blind answer by a second run; returns (passed, failed-with-reason)."""
    blind, right = [], []
    for n, o in enumerate(qs):
        perm = random.sample(range(3), 3)
        right.append(perm.index(0))
        blind.append({**src(by_id[o['id']]), 'n': n, 'q': o['q'], 'options': [o['options'][j] for j in perm]})
    ans = {a['n']: a for a in ask(SOLVE, blind)}
    good, bad = [], []
    for n, o in enumerate(qs):
        a = ans.get(n, {})
        if a.get('ok') and a.get('pick') == right[n]: good.append(o)
        else: bad.append({**o, 'why': a.get('why') or 'the solver picked a different answer'})
    return good, bad

def run(job):
    round_no, k, batch = job
    path = f'{work}/r{round_no}_{k:03}.json'
    if os.path.exists(path):
        return json.load(open(path, encoding='utf-8'))
    payload = [{**src(x), 'existing': [{'q': strip(p['q']), 'answer': strip(p['options'][0])} for p in x['points']]} for x in batch]
    qs = [o for o in ask(WRITE, payload) if valid(o)]
    good, bad = check(qs) if qs else ([], [])
    if bad:
        fixed = [o for o in ask(FIX, [{**o, 'rashi': strip(by_id[o['id']]['rashi_he'])} for o in bad]) if valid(o)]
        if fixed:
            again, bad = check(fixed)
            good += again
    res = {'good': good, 'dropped': bad}
    json.dump(res, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'round {round_no} batch {k}: added {len(good)}, dropped {len(bad)}', flush=True)
    return res

def batches(items, words=260, most=10):
    out, cur, n = [], [], 0
    for x in items:
        w = len(x['rashi_he'].split())
        if cur and (n + w > words or len(cur) >= most):
            out.append(cur); cur, n = [], 0
        cur.append(x); n += w
    return out + ([cur] if cur else [])

added = {}
dropped = []
def take(res):
    for o in res['good']:
        if re.search(r'לע["״]?ז', strip(o['q'] + ' '.join(o['options']))):
            continue
        if re.search(r'מקור|(איזה|איזו) (ספר|מדרש|מסכת|דף)', strip(o['q'])):
            continue
        x = by_id[o['id']]
        if any(strip(p['q']) == strip(o['q']) for p in x['points']):
            continue
        p = {'q': strip(o['q']), 'options': [strip(t) for t in o['options']], 'kasha': o.get('kasha', ''), 'answer': o.get('answer', ''), 'kp': o.get('kp', [])}
        x['points'].append(p)
        added.setdefault(o['id'], []).append((p, o['en']))
    dropped.extend(res['dropped'])

# round 1: every Rashi. round 2: the long ones again, to catch what round 1 missed.
for round_no, items in ((1, data), (2, [x for x in data if len(x['rashi_he'].split()) >= 20])):
    jobs = [(round_no, k, b) for k, b in enumerate(batches(items))]
    print(f'round {round_no}: {len(items)} Rashis in {len(jobs)} batches', flush=True)
    with ThreadPoolExecutor(6) as pool:
        for res in list(pool.map(run, jobs)):
            take(res)

# vowels, only on the new (unvowelled) strings
texts = sorted({t for v in added.values() for p, _ in v for t in [p['q']] + p['options']})
print(f'vowels: {len(texts)} strings', flush=True)
nik = niqqud_all(texts, f'{work}/niqqud.json')
for v in added.values():
    for p, _ in v:
        p['q'], p['options'] = nik[p['q']], [nik[t] for t in p['options']]

dump = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
_, a, b = block(html, 'DATA', '[')
html = html[:a] + dump(data) + html[b:]
EN, a, b = block(html, 'EN', '{')
for i, v in added.items():
    n_old = len(by_id[i]['points']) - len(v)
    assert len(EN[i]['p']) == n_old, i
    EN[i]['p'] += [{'q': en['q'], 'o': en['o']} for _, en in v]
html = html[:a] + dump(EN) + html[b:]
open(page, 'w', encoding='utf-8', newline='').write(html)
json.dump(dropped, open(f'{work}/dropped.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added', sum(len(v) for v in added.values()), 'total', sum(len(x['points']) for x in data), 'dropped', len(dropped), flush=True)
