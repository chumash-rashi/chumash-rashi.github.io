"""Fuzzy highlighting of a dibbur hamaschil inside a pasuk (HTML with taamim).

Exact substring matching misses when the pasuk has maqaf-joined words, plene/chaser
spelling differences (ויעשו vs ויעש), or the dh writes the divine name as ה'.
We match word-by-word on a skeleton (no nikkud/taamim, no ו/י) instead.
"""
import json
import os
import re
import difflib

WORD = re.compile(r'[֑-ֽֿ-ׇא-ת]+')
LETTERS = re.compile(r'[א-ת]')


# Rashi id -> text to highlight instead of the dh ('…' separates parts, found in order)
_OV = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'highlight_overrides.json')
OVERRIDES = json.load(open(_OV, encoding='utf-8'))


def _skel(w):
    return ''.join(c for c in LETTERS.findall(w) if c not in 'וי')


def _dh_segments(dh):
    segs = []
    dh = re.sub(r'\([^)]*\)', '', dh)
    for part in re.split(r"\.{2,}|…|וגו['׳’]?(?=\s|$)", dh):
        toks = []
        for t in re.split(r'[\s־\-]+', part):
            if not t or re.fullmatch(r"וגו['׳’]?", t):
                continue
            if re.fullmatch(r"[וכלמבש]?ה['׳’]", t):   # ה' (with optional prefix)
                toks.append(t[:-2] + 'יהוה' if len(t) > 2 else 'יהוה')
            else:
                toks.append(t)
        if toks:
            segs.append(toks)
    return segs


def _sim(a, b):
    if a == b:
        return 1.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def _candidates(tokens, dh_toks):
    """All equally-best (start, end) token windows for dh_toks (more than one = repeated words)."""
    want = [_skel(t) for t in dh_toks]
    full = [''.join(LETTERS.findall(t)) for t in dh_toks]
    n = len(want)
    scored = []
    for s in range(len(tokens) - n + 1):
        sc = sum(_sim(tokens[s + k][2], want[k]) for k in range(n)) / n
        # tie-break: prefer the occurrence spelled exactly like the dh (e.g. אלי vs אל־)
        sc += 0.01 * sum(tokens[s + k][3] == full[k] for k in range(n)) / n
        scored.append((sc, (s, s + n - 1)))
    top = max((sc for sc, _ in scored), default=0)
    return [w for sc, w in scored if sc >= top - 1e-9] if top >= 0.8 else []


def _tokens(html):
    return [(m.start(), m.end(), _skel(m.group()), ''.join(LETTERS.findall(m.group()))) for m in WORD.finditer(html) if LETTERS.search(m.group())]


def repeated(pasuk_html, dh):
    """True if some part of the dh matches the pasuk equally well in more than one place."""
    tokens = _tokens(pasuk_html.replace('<mark>', '').replace('</mark>', ''))
    return any(len(_candidates(tokens, seg)) > 1 for seg in _dh_segments(dh))


def mark_dh(pasuk_html, dh, prev_html=None, rashi_id=None):
    """Return pasuk_html with the dh wrapped in <mark>; unchanged-but-unmarked if no match.

    Rashi comments in the order of the pasuk, so when words repeat we take the first
    occurrence at or after the previous Rashi's highlight (prev_html: that Rashi's
    marked copy of the same pasuk). highlight_overrides.json handles the exceptions.
    """
    html = pasuk_html.replace('<mark>', '').replace('</mark>', '')
    tokens = _tokens(html)
    after = 0
    if prev_html and '<mark>' in prev_html:
        before = prev_html[:prev_html.index('<mark>')].replace('<mark>', '').replace('</mark>', '')
        after = len(_tokens(before))
    spans = []
    text = OVERRIDES.get(rashi_id, dh)
    nth = re.search(r'@(\d+)$', text)       # override like "שכלתי@2" = the 2nd occurrence
    text = text[:nth.start()] if nth else text
    for seg in _dh_segments(text):
        c = _candidates(tokens, seg)
        if c:
            r = c[int(nth.group(1)) - 1] if nth and int(nth.group(1)) <= len(c) else next((w for w in c if w[0] >= after), c[0])
            spans.append((tokens[r[0]][0], tokens[r[1]][1]))
            after = r[1] + 1
    for a, b in sorted(spans, reverse=True):
        html = html[:a] + '<mark>' + html[a:b] + '</mark>' + html[b:]
    return html
