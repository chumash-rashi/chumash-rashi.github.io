#!/usr/bin/env python3
"""Rewrite every question in Rashi-<Name>.html to be brief, with clearly wrong wrong answers.
Question positions are unchanged, so saved progress is kept. Results are cached in _sef/brief_<Name>/.
Usage: python rewrite_brief.py Vayigash Miketz ...
"""
import sys, os, re, json, time, random, shutil, tempfile, subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from add_niqqud import SYSTEM as NIQQUD, align

WRITE = """לפניך שאלות קיימות על רש״י (שלוש תשובות, הראשונה נכונה). כתוב כל שאלה מחדש, על אותו פרט בדיוק, בקיצור:
- כל תשובה מילה אחת. שתיים רק כשאי אפשר אחרת, ושלוש רק במקרה נדיר. לא משפטים.
- השאלה קצרה ככל האפשר (רצוי עד 6 מילים), ברורה, ועומדת בפני עצמה. אפשר להעביר מילים מהתשובה אל השאלה כדי שהתשובה תהיה מילה אחת.
- התשובה הנכונה (הראשונה) נכונה בבירור לפי רש״י.
- שתי התשובות השגויות שונות לגמרי מהנכונה ושגויות בלי שום ויכוח: לא מילה נרדפת, לא חלק מהתשובה, לא פרט קרוב, לא פשט הפסוק, לא פירוש אחר של רש״י או של מפרש אחר, ולא דבר שאפשר להגן עליו. הן עדיין מאותו סוג (אדם מול אדם, מספר מול מספר, פעולה מול פעולה), כדי שהשאלה לא תהיה מגוחכת. שלוש התשובות רחוקות זו מזו במשמעות, לא רק מהנכונה אלא גם זו מזו: לא מילים קרובות (כגון ״גלות״ מול ״שעבוד״, ״נשכח״ מול ״נגנז״), לא אותה מילה פותחת בכולן (כגון ״תחילת ה...״), ובמספרים – מספרים רחוקים מאוד.
- שלוש התשובות באורך דומה. אל תשאל על הלעז (המילה הצרפתית).
- כשאתה מצטט מילים מהפסוק, העתק אותן בדיוק, בתוך מרכאות כפולות.
- עברית בלי ניקוד.
- en: תרגום קצר לאנגלית, q ו-o באותו סדר (כל תשובה 1-3 מילים).
החזר JSON בלבד, לכל שאלה שקיבלת: [{"qid":"...","q":"...","options":["נכונה","...","..."],"en":{"q":"...","o":["...","...","..."]}}]"""

SOLVE = """לפניך שאלות קצרות על רש״י, עם לשון הפסוק והרש״י, ו-about: מה השאלה באה לבדוק. לכל שאלה בחר את התשובה הנכונה לפי רש״י.
כתוב "ok": false (והסבר ב-"why") אם אפשר להתווכח: יותר מתשובה אחת שאפשר להגן עליה, אף תשובה אינה נכונה, השאלה אינה ברורה, או שהיא כבר אינה בודקת את מה שכתוב ב-about.
החזר JSON בלבד: [{"qid":"...","pick":0,"ok":true,"why":""}] כאשר pick הוא מספר התשובה (0 עד 2)."""

strip = lambda s: re.sub(r'[֑-ׇ]', '', s)
plain = lambda s: strip(re.sub(r'<[^>]+>', '', s))

def ask(system, payload, model='opus', effort='medium'):
    last = None
    for a in range(4):
        try:
            # no shell: on Windows a timeout would kill only the shell and then wait forever on the orphaned model process
            p = subprocess.run([shutil.which('claude'), '-p', '--model', model, '--effort', effort, '--tools', '', '--strict-mcp-config', '--setting-sources', '',
                                '--system-prompt', 'Follow the task in the user message exactly and output only what it asks.'],
                               input=system + '\n\n=== INPUT JSON ===\n' + json.dumps(payload, ensure_ascii=False),
                               capture_output=True, text=True, encoding='utf-8', cwd=tempfile.gettempdir(), timeout=900)
            assert p.returncode == 0, (p.stderr or p.stdout)[:200]
            return json.loads(re.search(r'\[.*\]', p.stdout, re.S).group(0))
        except Exception as ex:
            last = ex; print('retry', a, str(ex)[:200], flush=True); time.sleep(15 * (a + 1))
    raise RuntimeError(f'model call failed: {last}')

def valid(o):
    try:
        opts = [strip(t).strip() for t in o['options']]
        return (len(opts) == 3 and len(set(opts)) == 3 and all(0 < len(t.split()) <= 3 for t in opts)
                and o['q'] and o['en']['q'] and len(o['en']['o']) == 3)
    except (KeyError, TypeError, AttributeError):
        return False

def attempt(items, notes):
    """Rewrite, then have a second run answer blind. Returns (passed by qid, reasons for the rest)."""
    out = ask(WRITE, [{**v, **({'rejected': notes[k]} if k in notes else {})} for k, v in items.items()])
    new = {o['qid']: o for o in out if o.get('qid') in items and valid(o)}
    blind, right = [], {}
    for k, o in new.items():
        perm = random.sample(range(3), 3)
        right[k] = perm.index(0)
        v = items[k]
        blind.append({'qid': k, 'pasuk': v['pasuk'], 'rashi': v['rashi'], 'about': v['q'] + ' — ' + v['options'][0],
                      'q': o['q'], 'options': [o['options'][j] for j in perm]})
    ans = {a['qid']: a for a in ask(SOLVE, blind)} if blind else {}
    good, bad = {}, {}
    for k in items:
        a = ans.get(k, {})
        if k in new and a.get('ok') and a.get('pick') == right[k]:
            good[k] = new[k]
        else:
            bad[k] = {'q': new.get(k, {}).get('q'), 'options': new.get(k, {}).get('options'),
                      'why': a.get('why') or ('solver picked another answer' if k in new else 'too long or malformed: one or two words per answer')}
    return good, bad

def run(job):
    path, items = job
    if os.path.exists(path):
        return json.load(open(path, encoding='utf-8'))
    good, notes = attempt(items, {})
    for _ in range(2):
        if not notes: break
        more, notes = attempt({k: items[k] for k in notes}, notes)
        good.update(more)
    res = {'good': good, 'kept': notes}
    json.dump(res, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{path}: {len(good)} rewritten, {len(notes)} unchanged', flush=True)
    return res

def block(html, const, ch):
    a = html.find(ch, html.find('const ' + const))
    obj, b = json.JSONDecoder().raw_decode(html, a)
    return obj, a, b

def niqqud_all(texts, cache_path):
    nik = json.load(open(cache_path, encoding='utf-8')) if os.path.exists(cache_path) else {}
    todo = [t for t in texts if t not in nik]
    chunks = [todo[i:i + 30] for i in range(0, len(todo), 30)]
    def vowel(c):
        for _ in range(3):
            out = ask(NIQQUD, c, 'sonnet', 'low')
            if len(out) == len(c):
                return c, [align(a, b) for a, b in zip(c, out)]
        raise RuntimeError('vowels: wrong number of strings')
    with ThreadPoolExecutor(8) as pool:
        for f in as_completed([pool.submit(vowel, c) for c in chunks]):
            c, vs = f.result()
            nik.update(zip(c, vs))
            json.dump(nik, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False)
    return nik

def rewrite(name):
    page, work = f'Rashi-{name}.html', f'_sef/brief_{name}'
    os.makedirs(work, exist_ok=True)
    html = open(page, encoding='utf-8', newline='').read()
    data = block(html, 'DATA', '[')[0]
    # the input is saved on the first run, so a rerun never feeds rewritten questions back in
    src = f'{work}/input.json'
    if os.path.exists(src):
        items = json.load(open(src, encoding='utf-8'))
    else:
        items = {f"{x['id']}#{j}": {'qid': f"{x['id']}#{j}", 'pasuk': plain(x['pasuk_html']), 'rashi': plain(x['rashi_he']),
                                    'q': strip(p['q']), 'options': [strip(o) for o in p['options']]}
                 for x in data for j, p in enumerate(x['points'])}
        json.dump(items, open(src, 'w', encoding='utf-8'), ensure_ascii=False)
    keys = list(items)
    jobs = [(f'{work}/b{i // 12:03}.json', {k: items[k] for k in keys[i:i + 12]}) for i in range(0, len(keys), 12)]
    print(f'{name}: {len(keys)} questions, {len(jobs)} batches', flush=True)
    good = {}
    with ThreadPoolExecutor(8) as pool:
        for res in pool.map(run, jobs):
            good.update(res['good'])

    nik = niqqud_all(sorted({strip(t) for o in good.values() for t in [o['q']] + o['options']}), f'{work}/niqqud.json')

    dump = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
    for x in data:
        for j, p in enumerate(x['points']):
            o = good.get(f"{x['id']}#{j}")
            if o:
                p['q'], p['options'] = nik[strip(o['q'])], [nik[strip(t)] for t in o['options']]
    _, a, b = block(html, 'DATA', '[')
    html = html[:a] + dump(data) + html[b:]
    EN, a, b = block(html, 'EN', '{')
    for k, o in good.items():
        i, j = k.rsplit('#', 1)
        if i in EN and int(j) < len(EN[i].get('p', [])):
            EN[i]['p'][int(j)] = {'q': o['en']['q'], 'o': o['en']['o']}
    html = html[:a] + dump(EN) + html[b:]
    open(page, 'w', encoding='utf-8', newline='').write(html)
    print(f'{name}: DONE rewritten {len(good)} of {len(keys)}', flush=True)

if __name__ == '__main__':
    for n in sys.argv[1:]:
        rewrite(n)
