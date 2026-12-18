"""Mathematics: 10 variants x 40 questions, every answer computed in code."""
import math
from fractions import Fraction as F
from common import *

SEC = {
    "m1": "Сандар", "m2": "Теңдеулер", "m3": "Теңдеулер жүйесі", "m4": "Теңсіздіктер",
    "m5": "Теңсіздіктер жүйесі", "m6": "Тізбектер", "m7": "Математикалық модельдеу мен талдау",
    "m8": "Планиметрия", "m9": "Стереометрия", "m10": "Кеңістіктегі векторлар мен түрлендірулер",
}
FT = frac_tex

# ---------------------------------------------------------------- single-answer (25)

def s_roots(r, v):
    k = r.choice([2, 3, 5, 6, 7])
    a, b = r.sample(range(2, 7), 2)
    p, q = k * a * a, k * b * b
    ans = k * a * b
    return single(r, m(str(ans)), [m(str(x)) for x in [a * b, k * (a + b), ans * 2, ans + k, k * a * a * b]],
        q=f"Өрнектің мәнін табыңыз: $\\sqrt{{{p}}}\\cdot\\sqrt{{{q}}}$",
        x=f"$\\sqrt{{{p}}}\\cdot\\sqrt{{{q}}}=\\sqrt{{{p}\\cdot{q}}}=\\sqrt{{{p*q}}}={ans}$. Түбірлерді көбейткенде түбір астындағы сандар көбейтіледі.",
        sec="m1", t="Түбірлер", d="A")

def s_powers(r, v):
    a = r.choice([2, 3, 5])
    while True:
        e = r.choice([1, 2, 3, 4]) if a == 2 else r.choice([1, 2, 3]) if a == 3 else r.choice([1, 2])
        mm = r.randint(3, 7); p = r.randint(2, 6); n = e + p - mm
        if n >= 1: break
    res = a ** e
    wrong = [a ** (e + 1), a ** (e - 1), a ** (mm + n + p) if mm + n + p < 7 else a * (mm + n - p), res * 2, a * e, res + a]
    return single(r, m(str(res)), [m(str(x)) for x in wrong if x != res],
        q=f"Өрнектің мәнін есептеңіз: $\\dfrac{{{a}^{{{mm}}}\\cdot {a}^{{{n}}}}}{{{a}^{{{p}}}}}$",
        x=f"Негіздері бірдей дәрежелерді көбейткенде көрсеткіштер қосылады, бөлгенде азайтылады: ${a}^{{{mm}+{n}-{p}}}={a}^{{{e}}}={res}$.",
        sec="m1", t="Дәрежелер", d="A")

SIN = {0: F(0), 30: F(1, 2), 90: F(1), 180: F(0), 270: F(-1)}
COS = {0: F(1), 60: F(1, 2), 90: F(0), 180: F(-1), 120: F(-1, 2)}

def s_trigval(r, v):
    al = r.choice([30, 90, 270]); be = r.choice([0, 60, 180, 120])
    k1 = r.choice([2, 3, 4, 6]); k2 = r.choice([2, 3, 4, 5])
    val = k1 * SIN[al] + k2 * COS[be]
    wr = [k1 * COS.get(al, F(0)) + k2 * SIN.get(be, F(0)), val + 1, val - 1, -val, val + F(1, 2), k1 + k2]
    return single(r, m(FT(val)), [m(FT(x)) for x in wr],
        q=f"Есептеңіз: ${k1}\\sin {al}^\\circ + {k2}\\cos {be}^\\circ$",
        x=f"$\\sin {al}^\\circ={FT(SIN[al])}$, $\\cos {be}^\\circ={FT(COS[be])}$. Сонда ${k1}\\cdot {FT(SIN[al])} + {k2}\\cdot ({FT(COS[be])}) = {FT(val)}$.",
        sec="m1", t="Тригонометрия", d="A")

def s_quad(r, v):
    x1, x2 = r.sample([x for x in range(-7, 9) if x != 0], 2)
    b, c = -(x1 + x2), x1 * x2
    big = max(x1, x2)
    eq = f"x^2 {'+' if b>=0 else '-'} {abs(b)}x {'+' if c>=0 else '-'} {abs(c)} = 0".replace(" 1x", " x").replace("+ 0x ", "")
    return single(r, m(str(big)), [m(str(x)) for x in [min(x1, x2), -big, -min(x1, x2), big + 1, x1 + x2, x1 * x2]],
        q=f"${eq}$ теңдеуінің үлкен түбірін табыңыз.",
        x=f"Виет теоремасы бойынша $x_1+x_2={-b}$, $x_1x_2={c}$. Түбірлері: ${x1}$ және ${x2}$. Үлкені — ${big}$.",
        sec="m2", t="Квадрат теңдеулер", d="A")

def s_irr(r, v):
    a = r.choice([1, 2, 3, 4, 5]); x = r.randint(-3, 9); c = r.randint(2, 7)
    b = c * c - a * x
    inner = f"{a if a>1 else ''}x {'+' if b>=0 else '-'} {abs(b)}" if b else f"{a if a>1 else ''}x"
    return single(r, m(str(x)), [m(str(t)) for t in [x + 1, x - 1, -x if x else 2, c * c, c - b, x + c]],
        q=f"Теңдеуді шешіңіз: $\\sqrt{{{inner}}} = {c}$",
        x=f"Екі жағын квадраттаймыз: ${inner} = {c*c}$, бұдан ${a if a>1 else ''}x = {c*c-b}$, $x={x}$. Тексеру: түбір астындағы өрнек ${c*c}\\ge 0$.",
        sec="m2", t="Иррационал теңдеулер", d="A")

def s_exp(r, v):
    base = r.choice([2, 3, 5]); lim = {2: 6, 3: 4, 5: 3}[base]
    while True:
        x = r.randint(-3, 4); k = r.choice([1, 2, 3]); mm = r.randint(-4, 4); n = k * x + mm
        if -2 <= n <= lim and mm != 0:
            break
    rhs = FT(F(base) ** n)
    expo = f"{k if k>1 else ''}x {'+' if mm>0 else '-'} {abs(mm)}"
    return single(r, m(str(x)), [m(str(t)) for t in [x + 1, x - 1, -x if x else 3, n, x + 2, n - mm]],
        q=f"Теңдеуді шешіңіз: ${base}^{{{expo}}} = {rhs}$",
        x=f"${rhs} = {base}^{{{n}}}$. Негіздері тең болғандықтан көрсеткіштерді теңестіреміз: ${expo} = {n}$, $x = {x}$.",
        sec="m2", t="Көрсеткіштік теңдеулер", d="A")

def s_log(r, v):
    a = r.choice([2, 3, 4, 5]); c = r.choice([1, 2, 3]) if a < 5 else r.choice([1, 2]); b = r.randint(-6, 9)
    x = a ** c - b
    arg = f"x {'+' if b>=0 else '-'} {abs(b)}"
    return single(r, m(str(x)), [m(str(t)) for t in [a * c - b, a ** c + b, x + 1, c * a, x - a]],
        q=f"Теңдеуді шешіңіз: $\\log_{{{a}}}({arg}) = {c}$",
        x=f"Логарифм анықтамасы бойынша ${arg} = {a}^{{{c}}} = {a**c}$, сондықтан $x = {x}$. Тексеру: ${x}{'+' if b>=0 else '-'}{abs(b)}={a**c}>0$.",
        sec="m2", t="Логарифмдік теңдеулер", d="A")

TRIG_CASES = [
    ("\\sin x = \\frac{1}{2}", [30, 150]), ("\\cos x = \\frac{1}{2}", [60, 300]),
    ("\\sin x = -\\frac{1}{2}", [210, 330]), ("\\cos x = -\\frac{1}{2}", [120, 240]),
    ("\\mathrm{tg}\\, x = 1", [45, 225]), ("\\sin x = \\frac{\\sqrt{2}}{2}", [45, 135]),
    ("\\cos x = -\\frac{\\sqrt{2}}{2}", [135, 225]), ("\\mathrm{tg}\\, x = \\sqrt{3}", [60, 240]),
    ("\\sin x = \\frac{\\sqrt{3}}{2}", [60, 120]), ("\\cos x = \\frac{\\sqrt{3}}{2}", [30, 330]),
]

def s_trigeq(r, v):
    eq, roots = TRIG_CASES[(v - 1) % 10]
    ans = sum(roots)
    return single(r, m(f"{ans}^\\circ"), [m(f"{t}^\\circ") for t in [roots[0], ans + 180, ans - 90 if ans > 90 else 90, 360, 180, roots[1]]],
        q=f"${eq}$ теңдеуінің $[0^\\circ; 360^\\circ)$ аралығындағы түбірлерінің қосындысын табыңыз.",
        x=f"Аралықтағы түбірлер: ${roots[0]}^\\circ$ және ${roots[1]}^\\circ$ (бірлік шеңбер бойынша). Қосындысы ${ans}^\\circ$.",
        sec="m2", t="Тригонометриялық теңдеулер", d="B")

def s_linsys(r, v):
    x, y = r.randint(-4, 7), r.randint(-4, 7)
    a1, b1 = r.choice([1, 2, 3]), r.choice([1, 2, -1]); a2, b2 = r.choice([1, -1, 2]), r.choice([-1, -2, 3])
    while a1 * b2 - a2 * b1 == 0:
        b2 += 1
    c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
    def t(a, b, c):
        return f"{'' if a==1 else ('-' if a==-1 else a)}x {'+' if b>0 else '-'} {'' if abs(b)==1 else abs(b)}y = {c}"
    return single(r, m(str(x * y)), [m(str(z)) for z in [x + y, x * y + 1, -x * y if x * y else 5, x - y, x * y + x]],
        q=f"Жүйенің шешімі $(x; y)$ болса, $x\\cdot y$ көбейтіндісін табыңыз: $\\begin{{cases}} {t(a1,b1,c1)} \\\\ {t(a2,b2,c2)} \\end{{cases}}$",
        x=f"Жүйені алмастыру не қосу тәсілімен шешеміз: $x={x}$, $y={y}$. Сонда $x\\cdot y = {x*y}$.",
        sec="m3", t="Сызықтық жүйелер", d="A")

def s_nonlin(r, v):
    x, y = r.sample(range(-5, 8), 2)
    s, p = x + y, x * y
    ans = s * s - 2 * p
    return single(r, m(str(ans)), [m(str(z)) for z in [s * s, s * s + 2 * p, s * s - p, ans + 2, 2 * p]],
        q=f"$\\begin{{cases}} x + y = {s} \\\\ xy = {p} \\end{{cases}}$ жүйесі бойынша $x^2 + y^2$ мәнін табыңыз.",
        x=f"$x^2+y^2=(x+y)^2-2xy={s}^2-2\\cdot({p})={ans}$.",
        sec="m3", t="Сызықтық емес жүйелер", d="B")

def s_linineq(r, v):
    while True:
        a, c = r.randint(2, 9), r.randint(-3, 5)
        if a - c > 0: break
    b, d = r.randint(-8, 8), r.randint(-8, 8)
    # (a-c)x > b + d
    bound = F(b + d, a - c)
    smallest = math.floor(bound) + 1
    lhs = f"{a}x {'-' if b>=0 else '+'} {abs(b)}"
    rhs = f"{c if c not in (0,1,-1) else ('' if c==1 else ('-' if c==-1 else ''))}{'x' if c!=0 else ''} {'+' if d>=0 else '-'} {abs(d)}" if c != 0 else f"{d}"
    return single(r, m(str(smallest)), [m(str(z)) for z in [smallest - 1, smallest + 1, math.ceil(bound) if math.ceil(bound)!=smallest else smallest-2, -smallest if smallest else 2]],
        q=f"${lhs} > {rhs}$ теңсіздігінің ең кіші бүтін шешімін табыңыз.",
        x=f"Белгісіздерді бір жаққа жинаймыз: ${a-c}x > {b+d}$, $x > {FT(bound)}$. Ең кіші бүтін шешімі — ${smallest}$.",
        sec="m4", t="Сызықтық теңсіздіктер", d="A")

def s_quadineq(r, v):
    r1 = r.randint(-6, 2); r2 = r1 + r.randint(3, 8)
    strict = r.choice([True, False])
    b, c = -(r1 + r2), r1 * r2
    cnt = (r2 - r1 - 1) if strict else (r2 - r1 + 1)
    sign = "<" if strict else "\\le"
    poly = f"x^2 {'+' if b>=0 else '-'} {abs(b)}x {'+' if c>=0 else '-'} {abs(c)}".replace(" 1x", " x").replace("+ 0x ", "")
    return single(r, m(str(cnt)), [m(str(z)) for z in [cnt + 1, cnt - 1, cnt + 2, r2 - r1]],
        q=f"${poly} {sign} 0$ теңсіздігінің бүтін шешімдерінің санын табыңыз.",
        x=f"Түбірлері ${r1}$ және ${r2}$. Парабола тармақтары жоғары, сондықтан шешім — түбірлер арасы: ${'(' if strict else '['}{r1}; {r2}{')' if strict else ']'}$. Бүтін сандар саны: ${cnt}$.",
        sec="m4", t="Квадрат теңсіздіктер", d="B")

def s_logineq(r, v):
    base = r.choice([2, 2, 3]); k = r.choice([2, 3]) if base == 2 else 2; a = r.randint(-4, 6)
    if base == 2 and r.random() < 0.3: k = 4
    cnt = base ** k
    arg = f"x {'-' if a>=0 else '+'} {abs(a)}"
    return single(r, m(str(cnt)), [m(str(z)) for z in [cnt - 1, cnt + 1, base * k, cnt + a if cnt + a not in (cnt, cnt-1, cnt+1) else cnt + 3]],
        q=f"$\\log_{{{base}}}({arg}) \\le {k}$ теңсіздігінің бүтін шешімдерінің санын табыңыз.",
        x=f"Анықталу облысы: ${arg} > 0$, яғни $x > {a}$. Негіз ${base}>1$, сондықтан ${arg} \\le {base}^{{{k}}}={base**k}$, $x \\le {a+base**k}$. Шешімі $({a}; {a+base**k}]$, бүтін шешімдер саны ${cnt}$.",
        sec="m4", t="Көрсеткіштік және логарифмдік теңсіздіктер", d="C")

def s_ineqsys(r, v):
    lo = r.randint(-5, 3); hi = lo + r.randint(3, 7)
    a = r.choice([2, 3]); b = r.randint(-5, 5)  # a x - b > a*lo - b  -> x > lo
    c = r.randint(-4, 6)
    cnt = hi - lo  # x > lo, x <= hi
    return single(r, m(str(cnt)), [m(str(z)) for z in [cnt + 1, cnt - 1, cnt + 2, hi + lo if hi + lo not in (cnt, cnt+1, cnt-1, cnt+2) else cnt + 3]],
        q=f"$\\begin{{cases}} {a}x {'-' if b>=0 else '+'} {abs(b)} > {a*lo-b} \\\\ x + {c} \\le {hi+c} \\end{{cases}}$ жүйесінің бүтін шешімдерінің санын табыңыз." if c >= 0 else
          f"$\\begin{{cases}} {a}x {'-' if b>=0 else '+'} {abs(b)} > {a*lo-b} \\\\ x - {abs(c)} \\le {hi+c} \\end{{cases}}$ жүйесінің бүтін шешімдерінің санын табыңыз.",
        x=f"Бірінші теңсіздіктен $x > {lo}$, екіншісінен $x \\le {hi}$. Ортақ шешім $({lo}; {hi}]$, бүтін шешімдер саны ${cnt}$.",
        sec="m5", t="Сызықтық теңсіздіктер жүйесі", d="B")

def s_ap(r, v):
    a1, d, n = r.randint(-10, 15), r.choice([-4, -3, -2, 2, 3, 4, 5, 6]), r.randint(8, 25)
    an = a1 + (n - 1) * d
    return single(r, m(str(an)), [m(str(z)) for z in [a1 + n * d, an - d, a1 + (n - 2) * d if a1 + (n-2)*d != an - d else an + 2*d, n * d, an + 1]],
        q=f"Арифметикалық прогрессияда $a_1 = {a1}$, $d = {d}$. $a_{{{n}}}$ мүшесін табыңыз.",
        x=f"$a_n = a_1 + (n-1)d = {a1} + {n-1}\\cdot({d}) = {an}$.",
        sec="m6", t="Арифметикалық прогрессия", d="A")

def s_gp(r, v):
    b1, q, n = r.choice([1, 2, 3, 4, 5]), r.choice([2, 3, -2]), r.choice([4, 5])
    if q == 3: n = 4
    S = b1 * (q ** n - 1) // (q - 1)
    bn = b1 * q ** (n - 1)
    return single(r, m(str(S)), [m(str(z)) for z in [bn, S + bn, b1 * (q ** (n + 1) - 1) // (q - 1), S - b1, b1 * n * q]],
        q=f"Геометриялық прогрессияда $b_1 = {b1}$, $q = {q}$. Алғашқы ${n}$ мүшесінің қосындысын табыңыз.",
        x=f"$S_n = \\dfrac{{b_1(q^n - 1)}}{{q - 1}} = \\dfrac{{{b1}\\cdot(({q})^{{{n}}} - 1)}}{{{q} - 1}} = {S}$.",
        sec="m6", t="Геометриялық прогрессия", d="B")

def poly_tex(cs):
    """cs: list of (coef, power) -> tex."""
    out = ""
    for c, p in cs:
        if c == 0: continue
        sg = "-" if c < 0 else "+"
        ac = abs(c)
        term = (("" if ac == 1 and p > 0 else str(ac)) + ("x" if p >= 1 else "") + (f"^{p}" if p > 1 else ""))
        out += f" {sg} {term}" if out else (("-" if c < 0 else "") + term)
    return out or "0"

def s_deriv(r, v):
    a, b, c = r.choice([1, 2, -1, 3]), r.randint(-4, 4), r.randint(-6, 6)
    x0 = r.choice([-2, -1, 1, 2, 3])
    val = 3 * a * x0 ** 2 + 2 * b * x0 + c
    f = poly_tex([(a, 3), (b, 2), (c, 1), (r.randint(1, 9), 0)])
    fp = poly_tex([(3 * a, 2), (2 * b, 1), (c, 0)])
    return single(r, m(str(val)), [m(str(z)) for z in [a * x0 ** 3 + b * x0 ** 2 + c * x0, val + c, 3 * a * x0 + 2 * b + c, val - 2 * b * x0 if b else val + 4, val + 3]],
        q=f"$f(x) = {f}$ функциясы берілген. $f'({x0})$ мәнін табыңыз.",
        x=f"$f'(x) = {fp}$. Сонда $f'({x0}) = {val}$.",
        sec="m7", t="Туынды", d="A")

def s_extr(r, v):
    p = r.choice([1, 2, 3]); c = r.randint(-5, 20)
    fmin = p ** 3 - 3 * p * p * p + c
    return single(r, m(str(fmin)), [m(str(z)) for z in [c + 2 * p ** 3, c, -p, p, fmin - 1 if fmin - 1 != c else fmin + 1]],
        q=f"$f(x) = x^3 - {3*p*p}x + {c}$ функциясының минимумын (минимум нүктесіндегі мәнін) табыңыз." if c >= 0 else
          f"$f(x) = x^3 - {3*p*p}x - {abs(c)}$ функциясының минимумын (минимум нүктесіндегі мәнін) табыңыз.",
        x=f"$f'(x) = 3x^2 - {3*p*p} = 0$, $x = \\pm {p}$. $x={p}$ нүктесінде туынды таңбасын «−»-тен «+»-ке ауыстырады, бұл — минимум нүктесі. $f({p}) = {p**3} - {3*p**3} {'+' if c>=0 else '-'} {abs(c)} = {fmin}$.",
        sec="m7", t="Туындының қолданылуы", d="C")

def s_integral(r, v):
    k = r.choice([1, 2, 3]); a = r.choice([3, 6, -3]); b = r.randint(-4, 5)
    val = F(a, 3) * k ** 3 + b * k
    return single(r, m(FT(val)), [m(FT(z)) for z in [a * k ** 3 + b * k, 2 * a * k + b, val + k, val - b * k + b, a * k * k + b]],
        q=f"Интегралды есептеңіз: $\\displaystyle\\int_0^{{{k}}} ({poly_tex([(a,2),(b,0)])})\\,dx$",
        x=f"Алғашқы функция: $F(x) = {poly_tex([(a//3,3),(b,1)])}$. $F({k}) - F(0) = {FT(val)}$.",
        sec="m7", t="Алғашқы функция және интеграл", d="B")

TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10), (7, 24, 25), (9, 12, 15), (20, 21, 29), (12, 16, 20), (9, 40, 41), (15, 20, 25)]

def s_rtri(r, v):
    a, b, c = TRIPLES[(v - 1) % 10]
    ask = "area" if v % 2 == 0 else "hyp"
    if ask == "hyp":
        return single(r, m(str(c)), [m(str(z)) for z in [a + b, c + 1, b + 1, a * b // 2, c - 1]],
            q=f"Тікбұрышты үшбұрыштың катеттері ${a}$ см және ${b}$ см. Гипотенузасын табыңыз (см).",
            x=f"Пифагор теоремасы: $c = \\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a*a+b*b}}} = {c}$ см.", sec="m8", t="Үшбұрыштар", d="A")
    S = F(a * b, 2)
    return single(r, m(FT(S)), [m(FT(z)) for z in [a * b, F(a * c, 2), S + a, a + b + c, F(b * c, 2)]],
        q=f"Тікбұрышты үшбұрыштың гипотенузасы ${c}$ см, бір катеті ${a}$ см. Үшбұрыштың ауданын табыңыз (см²).",
        x=f"Екінші катет: $\\sqrt{{{c}^2-{a}^2}} = {b}$ см. $S = \\dfrac{{1}}{{2}}\\cdot{a}\\cdot{b} = {FT(S)}$ см².", sec="m8", t="Үшбұрыштар", d="A")

def s_trap(r, v):
    a, b = r.sample(range(4, 20), 2); h = r.randint(3, 10)
    S = F((a + b) * h, 2)
    return single(r, m(FT(S)), [m(FT(z)) for z in [(a + b) * h, a * b * h // 2 if a*b*h % 2 == 0 else a*h, S + h, F(max(a, b) * h, 1), (a + b) // 2 * 2 + h]],
        q=f"Трапецияның табандары ${a}$ см және ${b}$ см, биіктігі ${h}$ см. Трапецияның ауданын табыңыз (см²).",
        x=f"$S = \\dfrac{{a + b}}{{2}}\\cdot h = \\dfrac{{{a} + {b}}}{{2}}\\cdot {h} = {FT(S)}$ см².", sec="m8", t="Төртбұрыштар және аудан", d="B")

CONE = [(3, 5), (6, 10), (5, 13), (8, 17), (9, 15), (12, 13), (6, 10), (3, 5), (12, 15), (15, 17)]

def s_cone(r, v):
    rr, l = CONE[(v - 1) % 10]
    h = int(math.isqrt(l * l - rr * rr))
    V = F(rr * rr * h, 3)
    return single(r, m(f"{FT(V)}\\pi"), [m(f"{FT(z)}\\pi") for z in [rr * rr * h, F(rr * rr * l, 3), rr * l, V * 2, F(rr * h, 3) * 2]],
        q=f"Конустың табан радиусы ${rr}$ см, жасаушысы ${l}$ см. Конустың көлемін табыңыз (см³).",
        x=f"Биіктігі $h = \\sqrt{{{l}^2 - {rr}^2}} = {h}$ см. $V = \\dfrac{{1}}{{3}}\\pi r^2 h = \\dfrac{{1}}{{3}}\\pi\\cdot{rr*rr}\\cdot{h} = {FT(V)}\\pi$ см³.",
        sec="m9", t="Конус", d="C")

BOX = [(2, 3, 6, 7), (1, 4, 8, 9), (2, 6, 9, 11), (4, 4, 7, 9), (2, 10, 11, 15), (6, 6, 7, 11), (3, 4, 12, 13), (2, 5, 14, 15), (1, 12, 12, 17), (4, 5, 20, 21)]

def s_box(r, v):
    a, b, c, dd = BOX[(v - 1) % 10]
    assert a * a + b * b + c * c == dd * dd
    return single(r, m(str(dd)), [m(str(z)) for z in [a + b + c, dd + 1, dd - 1, int(round(math.sqrt(a*a+b*b))) + c, a * b * c if a*b*c < 100 else dd + 2]],
        q=f"Тікбұрышты параллелепипедтің өлшемдері ${a}$, ${b}$ және ${c}$ см. Оның диагоналін табыңыз (см).",
        x=f"$d = \\sqrt{{a^2 + b^2 + c^2}} = \\sqrt{{{a*a} + {b*b} + {c*c}}} = \\sqrt{{{dd*dd}}} = {dd}$ см.",
        sec="m9", t="Призма және параллелепипед", d="C")

VEC = [(2, 3, 6, 7), (1, 4, 8, 9), (2, 6, 9, 11), (4, 4, 7, 9), (3, 4, 12, 13), (2, 10, 11, 15), (6, 6, 7, 11), (2, 5, 14, 15), (1, 2, 2, 3), (4, 5, 20, 21)]

def s_veclen(r, v):
    a, b, c, dd = VEC[(v - 1) % 10]
    sg = [r.choice([1, -1]) for _ in range(3)]
    x, y, z = a * sg[0], b * sg[1], c * sg[2]
    return single(r, m(str(dd)), [m(str(t)) for t in [abs(x) + abs(y) + abs(z), x + y + z if x + y + z not in (dd,) else dd + 2, dd * dd, dd + 1, dd - 1]],
        q=f"$\\vec{{a}}({x}; {y}; {z})$ векторының ұзындығын табыңыз.",
        x=f"$|\\vec a| = \\sqrt{{x^2+y^2+z^2}} = \\sqrt{{{x*x}+{y*y}+{z*z}}} = {dd}$.",
        sec="m10", t="Векторларға амалдар", d="A")

def s_midpoint(r, v):
    A = [r.randint(-8, 8) for _ in range(3)]
    M = [r.randint(-6, 6) for _ in range(3)]
    B = [2 * M[i] - A[i] for i in range(3)]
    def pt(P): return f"({P[0]}; {P[1]}; {P[2]})"
    wrong = [[A[i] + M[i] for i in range(3)], [M[i] - A[i] for i in range(3)], [2 * M[i] + A[i] for i in range(3)], [B[0], B[1], -B[2] if B[2] else 1]]
    return single(r, m(pt(B)), [m(pt(w)) for w in wrong],
        q=f"$AB$ кесіндісінің ортасы $M{pt(M)}$, ал $A{pt(A)}$. $B$ нүктесінің координаталарын табыңыз.",
        x=f"Кесінді ортасының формуласы: $M = \\dfrac{{A + B}}{{2}}$, сондықтан $B = 2M - A = {pt(B)}$.",
        sec="m10", t="Кеңістіктегі координаталар", d="A")

SINGLES = [s_roots, s_powers, s_trigval, s_quad, s_irr, s_exp, s_log, s_trigeq, s_linsys, s_nonlin,
           s_linineq, s_quadineq, s_logineq, s_ineqsys, s_ap, s_gp, s_deriv, s_extr, s_integral,
           s_rtri, s_trap, s_cone, s_box, s_veclen, s_midpoint]
assert len(SINGLES) == 25

# ---------------------------------------------------------------- context (5 questions)

def ctx_math(r, v):
    kind = (v - 1) % 5
    qs = []
    if kind == 0:  # taxi
        F0, p = r.choice([(400, 120), (500, 100), (300, 150)]) if v <= 5 else r.choice([(600, 90), (350, 130)])
        d1 = r.choice([8, 12, 15]); M = F0 + p * r.choice([20, 25, 30]); F2, p2 = F0 + 400, p - 20 if p > 100 else p - 30
        dd = F(F2 - F0, p - p2); rr = r.choice([10, 20])
        text = (f"Қаладағы «Жол» такси қызметі бір сапар үшін {F0} теңге отырғызу ақысын және әр километр үшін {p} теңге алады. "
                f"«Сапар» такси қызметінде отырғызу ақысы {F2} теңге, ал әр километр {p2} теңге тұрады. Сапар құны жүрілген жолға сызықтық тәуелді.")
        c1 = F0 + p * d1
        qs.append(single(r, f"{c1} теңге", [f"{p*d1} теңге", f"{c1+p} теңге", f"{F0+p*(d1-1)} теңге", f"{F2+p2*d1} теңге"],
            q=f"«Жол» қызметімен {d1} км жүрген сапардың құны қанша?", x=f"$y = {F0} + {p}\\cdot{d1} = {c1}$ теңге.", d="A"))
        qs.append(single(r, m(f"y = {F0} + {p}x"), [m(f"y = {p} + {F0}x"), m(f"y = {F0}x"), m(f"y = {F0+p}x"), m(f"y = {F2} + {p2}x")],
            q="«Жол» қызметіндегі сапар құнының ($y$, теңге) жүрілген жолға ($x$, км) тәуелділік формуласын көрсетіңіз.", x=f"Тұрақты бөлігі — {F0}, әр км — {p}: $y = {F0} + {p}x$.", d="A"))
        km = (M - F0) // p
        qs.append(single(r, f"{km} км", [f"{km+1} км", f"{km-1} км", f"{M//p} км", f"{km+3} км"],
            q=f"Жолаушыда {M} теңге бар. «Жол» қызметімен ең көп дегенде қанша километр жүре алады?", x=f"${F0} + {p}x \\le {M}$, $x \\le {km}$.", d="B"))
        qs.append(single(r, f"{FT(dd) if dd.denominator==1 else dec_txt(float(dd),1)} км", [f"{int(dd)+5} км", f"{int(dd)-5} км", f"{int(dd)*2} км", f"{int(dd)+10} км"],
            q="Қанша километр жүргенде екі қызметтегі сапар құны бірдей болады?", x=f"${F0} + {p}x = {F2} + {p2}x$, ${p-p2}x = {F2-F0}$, $x = {FT(dd)}$ км.", d="B"))
        np_ = p * (100 + rr) // 100; c5 = F0 + np_ * d1
        qs.append(single(r, f"{c5} теңге", [f"{(F0+p*d1)*(100+rr)//100} теңге", f"{c1+rr*d1} теңге", f"{c5+p} теңге", f"{c1} теңге"],
            q=f"«Жол» қызметі 1 км бағасын {rr}%-ға көтерді, ал отырғызу ақысы өзгермеді. Енді {d1} км сапар қанша тұрады?",
            x=f"Жаңа баға: ${p}\\cdot{1+rr/100:.1f}".replace(".", "{,}") + f" = {np_}$ теңге/км. Құны: ${F0} + {np_}\\cdot{d1} = {c5}$ теңге.", d="C"))
    elif kind == 1:  # deposit
        P = r.choice([200000, 400000, 500000, 1000000]); rate = r.choice([10, 12, 15, 20]) if v <= 5 else r.choice([8, 14, 16])
        text = (f"Айгерім банкке {dec_txt(P)} теңге салды. Банк жылдық {rate}% сыйақы төлейді. "
                f"Күрделі пайыз жағдайында әр жылдың соңында сыйақы салым сомасына қосылады, ал жай пайызда сыйақы тек бастапқы сомаға есептеледі.")
        I1 = P * rate // 100
        qs.append(single(r, f"{dec_txt(I1)} теңге", [f"{dec_txt(I1*2)} теңге", f"{dec_txt(P+I1)} теңге", f"{dec_txt(I1//2)} теңге", f"{dec_txt(P*rate//10)} теңге"],
            q="Бір жылдағы сыйақы мөлшері қанша?", x=f"${dec_tex(P)}\\cdot {rate}\\% = {dec_tex(I1)}$ теңге.".replace(" ", "\\,") , d="A"))
        qs.append(single(r, f"{dec_txt(P+I1)} теңге", [f"{dec_txt(I1)} теңге", f"{dec_txt(P+2*I1)} теңге", f"{dec_txt(P+I1//2)} теңге", f"{dec_txt(P*2)} теңге"],
            q="Бір жылдан кейінгі салым сомасы қанша?", x=f"${dec_tex(P)} + {dec_tex(I1)} = {dec_tex(P+I1)}$ теңге.", d="A"))
        S2 = P * (100 + rate) ** 2 / 10000
        qs.append(single(r, f"{dec_txt(S2)} теңге", [f"{dec_txt(P+2*I1)} теңге", f"{dec_txt(S2+I1)} теңге", f"{dec_txt(P*(100+2*rate)/100+rate*10)} теңге", f"{dec_txt(P+I1)} теңге"],
            q="Күрделі пайызбен 2 жылдан кейін салым сомасы қанша болады?", x=f"$S = {dec_tex(P)}\\cdot {dec_tex((100+rate)/100)}^2 = {dec_tex(S2)}$ теңге.", d="B"))
        yrs = 100 // rate if 100 % rate == 0 else None
        target_years = r.choice([3, 4, 5]); T = P + I1 * target_years
        qs.append(single(r, f"{target_years} жыл", [f"{target_years+1} жыл", f"{target_years-1} жыл", f"{target_years+2} жыл", f"{target_years*2} жыл"],
            q=f"Жай пайызбен салым сомасы неше жылдан кейін {dec_txt(T)} теңгеге жетеді?", x=f"Жыл сайын ${dec_tex(I1)}$ теңге қосылады: $({dec_tex(T)} - {dec_tex(P)}) : {dec_tex(I1)} = {target_years}$ жыл.", d="B"))
        S3 = P * (100 + rate) ** 3 / 1000000; diff = S3 - (P + 3 * I1)
        qs.append(single(r, f"{dec_txt(diff)} теңге", [f"{dec_txt(diff+I1)} теңге", f"{dec_txt(diff/2)} теңге", f"{dec_txt(I1)} теңге", f"{dec_txt(S3-P)} теңге"],
            q="3 жылдан кейін күрделі пайыз жай пайызға қарағанда қанша теңгеге артық табыс береді?",
            x=f"Күрделі: ${dec_tex(P)}\\cdot{dec_tex((100+rate)/100)}^3 = {dec_tex(S3)}$. Жай: ${dec_tex(P)} + 3\\cdot{dec_tex(I1)} = {dec_tex(P+3*I1)}$. Айырма: ${dec_tex(diff)}$ теңге.", d="C"))
    elif kind == 2:  # garden
        k = r.choice([3, 4, 5, 6]) if v <= 5 else r.choice([2, 7, 8]); a, b, c = 3 * k * 2, 4 * k * 2, 5 * k * 2
        price = r.choice([1500, 2000, 2500]); w = 1
        text = (f"Тікбұрышты бақ учаскесінің ұзындығы {b} м, ені {a} м. Учаскені айналдыра қоршау орнатылады, "
                f"қоршаудың 1 метрі {dec_txt(price)} теңге тұрады. Учаскенің ішкі шетін бойлай ені {w} м жолақ төселеді.")
        qs.append(single(r, f"{a*b} м²", [f"{2*(a+b)} м²", f"{a*b//2} м²", f"{(a+1)*(b+1)} м²", f"{a*b+a} м²"], q="Учаскенің ауданы қанша?", x=f"$S = {b}\\cdot{a} = {a*b}$ м².", d="A"))
        P = 2 * (a + b)
        qs.append(single(r, f"{P} м", [f"{a+b} м", f"{a*b} м", f"{P+4} м", f"{2*a+b} м"], q="Қоршаудың ұзындығы қанша?", x=f"$P = 2({b} + {a}) = {P}$ м.", d="A"))
        qs.append(single(r, f"{dec_txt(P*price)} теңге", [f"{dec_txt((a+b)*price)} теңге", f"{dec_txt(a*b*price)} теңге", f"{dec_txt(P*price+price)} теңге", f"{dec_txt(P*price//2*3)} теңге"],
            q="Қоршаудың жалпы құны қанша?", x=f"${P}\\cdot{dec_tex(price)} = {dec_tex(P*price)}$ теңге.", d="B"))
        inner = (a - 2 * w) * (b - 2 * w)
        qs.append(single(r, f"{a*b-inner} м²", [f"{inner} м²", f"{P} м²", f"{a*b-(a-w)*(b-w)} м²", f"{P-4} м²" if P - 4 != a*b-inner else f"{P+4} м²"],
            q="Жолақтың ауданы қанша?", x=f"Ішкі бөлік: $({a}-2)({b}-2) = {inner}$ м². Жолақ: ${a*b} - {inner} = {a*b-inner}$ м².", d="B"))
        qs.append(single(r, f"{c} м", [f"{a+b} м", f"{c+2} м", f"{c-2} м", f"{b+2} м"], q="Учаскенің бір бұрышынан қарама-қарсы бұрышына дейінгі қашықтық (диагональ) қанша?",
            x=f"$d = \\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a*a+b*b}}} = {c}$ м.", d="C"))
    elif kind == 3:  # tank
        a, b, h = r.choice([(10, 8, 12), (12, 10, 10), (15, 8, 10), (20, 10, 6)]) if v <= 5 else r.choice([(16, 10, 9), (25, 8, 6)])
        V = a * b * h; rate = r.choice([20, 40, 30]) if V % 120 == 0 else 20; rate2 = rate // 2 if rate % 2 == 0 else rate
        text = (f"Тікбұрышты параллелепипед пішінді су сыйымдылығының ұзындығы {a} дм, ені {b} дм, биіктігі {h} дм. "
                f"Бос сыйымдылық бірінші сорғымен толтырылады, ол минутына {rate} литр су береді. Екінші сорғы минутына {rate2} литр береді. (1 дм³ = 1 л)")
        qs.append(single(r, f"{V} л", [f"{a*b} л", f"{V//10} л", f"{2*(a*b+b*h+a*h)} л", f"{V+a*b} л"], q="Сыйымдылықтың көлемі неше литр?", x=f"$V = {a}\\cdot{b}\\cdot{h} = {V}$ дм³ $= {V}$ л.", d="A"))
        t1 = F(V, rate)
        qs.append(single(r, f"{dec_txt(float(t1),1)} мин", [f"{dec_txt(float(t1)*2,1)} мин", f"{dec_txt(float(t1)+5,1)} мин", f"{dec_txt(float(F(V,rate2)),1)} мин" if rate2 != rate else f"{dec_txt(float(t1)-5,1)} мин", f"{dec_txt(float(t1)/2,1)} мин"],
            q="Бірінші сорғы сыйымдылықты неше минутта толтырады?", x=f"${V} : {rate} = {dec_tex(float(t1),1)}$ мин.", d="A"))
        t2 = F(V, rate + rate2)
        qs.append(single(r, f"{dec_txt(float(t2),1)} мин", [f"{dec_txt(float(t1),1)} мин", f"{dec_txt(float(t2)*2,1)} мин", f"{dec_txt(float(t2)+3,1)} мин", f"{dec_txt(float(F(V,rate2)),1)} мин"],
            q="Екі сорғы бірге жұмыс істесе, сыйымдылық неше минутта толады?", x=f"Бірлескен өнімділік ${rate}+{rate2}={rate+rate2}$ л/мин. ${V} : {rate+rate2} = {dec_tex(float(t2),1)}$ мин.", d="B"))
        tm = r.choice([10, 15]); lev = F(rate * tm, a * b)
        qs.append(single(r, f"{dec_txt(float(lev),2)} дм", [f"{dec_txt(float(lev)*2,2)} дм", f"{dec_txt(float(lev)+1,2)} дм", f"{dec_txt(rate*tm/a,2)} дм", f"{dec_txt(float(lev)/2,2)} дм"],
            q=f"Бірінші сорғы {tm} минут жұмыс істегенде су деңгейі қандай биіктікке көтеріледі?", x=f"Су көлемі ${rate}\\cdot{tm}={rate*tm}$ л. Биіктік: ${rate*tm} : ({a}\\cdot{b}) = {dec_tex(float(lev),2)}$ дм.", d="B"))
        tm2 = r.choice([5, 8, 10]); pct = F(rate * tm2 + rate2 * tm2, V) * 100
        qs.append(single(r, f"{dec_txt(float(pct),1)}%", [f"{dec_txt(float(pct)*2,1)}%", f"{dec_txt(float(F(rate*tm2,V)*100),1)}%", f"{dec_txt(float(pct)+10,1)}%", f"{dec_txt(100-float(pct),1)}%"],
            q=f"Екі сорғы бірге {tm2} минут жұмыс істеді. Сыйымдылықтың неше пайызы толды?", x=f"Су: $({rate}+{rate2})\\cdot{tm2} = {(rate+rate2)*tm2}$ л. $\\dfrac{{{(rate+rate2)*tm2}}}{{{V}}}\\cdot 100\\% = {dec_tex(float(pct),1)}\\%$.", d="C"))
    else:  # shop discount
        P = r.choice([12000, 16000, 20000, 25000, 40000]); d1 = r.choice([10, 20, 25]); d2 = r.choice([10, 20])
        if v > 5: P = r.choice([18000, 30000, 36000])
        text = (f"Дүкенде кроссовкалардың бастапқы бағасы {dec_txt(P)} теңге. Мерекеде барлық тауарға {d1}% жеңілдік жасалды. "
                f"Ал жеңілдік картасы бар сатып алушыға жеңілдікпен шыққан бағадан тағы {d2}% шегеріледі.")
        p1 = P * (100 - d1) // 100
        qs.append(single(r, f"{dec_txt(p1)} теңге", [f"{dec_txt(P*d1//100)} теңге", f"{dec_txt(P-d1*100)} теңге", f"{dec_txt(P*(100-d1-d2)//100)} теңге", f"{dec_txt(p1+1000)} теңге"],
            q=f"Мерекелік жеңілдікпен кроссовкалар қанша тұрады?", x=f"${dec_tex(P)}\\cdot(1 - {dec_tex(d1/100)}) = {dec_tex(p1)}$ теңге.", d="A"))
        qs.append(single(r, f"{dec_txt(P-p1)} теңге", [f"{dec_txt(p1)} теңге", f"{dec_txt(P*(d1+d2)//100)} теңге", f"{dec_txt(d1*100)} теңге", f"{dec_txt(P-p1+500)} теңге"],
            q="Мерекелік жеңілдік сатып алушыға қанша теңге үнемдейді?", x=f"${dec_tex(P)} - {dec_tex(p1)} = {dec_tex(P-p1)}$ теңге.", d="A"))
        p2 = p1 * (100 - d2) / 100
        qs.append(single(r, f"{dec_txt(p2)} теңге", [f"{dec_txt(P*(100-d1-d2)/100)} теңге", f"{dec_txt(p1)} теңге", f"{dec_txt(p2-500)} теңге", f"{dec_txt(P*(100-d2)/100)} теңге"],
            q="Жеңілдік картасы бар сатып алушы кроссовканы қанша теңгеге алады?", x=f"${dec_tex(p1)}\\cdot(1 - {dec_tex(d2/100)}) = {dec_tex(p2)}$ теңге.", d="B"))
        tot = (100 - (100 - d1) * (100 - d2) / 100)
        qs.append(single(r, f"{dec_txt(tot)}%", [f"{d1+d2}%", f"{dec_txt(tot+2)}%", f"{d1*d2//10}%", f"{max(d1,d2)}%"],
            q="Карта иесі үшін бастапқы бағамен салыстырғандағы жалпы жеңілдік неше пайыз?", x=f"Баға $(1-{dec_tex(d1/100)})(1-{dec_tex(d2/100)}) = {dec_tex((100-tot)/100)}$ есеге кемиді, яғни жалпы жеңілдік ${dec_tex(tot)}\\%$.", d="B"))
        fin = r.choice([7200, 9000, 10800]); orig = F(fin * 100, 100 - d1) if (fin * 100) % (100 - d1) == 0 else None
        if orig is None:
            fin = (100 - d1) * r.choice([90, 120, 150]); orig = F(fin * 100, 100 - d1)
        qs.append(single(r, f"{dec_txt(int(orig))} теңге", [f"{dec_txt(fin*(100+d1)/100)} теңге", f"{dec_txt(fin+d1*100)} теңге", f"{dec_txt(int(orig)+1000)} теңге", f"{dec_txt(fin)} теңге"],
            q=f"Осы дүкенде басқа тауар мерекелік {d1}% жеңілдікпен {dec_txt(fin)} теңге тұрады. Оның бастапқы бағасы қанша?",
            x=f"Бастапқы баға $x$: $x(1-{dec_tex(d1/100)}) = {dec_tex(fin)}$, $x = {dec_tex(int(orig))}$ теңге. Жиі кездесетін қате — {d1}%-ды жеңілдік бағасына қосу.", d="C"))
    return text, qs

CTX_TOPIC = ["Мәтіндік есептер", "Математикалық модельдеу", "Мәтіндік есептер", "Математикалық модельдеу", "Мәтіндік есептер"]

# ---------------------------------------------------------------- multiple answers (5)

def mu_roots(r, v):
    x1, x2 = r.sample([x for x in range(-6, 8) if x != 0], 2)
    b, c = -(x1 + x2), x1 * x2
    cands = {x1, x2}
    for t in [-x1, -x2, x1 + 1, x2 - 1, x1 + x2, c, 1, -1, 2]:
        if len(cands) < 6 and t not in cands: cands.add(t)
    items = [(m(str(t)), t in (x1, x2)) for t in cands]
    poly = f"x^2 {'+' if b>=0 else '-'} {abs(b)}x {'+' if c>=0 else '-'} {abs(c)}".replace(" 1x", " x").replace("+ 0x ", "")
    return multi(r, items, q=f"${poly} = 0$ теңдеуінің түбірлерін таңдаңыз.", x=f"Виет теоремасы: $x_1 + x_2 = {-b}$, $x_1x_2 = {c}$. Түбірлер: ${x1}$; ${x2}$.", sec="m2", t="Квадрат теңдеулер", d="A")

def mu_points(r, v):
    k, b = r.choice([-3, -2, 2, 3, 4]), r.randint(-5, 5)
    xs = r.sample(range(-4, 5), 6)
    ncor = r.choice([2, 3])
    items = []
    for i, x in enumerate(xs):
        y = k * x + b
        if i < ncor: items.append((m(f"({x}; {y})"), True))
        else: items.append((m(f"({x}; {y + r.choice([1, -1, 2, -2])})"), False))
    return multi(r, items, q=f"$y = {k}x {'+' if b>=0 else '-'} {abs(b)}$ функциясының графигіне тиісті нүктелерді таңдаңыз.",
        x=f"Нүкте графикке тиісті, егер $y = {k}x {'+' if b>=0 else '-'} {abs(b)}$ теңдігі орындалса. Әр нүктенің $x$ мәнін қойып тексереміз.", sec="m7", t="Функция графиктері", d="A")

def mu_abs(r, v):
    a, b = r.randint(-3, 4), r.randint(1, 3)
    sol = set(range(a - b, a + b + 1))
    cands = r.sample(sorted(sol), min(r.choice([2, 3]), len(sol)))
    pool = [t for t in range(a - b - 4, a + b + 5) if t not in sol]
    cands += r.sample(pool, 6 - len(cands))
    items = [(m(str(t)), t in sol) for t in cands]
    return multi(r, items, q=f"$|x {'-' if a>=0 else '+'} {abs(a)}| \\le {b}$ теңсіздігінің шешімдері болатын сандарды таңдаңыз.",
        x=f"$-{b} \\le x {'-' if a>=0 else '+'} {abs(a)} \\le {b}$, яғни ${a-b} \\le x \\le {a+b}$.", sec="m4", t="Модулі бар теңсіздіктер", d="B")

def mu_facts(r, v):
    pool = []
    for _ in range(12):
        kind = r.randint(0, 4)
        if kind == 0:
            a = r.choice([2, 3, 5]); n = r.randint(2, 4); val = n if r.random() < .5 else n + r.choice([1, -1])
            pool.append((m(f"\\log_{{{a}}} {a**n} = {val}"), val == n))
        elif kind == 1:
            a, mm, n = r.choice([2, 3]), r.randint(2, 4), r.randint(2, 3); val = mm * n if r.random() < .5 else mm + n
            pool.append((m(f"({a}^{{{mm}}})^{{{n}}} = {a}^{{{val}}}"), val == mm * n))
        elif kind == 2:
            n = r.choice([4, 9, 16, 25, 36, 49]); k = r.choice([2, 3]); s = int(math.isqrt(n)); val = s * k if r.random() < .5 else s + k
            pool.append((m(f"\\sqrt{{{n*k*k}}} = {val}"), val == s * k))
        elif kind == 3:
            a, b = r.randint(2, 9), r.randint(2, 9); val = (a + b) ** 2 if r.random() < .5 else a * a + b * b
            pool.append((m(f"({a} + {b})^2 = {val}"), val == (a + b) ** 2))
        else:
            a = r.choice([2, 3, 5, 10]); n = r.randint(1, 3); val = F(1, a ** n) if r.random() < .5 else F(-a ** n)
            pool.append((m(f"{a}^{{-{n}}} = {FT(val)}"), val == F(1, a ** n)))
    seen, items = set(), []
    tr = [p for p in pool if p[1]]; fl = [p for p in pool if not p[1]]
    nt = r.choice([2, 3])
    for p in tr[:nt] + fl:
        if p[0] not in seen and len(items) < 6 and (p[1] or len(items) >= min(nt, len(tr[:nt]))):
            seen.add(p[0]); items.append(p)
    if len(items) < 6 or not any(c for _, c in items):
        return mu_facts(r, v)
    return multi(r, items, q="Дұрыс теңдіктерді таңдаңыз.", x="Әр теңдікті дәреже, түбір, логарифм қасиеттері және қысқаша көбейту формулалары бойынша тексереміз: $(a^m)^n=a^{mn}$, $\\log_a a^n = n$, $a^{-n}=\\frac{1}{a^n}$, $(a+b)^2=a^2+2ab+b^2$.",
        sec="m1", t="Алгебралық өрнектер", d="B")

def mu_parab(r, v):
    a = r.choice([-3, -2, -1, 1, 2, 3, 4]); c = r.randint(-6, 10)
    vy = c - a * a
    stm = [
        (f"Парабола төбесінің абсциссасы $x_0 = {a}$", True),
        (f"Парабола төбесінің абсциссасы $x_0 = {-a}$", False),
        (f"Функцияның ең кіші мәні ${vy}$", True),
        (f"Функцияның ең кіші мәні ${c}$", c == vy),
        (f"$f(0) = {c}$", True),
        (f"Функция $({a}; +\\infty)$ аралығында кемиді", False),
        (f"Функция $({a}; +\\infty)$ аралығында өседі", True),
        (f"$f({2*a}) = {c + 1}$", False),
    ]
    trues = [s for s in stm if s[1]]; falses = [s for s in stm if not s[1]]
    nt = r.choice([2, 3])
    items = r.sample(trues, nt) + r.sample(falses, 6 - nt) if len(falses) >= 6 - nt else r.sample(trues, 6 - len(falses)) + falses
    return multi(r, items, q=f"$f(x) = x^2 {'-' if a>0 else '+'} {abs(2*a)}x {'+' if c>=0 else '-'} {abs(c)}$ функциясы туралы дұрыс тұжырымдарды таңдаңыз.",
        x=f"Төбесі: $x_0 = -\\dfrac{{b}}{{2a}} = {a}$, $f({a}) = {vy}$ — ең кіші мән (тармақтары жоғары). $f(0) = {c}$; функция $({a}; +\\infty)$ аралығында өседі. $f({2*a}) = {c}$.",
        sec="m7", t="Функциялар", d="C")

MULTIS = [mu_roots, mu_points, mu_abs, mu_facts, mu_parab]

# ---------------------------------------------------------------- matching (5)

def ma_eq(r, v):
    x1, x2 = r.sample(range(-6, 10), 2)
    a1, a2 = r.randint(2, 5), r.randint(2, 5); b1, b2 = r.randint(-9, 9), r.randint(-9, 9)
    e1 = m(f"{a1}x {'+' if b1>=0 else '-'} {abs(b1)} = {a1*x1+b1}"); e2 = m(f"{a2}x {'+' if b2>=0 else '-'} {abs(b2)} = {a2*x2+b2}")
    extra = [m(str(t)) for t in [x1 + 1, x2 - 1, -x1, -x2, x1 + x2]]
    return match(r, [(e1, m(str(x1))), (e2, m(str(x2)))], extra, q="Теңдеу мен оның түбірін сәйкестендіріңіз.",
        x=f"Бірінші теңдеуден $x={x1}$, екіншісінен $x={x2}$.", sec="m2", t="Сызықтық теңдеулер", d="A")

def ma_area(r, v):
    s = r.randint(3, 12); a, b = r.sample(range(3, 15), 2)
    extra = [f"{t} см²" for t in [4 * s, 2 * (a + b), s * s + 1, a * b + 2, s * 2]]
    return match(r, [(f"Қабырғасы {s} см шаршы", f"{s*s} см²"), (f"Қабырғалары {a} см және {b} см тіктөртбұрыш", f"{a*b} см²")], extra,
        q="Фигура мен оның ауданын сәйкестендіріңіз.", x=f"Шаршы: ${s}^2 = {s*s}$. Тіктөртбұрыш: ${a}\\cdot{b} = {a*b}$.", sec="m8", t="Аудан", d="A")

def ma_ap(r, v):
    a1, d = r.randint(-5, 10), r.choice([2, 3, 4, -2, 5])
    a5 = a1 + 4 * d; S5 = 5 * (a1 + a5) // 2
    extra = [m(str(t)) for t in [a1 + 5 * d, 5 * a5, S5 + d, a5 + d, S5 - a1]]
    return match(r, [(m("a_5"), m(str(a5))), (m("S_5"), m(str(S5)))], extra,
        q=f"Арифметикалық прогрессияда $a_1 = {a1}$, $d = {d}$. Шама мен оның мәнін сәйкестендіріңіз.",
        x=f"$a_5 = a_1 + 4d = {a5}$; $S_5 = \\dfrac{{(a_1 + a_5)\\cdot 5}}{{2}} = {S5}$.", sec="m6", t="Арифметикалық прогрессия", d="B")

def ma_deriv(r, v):
    while True:
        x0 = r.choice([1, 2, -1, 3])
        a, b = r.choice([2, 3, 4]), r.randint(-5, 5)
        k = r.choice([2, 3, 5]); c = r.randint(-6, 6)
        v1 = 3 * a * x0 ** 2 + b
        v2 = 2 * k * x0 + c
        if v1 != v2: break
    f1 = f"f(x) = {poly_tex([(a,3),(b,1)])}"
    f2 = f"g(x) = {poly_tex([(k,2),(c,1)])}"
    extra = [m(str(t)) for t in [a * x0 ** 3 + b * x0, v1 + b if b else v1 + 2, k * x0 * x0 + c * x0, v2 + 1, v1 - 1, -v2 if v2 else 4]]
    return match(r, [(m(f1), m(str(v1))), (m(f2), m(str(v2)))], extra,
        q=f"Функция мен оның туындысының $x_0 = {x0}$ нүктесіндегі мәнін сәйкестендіріңіз.",
        x=f"$f'(x) = {poly_tex([(3*a,2),(b,0)])}$, $f'({x0}) = {v1}$. $g'(x) = {poly_tex([(2*k,1),(c,0)])}$, $g'({x0}) = {v2}$.", sec="m7", t="Туынды", d="C")

def ma_vec(r, v):
    a = [r.randint(-4, 4) for _ in range(3)]; b = [r.randint(-4, 4) for _ in range(3)]
    dot = sum(a[i] * b[i] for i in range(3))
    s = [a[i] + b[i] for i in range(3)]
    sq = sum(t * t for t in s)
    sl = f"\\sqrt{{{sq}}}" if int(math.isqrt(sq)) ** 2 != sq else str(int(math.isqrt(sq)))
    extra = [m(t) for t in [str(dot + 1), str(-dot) if dot else "1", f"\\sqrt{{{sq+2}}}", str(sum(s)), str(dot * 2 if dot else 3)]]
    if m(sl) == m(str(dot)):
        return ma_vec(r, v)
    return match(r, [(m("\\vec a\\cdot\\vec b"), m(str(dot))), (m("|\\vec a + \\vec b|"), m(sl))], extra,
        q=f"$\\vec a({a[0]}; {a[1]}; {a[2]})$ және $\\vec b({b[0]}; {b[1]}; {b[2]})$ берілген. Өрнек пен оның мәнін сәйкестендіріңіз.",
        x=f"$\\vec a\\cdot\\vec b = {a[0]}\\cdot{b[0]} + {a[1]}\\cdot{b[1]} + {a[2]}\\cdot{b[2]} = {dot}$. $\\vec a + \\vec b = ({s[0]}; {s[1]}; {s[2]})$, ұзындығы ${sl}$.",
        sec="m10", t="Векторларға амалдар", d="C")

MATCHES = [ma_eq, ma_area, ma_ap, ma_deriv, ma_vec]


def build(seed=2026):
    out, ctxs = [], []
    for v in range(1, 11):
        r = random.Random(seed * 100 + v)
        pos = 0
        for f in SINGLES:
            pos += 1; out.append(clean_q(dict(f(r, v), s="math", v=v, pos=pos)))
        text, qs = ctx_math(r, v)
        cid = f"MC{v:02d}"; ctxs.append(dict(id=cid, s="math", text=text, v=v))
        for q in qs:
            pos += 1; out.append(clean_q(dict(q, s="math", v=v, pos=pos, k="ctx", g=cid, sec="m7", t=CTX_TOPIC[(v - 1) % 5])))
        for f in MULTIS:
            pos += 1; out.append(clean_q(dict(f(r, v), s="math", v=v, pos=pos)))
        for f in MATCHES:
            pos += 1; out.append(clean_q(dict(f(r, v), s="math", v=v, pos=pos)))
    return out, ctxs

if __name__ == "__main__":
    qs, cs = build()
    print(len(qs), len(cs))
