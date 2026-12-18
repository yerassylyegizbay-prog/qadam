"""Shared helpers for building the Qadam ENT question bank."""
from fractions import Fraction as F
import random

SRC = "Жаттығу тапсырмасы"


def frac_tex(x):
    """Render a Fraction/int as LaTeX (no surrounding $)."""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    sign = "-" if x < 0 else ""
    x = abs(x)
    return f"{sign}\\frac{{{x.numerator}}}{{{x.denominator}}}"


def dec_tex(x, places=2):
    """Decimal number with Kazakh decimal comma, LaTeX-safe."""
    if isinstance(x, F):
        x = float(x)
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    s = f"{x:.{places}f}".rstrip("0").rstrip(".")
    return s.replace(".", "{,}")


def dec_txt(x, places=2):
    if abs(x - round(x)) < 1e-9:
        return f"{int(round(x)):,}".replace(",", " ")
    return f"{x:.{places}f}".rstrip("0").rstrip(".").replace(".", ",")


def m(s):
    return f"${s}$"


def single(rng, correct, distractors, **kw):
    """Build a single-answer question with 4 distinct options (A-D)."""
    opts = [correct]
    for d in distractors:
        if d not in opts:
            opts.append(d)
        if len(opts) == 4:
            break
    if len(opts) < 4:
        import re
        mt = re.search(r"-?\d+", correct)
        if mt:
            n = int(mt.group(0))
            for d in [2, -2, 3, 5, -3, 7, 10, -5]:
                c = correct[:mt.start()] + str(n + d) + correct[mt.end():]
                if c not in opts: opts.append(c)
                if len(opts) == 4: break
    if len(opts) < 4:
        raise ValueError(f"not enough distinct distractors: {opts} for {kw.get('q','')[:60]}")
    rng.shuffle(opts)
    return dict(k="single", o=opts, a=opts.index(correct), **kw)


def multi(rng, items, **kw):
    """items: list of (text, is_correct). Six options, 1..3 correct."""
    items = list(items)
    rng.shuffle(items)
    texts = [t for t, _ in items]
    if len(set(texts)) != len(texts):
        raise ValueError(f"duplicate multi options {texts}")
    ans = [i for i, (_, c) in enumerate(items) if c]
    if not (1 <= len(ans) <= 3) or len(items) != 6:
        raise ValueError(f"bad multi: {len(items)} items, {len(ans)} correct: {kw.get('q')}")
    return dict(k="multi", o=texts, a=ans, **kw)


def match(rng, pairs, extra, **kw):
    """pairs: [(left, right)] x2 ; extra: distractor rights. Four right options."""
    rights = [r for _, r in pairs]
    for e in extra:
        if e not in rights:
            rights.append(e)
        if len(rights) == 4:
            break
    if len(rights) < 4 or len(set(rights)) != 4:
        raise ValueError(f"bad match rights {rights}")
    rng.shuffle(rights)
    return dict(k="match", L=[l for l, _ in pairs], R=rights,
                a=[rights.index(r) for _, r in pairs], **kw)


def near_ints(rng, x, n=6, spread=None):
    """Distinct integer distractors near x."""
    spread = spread or [1, -1, 2, -2, 3, -3, 4, 5, -4, 6, 10, -5]
    out = []
    for s in spread:
        v = x + s
        if v != x and v not in out:
            out.append(v)
    rng.shuffle(out)
    return out[:n]


import re as _re
_Z1 = _re.compile(r"\s[+-]\s0[a-z](?![\w])")      # + 0x / - 0y
_Z2 = _re.compile(r"\s[+-]\s0(?=[\s)|}=<>\\$]|$)")  # + 0 before ) | = < > etc


def clean(s):
    if not isinstance(s, str):
        return s
    s = _Z1.sub("", s)
    s = _Z2.sub("", s)
    return s


def clean_q(q):
    for k in ("q", "x"):
        if k in q: q[k] = clean(q[k])
    for k in ("o", "L", "R"):
        if k in q: q[k] = [clean(t) for t in q[k]]
    return q
