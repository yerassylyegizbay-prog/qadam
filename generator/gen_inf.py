"""Informatics: 10 variants x 40 questions. Python outputs are obtained by actually running the code,
SQL answers by running the query in sqlite3."""
import io, contextlib, itertools, sqlite3, math
from common import *

SEC = {
    "i1": "Компьютерлік жүйелер", "i2": "Ақпараттық процестер", "i3": "Компьютерлік ойлау",
    "i4": "Аппараттық және программалық қамтамасыз ету", "i5": "Ақпараттық процестер мен жүйелер",
    "i6": "Ақпараттық объектілерді құру және түрлендіру",
}


def run(code, inp=None):
    buf = io.StringIO()
    g = {}
    if inp is not None:
        g["input"] = lambda *a: str(inp)
    with contextlib.redirect_stdout(buf):
        exec(code, g)
    return buf.getvalue().strip()


def bt(s): return f"<code>{s}</code>"

# ------------------------------------------------------------ computed singles

def s_bin2dec(r, v):
    n = r.randint(37, 250); b = bin(n)[2:]
    rev = int(b[::-1], 2)
    return single(r, m(str(n)), [m(str(t)) for t in [n + 1, n - 1, rev, n + 2, int(b, 8) if len(b) < 9 else n * 2]],
        q=f"${b}_2$ санын ондық санау жүйесіне аударыңыз.",
        x="Әр цифрды 2-нің сәйкес дәрежесіне көбейтіп қосамыз: $" + " + ".join(f"{d}\\cdot 2^{{{len(b)-1-i}}}" for i, d in enumerate(b) if d == "1") + f" = {n}$.",
        sec="i2", t="Санау жүйелері", d="A")

def s_dec2hex(r, v):
    n = r.randint(160, 4000); h = format(n, "X")
    wr = [format(n + 1, "X"), format(n - 16, "X"), format(n, "o"), h[::-1] if h[::-1] != h else format(n + 16, "X"), format(n + 10, "X")]
    return single(r, m(f"\\mathrm{{{h}}}_{{16}}"), [m(f"\\mathrm{{{t}}}_{{16}}") for t in wr],
        q=f"${n}_{{10}}$ санын он алтылық санау жүйесіне аударыңыз.",
        x=f"${n}$ санын 16-ға қалдықпен бөлеміз, қалдықтарды кері ретпен жазамыз (10=A, …, 15=F): ${n}_{{10}} = \\mathrm{{{h}}}_{{16}}$.",
        sec="i2", t="Санау жүйелері", d="A")

def s_binsum(r, v):
    a, b = r.randint(9, 60), r.randint(9, 60); s = a + b
    return single(r, m(bin(s)[2:] + "_2"), [m(bin(t)[2:] + "_2") for t in [s + 1, s - 1, a ^ b, s + 2, a | b]],
        q=f"Екілік сандарды қосыңыз: ${bin(a)[2:]}_2 + {bin(b)[2:]}_2$",
        x=f"${bin(a)[2:]}_2 = {a}$, ${bin(b)[2:]}_2 = {b}$. Қосындысы ${s} = {bin(s)[2:]}_2$. Тікелей екілік қосуда $1+1=10_2$ екенін ескереміз.",
        sec="i2", t="Екілік арифметика", d="B")

def s_textsize(r, v):
    while True:
        pages = r.choice([8, 16, 32, 40, 64]); lines = r.choice([32, 40, 48, 64]); ch = r.choice([32, 48, 64, 80]); bits = r.choice([8, 16])
        tot = pages * lines * ch * bits // 8
        if tot % 1024 == 0: break
    kb = tot // 1024
    return single(r, f"{kb} Кбайт", [f"{kb*8} Кбайт", f"{kb//2 if kb%2==0 else kb+3} Кбайт", f"{kb*2} Кбайт", f"{tot//1000} Кбайт"],
        q=f"Мәтін {pages} беттен тұрады, әр бетте {lines} жол, әр жолда {ch} символ бар. Әр символ {bits} битпен кодталған. Мәтіннің ақпараттық көлемі қанша?",
        x=f"Символ саны: ${pages}\\cdot{lines}\\cdot{ch} = {pages*lines*ch}$. Көлемі: ${pages*lines*ch}\\cdot{bits}$ бит $= {tot}$ байт $= {tot}:1024 = {kb}$ Кбайт.",
        sec="i2", t="Ақпаратты өлшеу", d="B")

def s_alpha(r, v):
    N = r.choice([20, 26, 33, 42, 50, 60, 70, 100, 120, 150, 200, 250])
    i = math.ceil(math.log2(N))
    return single(r, f"{i} бит", [f"{i-1} бит", f"{i+1} бит", f"{N//8} бит" if N // 8 not in (i, i-1, i+1) else f"{i+2} бит", f"{N} бит"],
        q=f"Алфавит {N} символдан тұрады. Бірқалыпты кодтауда бір символға ең кемі неше бит қажет?",
        x=f"$2^i \\ge N$ шартын қанағаттандыратын ең кіші $i$: $2^{{{i-1}}} = {2**(i-1)} < {N} \\le 2^{{{i}}} = {2**i}$, яғни $i = {i}$ бит.",
        sec="i2", t="Ақпаратты кодтау", d="A")

def s_image(r, v):
    w, h = r.choice([(256, 128), (512, 256), (128, 128), (640, 512), (1024, 512), (256, 256)])
    colors = r.choice([16, 256, 4, 65536]); k = int(math.log2(colors))
    kb = w * h * k // 8 // 1024
    return single(r, f"{kb} Кбайт", [f"{kb*8} Кбайт", f"{w*h*colors//8//1024} Кбайт", f"{kb*2} Кбайт", f"{max(kb//2,1) if kb//2 != kb else kb+1} Кбайт"],
        q=f"Өлшемі {w}×{h} пиксель растрлық суретте {colors} түс қолданылған. Суреттің ақпараттық көлемі қанша?",
        x=f"Бір пиксельге $\\log_2 {colors} = {k}$ бит. Көлемі: ${w}\\cdot{h}\\cdot{k} = {w*h*k}$ бит $= {w*h*k//8}$ байт $= {kb}$ Кбайт.",
        sec="i2", t="Графикалық ақпаратты кодтау", d="B")

OPS = [("\\neg A \\wedge (B \\vee C)", lambda A, B, C: (not A) and (B or C)),
       ("(A \\vee B) \\wedge \\neg C", lambda A, B, C: (A or B) and not C),
       ("A \\wedge B \\vee \\neg C", lambda A, B, C: (A and B) or not C),
       ("\\neg (A \\vee B) \\vee C", lambda A, B, C: (not (A or B)) or C),
       ("(A \\to B) \\wedge C", lambda A, B, C: ((not A) or B) and C),
       ("A \\vee \\neg B \\wedge C", lambda A, B, C: A or ((not B) and C)),
       ("\\neg A \\vee B \\wedge \\neg C", lambda A, B, C: (not A) or (B and not C)),
       ("(A \\wedge \\neg B) \\vee (B \\wedge C)", lambda A, B, C: (A and not B) or (B and C)),
       ("\\neg (A \\wedge B) \\wedge C", lambda A, B, C: (not (A and B)) and C),
       ("(A \\vee C) \\wedge (\\neg A \\vee B)", lambda A, B, C: (A or C) and ((not A) or B))]
LOGIC_NOTE = "Белгілер: $\\neg$ — ЕМЕС (терістеу), $\\wedge$ — ЖӘНЕ (конъюнкция), $\\vee$ — НЕМЕСЕ (дизъюнкция), $\\to$ — импликация. Амалдар реті: $\\neg$, $\\wedge$, $\\vee$, $\\to$."

def s_logic(r, v):
    ex, f = OPS[(v - 1) % 10]
    A, B, C = [r.randint(0, 1) for _ in range(3)]
    val = int(bool(f(A, B, C)))
    return single(r, m(str(val)), [m(str(1 - val)), "Анықтау мүмкін емес", m("2"), m("-1")],
        q=f"$A = {A}$, $B = {B}$, $C = {C}$ болғанда ${ex}$ логикалық өрнегінің мәнін табыңыз.",
        x=f"Мәндерді қойып, амалдар ретімен есептейміз: нәтиже ${val}$. " + LOGIC_NOTE, sec="i2", t="Логикалық өрнектер", d="A")

def s_truth(r, v):
    ex, f = OPS[(v + 4) % 10]
    cnt = sum(1 for A, B, C in itertools.product([0, 1], repeat=3) if f(A, B, C))
    return single(r, m(str(cnt)), [m(str(t)) for t in [8 - cnt, cnt + 1, cnt - 1 if cnt > 1 else cnt + 2, 8]],
        q=f"${ex}$ өрнегінің ақиқаттық кестесінде өрнек неше жолда 1-ге тең?",
        x=f"Үш айнымалыда $2^3 = 8$ жол бар. Әр жолды тексергенде өрнек {cnt} жолда ақиқат. " + LOGIC_NOTE, sec="i2", t="Ақиқаттық кестелері", d="C")

def s_arith(r, v):
    a, b = r.randint(17, 99), r.randint(3, 9)
    code = f"a = {a}\nb = {b}\nprint(a // b, a % b)"
    out = run(code)
    return single(r, bt(out), [bt(t) for t in [f"{a%b} {a//b}", f"{a/b:.1f} {a%b}", f"{a//b} {a%b+1}", f"{a//b+1} {a%b}"]],
        q="Программа нәтижесінде экранға не шығады?", c=code,
        x=f"`//` — бүтін бөлу: ${a} // {b} = {a//b}$; `%` — бөлудің қалдығы: ${a} \\% {b} = {a%b}$.", sec="i3", t="Операторлар", d="A")

def s_for(r, v):
    a, b, st = r.randint(1, 6), r.randint(10, 20), r.choice([1, 2, 3])
    code = f"s = 0\nfor i in range({a}, {b}, {st}):\n    s += i\nprint(s)" if st > 1 else f"s = 0\nfor i in range({a}, {b}):\n    s += i\nprint(s)"
    out = int(run(code)); incl = sum(range(a, b + 1, st))
    return single(r, bt(out), [bt(t) for t in [incl, out + a, out - (b - 1 if st == 1 else list(range(a, b, st))[-1]), out + st]],
        q="Программа нәтижесінде экранға не шығады?", c=code,
        x=f"`range({a}, {b}{', '+str(st) if st>1 else ''})` мәндері: {', '.join(map(str, range(a, b, st)))} ({b} кірмейді). Қосындысы {out}.", sec="i3", t="Циклдер", d="A")

WORDS = ["PROGRAMMING", "ALGORITHM", "INFORMATICS", "COMPUTER", "DATABASE", "KEYBOARD", "PROCESSOR", "NETWORK", "VARIABLE", "FUNCTION"]

def s_slice(r, v):
    w = WORDS[(v - 1) % 10]
    kind = r.randint(0, 2)
    if kind == 0:
        a, b = r.randint(1, 3), r.randint(5, len(w) - 1); expr = f"s[{a}:{b}]"
    elif kind == 1:
        a = r.randint(3, 5); expr = f"s[-{a}:]"
    else:
        expr = "s[::2]"
    code = f's = "{w}"\nprint({expr})'
    out = run(code)
    alts = [w[1:5], w[-3:], w[::-1][:4], w[1::2], out[:-1], w[:4], out + w[len(out)] if len(out) < len(w) else w[:3]]
    return single(r, bt(out), [bt(t) for t in alts if t != out],
        q="Программа нәтижесінде экранға не шығады?", c=code,
        x=f"Жолдың индекстері 0-ден басталады; `s[a:b]` — a-дан b-ға дейін (b кірмейді), теріс индекс соңынан санайды, `::2` — бір әріп аттап алу. Нәтиже: {out}.",
        sec="i3", t="Жолдар", d="A")

def s_list(r, v):
    a = r.sample(range(1, 20), 5); x = r.randint(1, 25)
    code = f"a = {a}\na.append({x})\na.sort()\nprint(a[1] + a[-1])"
    out = int(run(code)); srt = sorted(a + [x])
    return single(r, bt(out), [bt(t) for t in [srt[0] + srt[-1], a[1] + a[-1], srt[1] + srt[-2], out + 1]],
        q="Программа нәтижесінде экранға не шығады?", c=code,
        x=f"Қосып, сұрыптағаннан кейін: {srt}. `a[1]` = {srt[1]}, `a[-1]` = {srt[-1]}, қосындысы {out}.", sec="i3", t="Тізімдер", d="B")

def s_func(r, v):
    k, b, x = r.randint(2, 4), r.randint(-3, 5), r.randint(1, 5)
    code = f"def f(x):\n    return {k} * x {'+' if b>=0 else '-'} {abs(b)}\n\nprint(f(f({x})))"
    out = int(run(code)); once = k * x + b
    return single(r, bt(out), [bt(t) for t in [once, out + b if b else out + 2, k * k * x, out - 1]],
        q="Программа нәтижесінде экранға не шығады?", c=code,
        x=f"Алдымен `f({x}) = {once}`, содан кейін `f({once}) = {out}`.", sec="i3", t="Функциялар", d="A")

def s_rec(r, v):
    kind = v % 3
    if kind == 0:
        n = 5 + v // 3; code = f"def f(n):\n    if n <= 1:\n        return 1\n    return n + f(n - 1)\n\nprint(f({n}))"
    elif kind == 1:
        n = 6 + v // 3; code = f"def f(n):\n    if n <= 2:\n        return 1\n    return f(n - 1) + f(n - 2)\n\nprint(f({n}))"
    else:
        n = 3 + v // 3; code = f"def f(n):\n    if n == 0:\n        return 1\n    return 2 * f(n - 1)\n\nprint(f({n}))"
    out = int(run(code))
    return single(r, bt(out), [bt(t) for t in [out + 1, out - 1, out * 2, out + n]],
        q="Рекурсивті функцияның нәтижесінде экранға не шығады?", c=code,
        x=f"Функция өзін-өзі шақырады, тоқтау шарты орындалғанға дейін мәндер жинақталады. Соңғы нәтиже: {out}.", sec="i3", t="Рекурсия", d="C")

def s_while(r, v):
    n, dv = r.randint(50, 900), r.choice([2, 3])
    code = f"n = {n}\nk = 0\nwhile n > 1:\n    n = n // {dv}\n    k += 1\nprint(k)"
    out = int(run(code))
    return single(r, bt(out), [bt(t) for t in [out + 1, out - 1, n // dv, out + 2]],
        q="Цикл нәтижесінде экранға не шығады?", c=code,
        x=f"n мәні әр қадамда {dv}-ге бүтін бөлінеді, ол 1-ден үлкен болғанша қайталанады. Қадамдар саны: {out}.", sec="i3", t="Циклдер", d="B")

def s_nested(r, v):
    a, b, c = r.randint(4, 7), r.randint(5, 8), r.choice([2, 3, 4])
    code = f"count = 0\nfor i in range(1, {a}):\n    for j in range(i, {b}):\n        if (i + j) % {c} == 0:\n            count += 1\nprint(count)"
    out = int(run(code))
    return single(r, bt(out), [bt(t) for t in [out + 1, out - 1 if out else 3, out + 2, (a - 1) * (b - 1) // c]],
        q="Кірістірілген циклдер нәтижесінде экранға не шығады?", c=code,
        x=f"Сыртқы цикл i = 1…{a-1}, ішкісі j = i…{b-1}. Шартты қанағаттандыратын (i, j) жұптарының саны: {out}.", sec="i3", t="Циклдер", d="C")

def s_net(r, v):
    ip = [r.randint(10, 223), r.randint(0, 255), r.randint(0, 255), r.randint(1, 254)]
    mask_last = r.choice([128, 192, 224, 240, 248])
    net = ip[3] & mask_last
    def fmt(x): return f"{ip[0]}.{ip[1]}.{ip[2]}.{x}"
    wr = [ip[3] | (255 - mask_last), (ip[3] & mask_last) + 1, ip[3] & (mask_last - 128 if mask_last > 128 else 0), mask_last, 0 if net else 64]
    return single(r, fmt(net), [fmt(t) for t in wr if t != net],
        q=f"Түйіннің IP-мекенжайы {'.'.join(map(str, ip))}, желі маскасы 255.255.255.{mask_last}. Желі мекенжайын табыңыз.",
        x=f"Желі мекенжайы = IP ЖӘНЕ (биттік конъюнкция) маска. Соңғы октет: ${ip[3]} = {ip[3]:08b}_2$, ${mask_last} = {mask_last:08b}_2$, конъюнкциясы ${net:08b}_2 = {net}$. Жауабы: {fmt(net)}.",
        sec="i1", t="IP-мекенжайлар", d="C")

def s_bubble(r, v):
    a = r.sample(range(1, 30), 6)
    b = a[:]
    for i in range(len(b) - 1):
        if b[i] > b[i + 1]: b[i], b[i + 1] = b[i + 1], b[i]
    if b == sorted(a):
        return s_bubble(r, v)
    alts = [sorted(a), a[::-1], [a[1], a[0]] + a[2:] if a[1] < a[0] else a[:4] + [a[5], a[4]], b[:-2] + b[-2:][::-1], b[1:] + b[:1]]
    fmt = lambda L: "[" + ", ".join(map(str, L)) + "]"
    return single(r, fmt(b), [fmt(t) for t in alts if t != b],
        q=f"{fmt(a)} тізіміне көпіршікті сұрыптаудың (өсу ретімен) бірінші өтуі орындалды: көрші элементтер салыстырылып, сол жақтағысы үлкен болса орындары ауыстырылады. Бірінші өтуден кейін тізім қандай болады?",
        x=f"Бірінші өтуде ең үлкен элемент ({max(a)}) тізімнің соңына «қалқып шығады»: {fmt(b)}.", sec="i3", t="Сұрыптау алгоритмдері", d="B")

def s_sheet(r, v):
    A = [r.randint(2, 15) for _ in range(3)]; B1 = r.randint(2, 5)
    fn = ["SUM", "MAX", "MIN"][(v - 1) % 3]
    agg = {"SUM": sum(A), "MAX": max(A), "MIN": min(A)}[fn]
    res = agg * B1
    return single(r, m(str(res)), [m(str(t)) for t in [sum(A) * B1 if fn != "SUM" else max(A) * B1, agg + B1, res + B1, A[0] * B1, agg]],
        q=f"Электрондық кестеде A1 = {A[0]}, A2 = {A[1]}, A3 = {A[2]}, B1 = {B1}. C1 ұяшығына =«{fn}(A1:A3)*B1» формуласы енгізілді. C1 ұяшығында қандай мән шығады?",
        x=f"{fn}(A1:A3) = {agg} ({ {'SUM':'қосынды','MAX':'ең үлкен мән','MIN':'ең кіші мән'}[fn] }). ${agg}\\cdot{B1} = {res}$.", sec="i6", t="Электрондық кестелер", d="A")

# ------------------------------------------------------------ conceptual pools (10 each, one per variant)

def P(q, a, *w, x=""): return (q, a, list(w), x)

HW = [
    P("Деректерді өңдейтін және компьютердің барлық құрылғыларының жұмысын басқаратын құрылғы:", "Процессор", "Жедел жады", "Қатқыл диск", "Монитор", x="Процессор (CPU) — командаларды орындайтын және есептеулер жүргізетін негізгі құрылғы."),
    P("Компьютер өшірілгенде ондағы ақпарат жойылатын жады:", "Жедел жады (RAM)", "Тұрақты жады (ROM)", "SSD-диск", "Флеш-жады", x="Жедел жады энергияға тәуелді: қуат өшсе, деректер жоғалады."),
    P("Енгізу құрылғысын көрсетіңіз:", "Пернетақта", "Принтер", "Монитор", "Колонкалар", x="Пернетақта ақпаратты компьютерге енгізеді; қалғандары — шығару құрылғылары."),
    P("Шығару құрылғысын көрсетіңіз:", "Принтер", "Сканер", "Микрофон", "Тінтуір", x="Принтер ақпаратты қағазға шығарады; сканер, микрофон, тінтуір — енгізу құрылғылары."),
    P("Процессордың тактілік жиілігі қандай бірлікпен өлшенеді?", "Гигагерц (ГГц)", "Гигабайт (Гбайт)", "Бит/секунд", "Пиксель", x="Тактілік жиілік — секундтағы такт саны, герцпен өлшенеді."),
    P("Компьютердің негізгі құрылғыларын бір-бірімен байланыстыратын плата:", "Аналық (жүйелік) плата", "Бейнекарта", "Желілік карта", "Дыбыс картасы", x="Процессор, жады, кеңейту карталары аналық платаға орнатылады."),
    P("Ақпаратты ұзақ уақыт сақтауға арналған құрылғы:", "SSD-диск", "Жедел жады", "Кэш-жады", "Процессор регистрі", x="SSD — энергияға тәуелсіз сыртқы жады; қалғандары уақытша жады."),
    P("Процессор мен жедел жады арасындағы жылдамдық айырмасын азайтатын шағын әрі жылдам жады:", "Кэш-жады", "BIOS", "Қатқыл диск", "Флеш-жады", x="Кэш жиі қолданылатын деректерді процессорға жақын сақтайды."),
    P("Компьютер қосылғанда құрылғыларды тексеріп, операциялық жүйені жүктеуді бастайтын, тұрақты жадта сақталған программа:", "BIOS (UEFI)", "Драйвер", "Браузер", "Антивирус", x="BIOS/UEFI аналық платадағы тұрақты жадта сақталады."),
    P("Программа мен деректер бір жадта сақталуы тиіс деген қағиданы ұсынған ғалым:", "Джон фон Нейман", "Чарльз Бэббидж", "Алан Тьюринг", "Блез Паскаль", x="Фон Нейман қағидалары (1945) қазіргі компьютерлер архитектурасының негізі."),
]
NET = [
    P("Бір ғимарат немесе мекеме ішіндегі компьютерлерді біріктіретін желі:", "Жергілікті желі (LAN)", "Ғаламдық желі (WAN)", "Аймақтық желі (MAN)", "Спутниктік желі", x="LAN шағын аумақты қамтиды."),
    P("IPv4 мекенжайының ұзындығы:", "32 бит", "8 бит", "64 бит", "128 бит", x="IPv4 — нүктемен бөлінген 4 октет, әрқайсысы 8 бит: 4·8 = 32 бит."),
    P("Домендік атауды IP-мекенжайға түрлендіретін жүйе:", "DNS", "HTTP", "FTP", "SMTP", x="DNS (Domain Name System) — домендік атаулар жүйесі."),
    P("Веб-беттерді шифрланған түрде жіберетін хаттама:", "HTTPS", "HTTP", "FTP", "POP3", x="HTTPS — TLS шифрлауымен жұмыс істейтін HTTP."),
    P("Электрондық хаттарды жіберуге арналған хаттама:", "SMTP", "DNS", "FTP", "HTTP", x="SMTP хат жібереді; POP3/IMAP хат қабылдайды."),
    P("Барлық компьютер бір орталық құрылғыға (коммутаторға) қосылатын желі топологиясы:", "Жұлдыз", "Шина", "Сақина", "Толық байланысты", x="«Жұлдыз» топологиясында әр түйін орталыққа жеке кабельмен қосылады."),
    P("Деректерді беру жылдамдығының өлшем бірлігі:", "бит/с", "Гц", "байт", "пиксель", x="Беру жылдамдығы секундына берілетін бит санымен өлшенеді."),
    P("Деректер пакетін мекенжайына қарай бір желіден басқа желіге бағыттайтын құрылғы:", "Маршрутизатор (роутер)", "Коммутатор", "Концентратор", "Қайталағыш", x="Маршрутизатор желілер арасында маршрут таңдайды."),
    P("IPv6 мекенжайының ұзындығы:", "128 бит", "32 бит", "64 бит", "256 бит", x="IPv6 мекенжайы 128 биттен тұрады."),
    P("Желілік адаптердің өндірушісі берген бірегей физикалық мекенжайы:", "MAC-мекенжай", "IP-мекенжай", "URL", "DNS-атау", x="MAC-мекенжай 48 биттен тұрады және құрылғыға тіркеледі."),
]
SW = [
    P("Компьютер ресурстарын басқаратын және пайдаланушы мен аппараттық құралдар арасындағы байланысты қамтамасыз ететін программалар кешені:", "Операциялық жүйе", "Мәтіндік редактор", "Браузер", "Компилятор", x="ОЖ — жүйелік программалық қамтамасыз етудің негізі."),
    P("Операциялық жүйені көрсетіңіз:", "Linux", "Python", "Excel", "Chrome", x="Linux — ОЖ; Python — программалау тілі, Excel — электрондық кесте, Chrome — браузер."),
    P("Қолданбалы программаны көрсетіңіз:", "Мәтіндік редактор", "Драйвер", "BIOS", "Операциялық жүйе", x="Қолданбалы программа пайдаланушының нақты міндетін шешеді."),
    P("Құрылғының операциялық жүйемен жұмысын қамтамасыз ететін программа:", "Драйвер", "Архиватор", "Браузер", "Графикалық редактор", x="Драйвер ОЖ мен нақты құрылғы арасында «аудармашы» қызметін атқарады."),
    P("Программаның бастапқы мәтінін орындалар алдында толығымен машиналық кодқа аударатын программа:", "Компилятор", "Интерпретатор", "Мәтіндік редактор", "Архиватор", x="Компилятор бүкіл программаны алдын ала аударады."),
    P("Программаны жол-жолымен аударып, бірден орындайтын программа:", "Интерпретатор", "Компилятор", "Драйвер", "Архиватор", x="Python программалары әдетте интерпретатор арқылы орындалады."),
    P("Файлдарды сығып, олардың көлемін азайтатын программа:", "Архиватор", "Антивирус", "Драйвер", "Браузер", x="Архиваторлар (ZIP, 7-Zip, RAR) деректерді сығады."),
    P("Бастапқы коды ашық, еркін таратылатын операциялық жүйе:", "Linux", "Windows", "macOS", "iOS", x="Linux ядросы ашық лицензиямен таратылады."),
    P("Файл атауындағы нүктеден кейінгі, файл түрін көрсететін бөлігі:", "Кеңейтілім", "Каталог", "Жол (путь)", "Атрибут", x="Мысалы, report.docx файлының кеңейтілімі — docx."),
    P("Файлдардың тасымалдағышта орналасуы мен атаулары ұйымдастырылатын тәртіп:", "Файлдық жүйе", "Драйвер", "Кэш", "Регистр", x="Мысалы: NTFS, FAT32, ext4 — файлдық жүйелер."),
]
SQL = [
    P("Реляциялық деректер базасында ақпарат қандай түрде сақталады?", "Өзара байланысқан кестелер түрінде", "Ағаш тәрізді иерархия түрінде", "Бір ғана мәтіндік файл түрінде", "Граф түрінде", x="Реляциялық модельде деректер кестелерде (қатынастарда) сақталады."),
    P("Кестедегі әр жазбаны бірегей анықтайтын өріс:", "Бастапқы кілт (Primary Key)", "Сыртқы кілт (Foreign Key)", "Жазба", "Сұраныс", x="Бастапқы кілт мәндері қайталанбайды және бос болмайды."),
    P("Басқа кестенің бастапқы кілтіне сілтейтін өріс:", "Сыртқы кілт (Foreign Key)", "Бастапқы кілт (Primary Key)", "Индекс", "Есептелетін өріс", x="Сыртқы кілт кестелер арасында байланыс орнатады."),
    P("Кестеден деректерді таңдап алатын SQL командасы:", "SELECT", "INSERT", "UPDATE", "DELETE", x="SELECT — деректерді оқу (таңдау) командасы."),
    P("Кестеге жаңа жазба қосатын SQL командасы:", "INSERT", "SELECT", "UPDATE", "DROP", x="INSERT INTO ... VALUES (...) жаңа жол қосады."),
    P("Бар жазбадағы мәнді өзгертетін SQL командасы:", "UPDATE", "INSERT", "SELECT", "CREATE", x="UPDATE ... SET ... WHERE ... бар жазбаларды өзгертеді."),
    P("Сұраныс нәтижесін сұрыптайтын SQL бөлігі:", "ORDER BY", "GROUP BY", "WHERE", "FROM", x="ORDER BY өрісі ASC (өсу) не DESC (кему) бойынша сұрыптайды."),
    P("Жазбаларды шарт бойынша сүзетін SQL бөлігі:", "WHERE", "FROM", "ORDER BY", "SELECT", x="WHERE шартын қанағаттандыратын жолдар ғана таңдалады."),
    P("Реляциялық кестенің бір жолы қалай аталады?", "Жазба", "Өріс", "Кілт", "Домен", x="Жол — жазба (record), баған — өріс (field)."),
    P("Деректер базасын басқару жүйесін (ДББЖ) көрсетіңіз:", "MySQL", "Python", "HTML", "Photoshop", x="MySQL, PostgreSQL, SQLite — ДББЖ мысалдары."),
]
WEB = [
    P("Веб-беттің құрылымын сипаттайтын белгілеу тілі:", "HTML", "CSS", "Python", "SQL", x="HTML (HyperText Markup Language) — гипермәтінді белгілеу тілі."),
    P("Веб-беттің сыртқы көрінісін (түсін, қаріпін, орналасуын) сипаттайтын тіл:", "CSS", "HTML", "SQL", "Python", x="CSS — каскадты стиль кестелері."),
    P("Гиперсілтеме жасайтын HTML тегі:", "&lt;a&gt;", "&lt;p&gt;", "&lt;img&gt;", "&lt;h1&gt;", x="&lt;a href=\"...\"&gt; — сілтеме тегі."),
    P("Бетке сурет кірістіретін HTML тегі:", "&lt;img&gt;", "&lt;a&gt;", "&lt;src&gt;", "&lt;pic&gt;", x="&lt;img src=\"cat.png\"&gt; — сурет тегі; src — атрибут."),
    P("Ең үлкен деңгейдегі тақырыпты белгілейтін тег:", "&lt;h1&gt;", "&lt;h6&gt;", "&lt;head&gt;", "&lt;title&gt;", x="&lt;h1&gt;…&lt;h6&gt; — тақырыптар, h1 — ең маңыздысы."),
    P("Нөмірленген тізімді жасайтын тег:", "&lt;ol&gt;", "&lt;ul&gt;", "&lt;li&gt;", "&lt;table&gt;", x="ol — ordered list; ul — маркерлі тізім; li — тізім элементі."),
    P("HTML кестесінің бір жолын жасайтын тег:", "&lt;tr&gt;", "&lt;td&gt;", "&lt;th&gt;", "&lt;table&gt;", x="tr — жол, td — ұяшық, th — тақырып ұяшығы."),
    P("CSS-те мәтін түсін өзгертетін қасиет:", "color", "background-color", "font-size", "text-align", x="color мәтін түсін, background-color фон түсін береді."),
    P("Беттің браузер қойындысында көрсетілетін атауын беретін тег:", "&lt;title&gt;", "&lt;h1&gt;", "&lt;body&gt;", "&lt;meta&gt;", x="&lt;title&gt; тегі &lt;head&gt; ішінде орналасады."),
    P("HTML-де абзацты (азат жолды) белгілейтін тег:", "&lt;p&gt;", "&lt;br&gt;", "&lt;span&gt;", "&lt;hr&gt;", x="&lt;p&gt; — paragraph; &lt;br&gt; — жол ауыстыру."),
]
SEC_IT = [
    P("Пайдаланушыға білдірмей өзін-өзі көшіріп таратып, зиян келтіретін программа:", "Компьютерлік вирус", "Драйвер", "Утилита", "Архиватор", x="Вирус — зиянды программаның бір түрі."),
    P("Жалған хат немесе жалған сайт арқылы құпиясөз бен жеке деректерді ұрлау әдісі:", "Фишинг", "Шифрлау", "Резервтік көшіру", "Сығу", x="Фишингтен сақтану үшін сілтеме мекенжайын тексеру керек."),
    P("Желі трафигін бақылап, рұқсатсыз кіруден қорғайтын құрал:", "Желіаралық экран (брандмауэр)", "Архиватор", "Драйвер", "Мәтіндік редактор", x="Брандмауэр (firewall) кіріс/шығыс қосылымдарды ережелер бойынша сүзеді."),
    P("Құпиясөзден бөлек SMS-кодпен де тұлғаны растау:", "Екі факторлы аутентификация", "Шифрлау", "Фишинг", "Архивтеу", x="Екі түрлі фактор аккаунт қауіпсіздігін арттырады."),
    P("Ақпаратты кілтсіз оқуға болмайтын түрге түрлендіру:", "Шифрлау", "Архивтеу", "Форматтау", "Сұрыптау", x="Шифрлау деректердің құпиялылығын қамтамасыз етеді."),
    P("3D модельдің бетін құрайтын ең қарапайым жазық элемент:", "Полигон", "Пиксель", "Кадр", "Шрифт", x="3D модельдер полигондық тор (mesh) арқылы құрылады."),
    P("Сандық 3D модельді нақты физикалық затқа айналдыратын құрылғы:", "3D-принтер", "Сканер", "Плоттер", "Проектор", x="3D-принтер затты қабат-қабатымен жасайды."),
    P("Стартапты бастапқы кезеңде жеке қаржысымен қолдайтын инвестор:", "Бизнес-періште", "Салық инспекторы", "Банк кассирі", "Аудитор", x="Бизнес-періштелер жобаның ең ерте кезеңіне инвестиция салады."),
    P("Деректерді интернет арқылы қашықтағы серверлерде сақтау және өңдеу технологиясы:", "Бұлтты технологиялар", "Жергілікті желі", "BIOS", "Флеш-жады", x="Мысалы: Google Drive, iCloud — бұлтты қызметтер."),
    P("Электрондық кестеде формуланы көшіргенде өзгермейтін ұяшық сілтемесі:", "<code>$A$1</code>", "<code>A1</code>", "<code>A$1</code>", "<code>$A1</code>", x="<code>$A$1</code> — абсолютті сілтеме; <code>A$1</code> мен <code>$A1</code> — аралас сілтемелер."),
]

def pool_q(pool, sec, t, d):
    def f(r, v):
        q, a, w, x = pool[(v - 1) % 10]
        return single(r, a, w, q=q, x=x, sec=sec, t=t, d=d)
    return f

SINGLES = [s_bin2dec, s_dec2hex, s_binsum, s_textsize, s_alpha, s_image, s_logic, s_truth,
           s_arith, s_for, s_slice, s_list, s_func, s_rec, s_while, s_nested, s_net, s_bubble, s_sheet,
           pool_q(HW, "i1", "Компьютер құрылғылары", "A"), pool_q(NET, "i1", "Компьютерлік желілер", "A"),
           pool_q(SW, "i4", "Программалық қамтамасыз ету", "A"), pool_q(SQL, "i5", "Деректер базасы және SQL", "A"),
           pool_q(WEB, "i6", "Веб-жобалау: HTML және CSS", "A"), pool_q(SEC_IT, "i6", "Ақпараттық қауіпсіздік және заманауи технологиялар", "B")]
# SEC_IT mixes security (i1) and modern tech (i6); filed under i6 topic.
assert len(SINGLES) == 25

# ------------------------------------------------------------ context

NAMES = ["Айгерім", "Нұрлан", "Дана", "Ерасыл", "Аружан", "Темірлан", "Мадина", "Санжар", "Әсел", "Бекзат", "Жансая", "Арман", "Томирис", "Дінмұхамед", "Камила", "Алихан"]
CITIES = ["Астана", "Алматы", "Шымкент"]

def ctx_sql(r, v):
    while True:
        names = r.sample(NAMES, 8)
        scores = r.sample(range(55, 100), 8)
        rows = [(i + 1, names[i], r.choice(["11A", "11B"]), scores[i], r.choice(CITIES)) for i in range(8)]
        cls_b = [x[3] for x in rows if x[2] == "11B"]
        if 3 <= len(cls_b) <= 5 and sum(cls_b) * 10 % len(cls_b) == 0 and sum(1 for x in rows if x[4] == "Астана") >= 2:
            break
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, class TEXT, score INTEGER, city TEXT)")
    db.executemany("INSERT INTO students VALUES (?,?,?,?,?)", rows)
    one = lambda sql: db.execute(sql).fetchone()[0]
    X = r.choice([70, 75, 80])
    qs = []
    sql1 = "SELECT COUNT(*) FROM students WHERE class = '11A';"
    a1 = one(sql1)
    qs.append(single(r, str(a1), [str(t) for t in [8 - a1, a1 + 1, a1 - 1 if a1 > 1 else a1 + 2, 8]], q="Сұраныс қандай нәтиже береді?", c=sql1,
        x=f"11A сыныбындағы жазбалар саны: {a1}.", d="A", t="SQL: SELECT, WHERE"))
    sql2 = "SELECT name FROM students WHERE score = (SELECT MAX(score) FROM students);"
    a2 = one(sql2); srt = sorted(rows, key=lambda x: -x[3])
    qs.append(single(r, a2, [srt[1][1], srt[-1][1], srt[2][1]], q="Сұраныс нәтижесінде қай оқушының аты шығады?", c=sql2,
        x=f"Ең жоғары балл — {srt[0][3]}, ол {a2} есімді оқушыға тиесілі.", d="A", t="SQL: SELECT, WHERE"))
    sql3 = f"SELECT COUNT(*) FROM students WHERE score >= {X} AND city = 'Астана';"
    a3 = one(sql3); a3_or = db.execute(f"SELECT COUNT(*) FROM students WHERE score >= {X} OR city = 'Астана'").fetchone()[0]
    qs.append(single(r, str(a3), [str(t) for t in [a3_or, a3 + 1, a3 + 2 if a3 + 2 != a3_or else a3 + 3, sum(1 for x in rows if x[4] == "Астана")]], q="Сұраныс қандай нәтиже береді?", c=sql3,
        x=f"Екі шарт та (AND) орындалатын жолдар: {a3}. OR болса, нәтиже {a3_or} болар еді.", d="B", t="SQL: SELECT, WHERE"))
    sql4 = "SELECT name FROM students ORDER BY score ASC;"
    order = [x[0] for x in db.execute(sql4).fetchall()]
    qs.append(single(r, order[2], [order[0], order[-3], order[-1]], q="Сұраныс нәтижесінде үшінші жолда қай оқушының аты тұрады?", c=sql4,
        x=f"ASC — өсу реті. Реттелген тізім: {', '.join(order)}. Үшінші — {order[2]}.", d="B", t="SQL: ORDER BY"))
    sql5 = "SELECT AVG(score) FROM students WHERE class = '11B';"
    a5 = one(sql5); avg_all = one("SELECT AVG(score) FROM students")
    qs.append(single(r, dec_txt(a5, 1), [dec_txt(avg_all, 1) if abs(avg_all - a5) > .05 else dec_txt(a5 + 2, 1), dec_txt(a5 + 1, 1), dec_txt(sum(cls_b), 1), dec_txt(a5 - 1.5, 1)],
        q="Сұраныс қандай нәтиже береді?", c=sql5, x=f"11B оқушыларының баллдары: {', '.join(map(str, cls_b))}. Орташа мәні: {dec_txt(a5,1)}.", d="C", t="SQL: агрегаттық функциялар"))
    text = "Мектептің деректер базасында <b>students</b> кестесі бар (id — бастапқы кілт). Кестенің мазмұны төменде берілген. Кесте бойынша 5 сұраққа жауап беріңіз."
    table = [["id", "name", "class", "score", "city"]] + [list(map(str, x)) for x in rows]
    return text, table, None, qs

PROGS = [
    ("n = int(input())\ns = 0\nk = 0\nwhile n > 0:\n    d = n % 10\n    if d % 2 == 0:\n        s += d\n    else:\n        k += 1\n    n = n // 10\nprint(s, k)",
     "Санның жұп цифрларының қосындысын және тақ цифрларының санын", ["Санның барлық цифрларының қосындысын және цифрлар санын", "Санның жұп цифрларының санын және тақ цифрларының қосындысын", "Санның соңғы цифрын және цифрлар санын"],
     lambda: [str(x) for x in range(1000, 99999, 37)]),
    ("n = int(input())\nc = 0\nfor i in range(1, n + 1):\n    if n % i == 0:\n        c += 1\nprint(c)",
     "Санның бөлгіштерінің санын", ["Санның жай бөлгіштерінің қосындысын", "1-ден n-ге дейінгі жұп сандар санын", "Санның цифрлар санын"], lambda: [str(x) for x in range(2, 101)]),
    ("n = int(input())\nk = 0\nwhile n != 1:\n    if n % 2 == 0:\n        n = n // 2\n    else:\n        n = 3 * n + 1\n    k += 1\nprint(k)",
     "Сан 1-ге айналғанша орындалған қадамдар санын (Коллатц тізбегі)", ["Санның екілік жазбасындағы цифрлар санын", "Санның 2-ге бөлінетін рет санын", "Санның бөлгіштерінің санын"], lambda: [str(x) for x in range(2, 60)]),
    ("n = int(input())\nr = 0\nwhile n > 0:\n    r = r * 10 + n % 10\n    n = n // 10\nprint(r)",
     "Санның цифрларын кері ретпен жазғандағы санды", ["Санның цифрларының қосындысын", "Санның 10-ға бөлгендегі қалдығын", "Санның цифрлар санын"], lambda: [str(x) for x in range(100, 1000, 7)]),
    ("n = int(input())\ni = 1\nwhile i * i <= n:\n    i += 1\nprint(i - 1)",
     "Квадраты n-нен аспайтын ең үлкен натурал санды", ["n санының квадратын", "n-нен кіші жұп сандар санын", "n санының ең үлкен бөлгішін"], lambda: [str(x) for x in range(1, 200, 3)]),
]

def ctx_py(r, v):
    code, desc, wrong_desc, gen_inputs = PROGS[(v // 2 - 1) % 5]
    inputs = gen_inputs()
    outs = {i: run(code, i) for i in inputs}
    i1, i2 = r.sample(inputs, 2)
    while outs[i1] == outs[i2]: i2 = r.choice(inputs)
    qs = []
    def alt_out(o):
        parts = o.split()
        nums = [int(p) for p in parts]
        c = []
        for d in [1, -1, 2, 3]:
            c.append(" ".join(str(n + d) for n in nums) if len(nums) == 1 else f"{nums[0]+d} {nums[1]}")
        if len(nums) == 2: c.insert(0, f"{nums[1]} {nums[0]}")
        return [bt(x) for x in c if x != o]
    qs.append(single(r, bt(outs[i1]), alt_out(outs[i1]), q=f"Енгізілген мән {i1} болса, экранға не шығады?", x=f"Программаны {i1} үшін қадамдап орындасақ, нәтиже: {outs[i1]}.", d="A", t="Программаны талдау"))
    qs.append(single(r, bt(outs[i2]), alt_out(outs[i2]), q=f"Енгізілген мән {i2} болса, экранға не шығады?", x=f"Программаны {i2} үшін орындағанда нәтиже: {outs[i2]}.", d="A", t="Программаны талдау"))
    qs.append(single(r, desc, wrong_desc, q="Программа нені есептейді?", x=f"Программа {desc[0].lower()+desc[1:]} шығарады.", d="B", t="Алгоритмдерді талдау"))
    # which input gives target
    target_in = r.choice([i for i in inputs if i not in (i1, i2)])
    tgt = outs[target_in]
    others = [i for i in inputs if outs[i] != tgt]
    wr = r.sample(others, 3)
    qs.append(single(r, target_in, wr, q=f"Қай енгізілген мәнде экранға {tgt} шығады?", x=f"Әр нұсқаны тексереміз: тек {target_in} үшін нәтиже {tgt}.", d="B", t="Программаны талдау"))
    rng_in = list(range(10, 31)) if v // 2 - 1 != 3 else list(range(100, 200))
    if v // 2 - 1 == 0: rng_in = list(range(10, 51))
    val_counts = {}
    for x in rng_in:
        val_counts.setdefault(run(code, x), []).append(x)
    key = max(val_counts, key=lambda k: (len(val_counts[k]), k))
    cnt = len(val_counts[key])
    qs.append(single(r, str(cnt), [str(cnt + 1), str(cnt - 1), str(cnt + 2)], q=f"{rng_in[0]}-ден {rng_in[-1]}-ге дейінгі (қоса алғанда) бүтін сандардың нешеуін енгізгенде экранға {key} шығады?",
        x=f"Аралықтағы әр санды тексергенде {key} нәтижесін {cnt} сан береді: {', '.join(map(str, val_counts[key][:12]))}{'…' if cnt > 12 else ''}.", d="C", t="Программаны талдау"))
    text = "Төмендегі Python программасы пернетақтадан бүтін сан енгізіп, оны өңдейді. Программаны талдап, 5 сұраққа жауап беріңіз."
    return text, None, code, qs

# ------------------------------------------------------------ multi

def mu_bases(r, v):
    n = r.randint(40, 250)
    good = [m(f"{bin(n)[2:]}_2"), m(f"{oct(n)[2:]}_8"), m(f"\\mathrm{{{format(n,'X')}}}_{{16}}")]
    k = r.choice([1, 2, 3])
    bad = [m(f"{bin(n+1)[2:]}_2"), m(f"{oct(n-1)[2:]}_8"), m(f"\\mathrm{{{format(n+16,'X')}}}_{{16}}"), m(f"{bin(n)[2:][::-1]}_2") if bin(n)[2:][::-1] != bin(n)[2:] else m(f"{bin(n+2)[2:]}_2"), m(f"{n+1}_{{10}}"), m(f"{oct(n)[2:]}_{{16}}")]
    items = [(g, True) for g in r.sample(good, k)] + [(b, False) for b in r.sample(bad, 6 - k)]
    return multi(r, items, q=f"${n}_{{10}}$ санына тең сандарды таңдаңыз.", x=f"${n}_{{10}} = {bin(n)[2:]}_2 = {oct(n)[2:]}_8 = \\mathrm{{{format(n,'X')}}}_{{16}}$.", sec="i2", t="Санау жүйелері", d="A")

def mu_ip(r, v):
    def ok(): return ".".join(str(r.randint(0, 255)) for _ in range(4))
    bad = [lambda: f"{r.randint(256,320)}.{r.randint(0,255)}.{r.randint(0,255)}.{r.randint(0,255)}",
           lambda: f"{r.randint(1,255)}.{r.randint(0,255)}.{r.randint(0,255)}",
           lambda: f"{r.randint(1,255)}.{r.randint(0,255)}.{r.randint(0,255)}.{r.randint(0,255)}.{r.randint(0,255)}",
           lambda: f"{r.randint(1,255)}.{r.randint(0,255)}.-{r.randint(1,9)}.{r.randint(0,255)}",
           lambda: f"{r.randint(1,255)}.{r.randint(0,255)}.{r.randint(0,255)}.{r.randint(300,999)}",
           lambda: f"{r.randint(1,255)},{r.randint(0,255)},{r.randint(0,255)},{r.randint(0,255)}"]
    k = r.choice([2, 3])
    items = [(ok(), True) for _ in range(k)] + [(f(), False) for f in r.sample(bad, 6 - k)]
    return multi(r, items, q="Дұрыс жазылған IPv4 мекенжайларын таңдаңыз.", x="IPv4 мекенжайы нүктемен бөлінген төрт саннан тұрады, әр сан 0…255 аралығында.", sec="i1", t="IP-мекенжайлар", d="A")

def mu_pytrue(r, v):
    pool = []
    a, b = r.randint(7, 30), r.randint(2, 6)
    w = r.choice(["python", "kazakh", "qadam", "binary", "matrix"])
    for e in [f"{a} // {b} == {a//b}", f"{a} // {b} == {a//b + 1}", f"{a} % {b} == {a % b}", f"{a} % {b} == {(a % b) + 1}",
              f"2 ** {b} > {2**b}", f"2 ** {b} >= {2**b}", f"len('{w}') == {len(w)}", f"len('{w}') == {len(w)+1}",
              f"'{w[:2]}' * 2 == '{w[:2]*2}'", f"not ({a} > {b})", f"{a} > {b} and {b} > {a}", f"{a} > {b} or {b} > {a}"]:
        pool.append((bt(e.replace("'", "\\text{'}").replace(" ", "\\ ")) if False else e, eval(e)))
    tr = [p for p in pool if p[1]]; fl = [p for p in pool if not p[1]]
    k = r.choice([2, 3])
    items = r.sample(tr, k) + r.sample(fl, 6 - k)
    items = [(f"<code>{t}</code>", c) for t, c in items]
    return multi(r, items, q="Python тілінде мәні <code>True</code> болатын өрнектерді таңдаңыз.", x="Әр өрнекті интерпретатордағыдай есептейміз: `//` — бүтін бөлу, `%` — қалдық, `**` — дәреже, `and` екі шарттың да орындалуын, `or` кемінде біреуін талап етеді.",
        sec="i3", t="Операторлар", d="B")

def mu_types(r, v):
    pool = ["7 / 7", "7 // 2", "int('5')", "len('abc')", "3.0", "'5'", "2 ** 3", "float(4)", "abs(-3)", "10 / 5", "5 % 2", "str(12)", "round(3.7)", "1.5 * 2"]
    vals = {e: type(eval(e)).__name__ for e in pool}
    ints = [e for e in pool if vals[e] == "int"]; non = [e for e in pool if vals[e] != "int"]
    k = r.choice([2, 3])
    items = [(f"<code>{e}</code>", True) for e in r.sample(ints, k)] + [(f"<code>{e}</code>", False) for e in r.sample(non, 6 - k)]
    return multi(r, items, q="Python тілінде нәтижесі <code>int</code> типті болатын өрнектерді таңдаңыз.",
        x="`/` әрқашан float береді (мысалы, 10 / 5 = 2.0); `//`, `%`, `len()`, `int()`, `round(x)` бүтін сан береді; тырнақшадағы мән — str.", sec="i3", t="Мәліметтер типтері", d="B")

def mu_logic(r, v):
    ex, f = OPS[(v + 2) % 10]
    combos = list(itertools.product([0, 1], repeat=3))
    for _ in range(100):
        sel = r.sample(combos, 6)
        k = sum(1 for c in sel if f(*c))
        if 1 <= k <= 3: break
    items = [(f"A = {A}, B = {B}, C = {C}", bool(f(A, B, C))) for A, B, C in sel]
    return multi(r, items, q=f"${ex}$ өрнегі ақиқат (1) болатын айнымалылар мәндерін таңдаңыз.", x="Әр жиынды өрнекке қойып тексереміз. " + LOGIC_NOTE, sec="i2", t="Логикалық өрнектер", d="C")

MULTIS = [mu_bases, mu_ip, mu_pytrue, mu_types, mu_logic]

# ------------------------------------------------------------ match

def ma_bin(r, v):
    a, b = r.sample(range(9, 120), 2)
    extra = [m(str(t)) for t in [a + 1, b - 1, a + b, b + 2, a - 2]]
    return match(r, [(m(f"{bin(a)[2:]}_2"), m(str(a))), (m(f"{bin(b)[2:]}_2"), m(str(b)))], extra,
        q="Екілік сан мен оған тең ондық санды сәйкестендіріңіз.", x=f"${bin(a)[2:]}_2 = {a}$, ${bin(b)[2:]}_2 = {b}$.", sec="i2", t="Санау жүйелері", d="A")

SQLCMD = [("SELECT", "Деректерді таңдау"), ("INSERT", "Жаңа жазба қосу"), ("UPDATE", "Жазбаны өзгерту"), ("DELETE", "Жазбаны жою"), ("CREATE TABLE", "Жаңа кесте құру"), ("DROP TABLE", "Кестені толық жою")]

def ma_sql(r, v):
    combos = list(itertools.combinations(SQLCMD, 2))
    first = list(combos[(v * 4) % len(combos)])
    rest = [x for x in SQLCMD if x not in first]; r.shuffle(rest)
    pairs = first + rest[:2]
    return match(r, [(f"<code>{c}</code>", p) for c, p in pairs[:2]], [p for _, p in pairs[2:]],
        q="SQL командасы мен оның қызметін сәйкестендіріңіз.", x="; ".join(f"{c} — {p.lower()}" for c, p in pairs[:2]) + ".", sec="i5", t="Деректер базасы және SQL", d="A")

def ma_units(r, v):
    k = [2, 3, 4][v % 3]; b = [3, 5, 6, 12, 7][v % 5]
    extra = [f"{t} бит" for t in [k * 1000 * 8, k * 1024, b * 1024, b * 4]]
    return match(r, [(f"{k} Кбайт", f"{k*1024*8} бит"), (f"{b} байт", f"{b*8} бит")], extra,
        q="Ақпарат көлемі мен оның биттегі мәнін сәйкестендіріңіз.", x=f"1 байт = 8 бит, 1 Кбайт = 1024 байт. {k} Кбайт = {k}·1024·8 = {k*8192} бит; {b} байт = {b*8} бит.", sec="i2", t="Ақпаратты өлшеу", d="B")

def ma_pyexpr(r, v):
    a, b = r.randint(10, 40), r.randint(3, 7)
    e1, e2 = f"{a} // {b} + {a} % {b}", f"{b} ** 2 - {a} // {b}"
    v1, v2 = eval(e1), eval(e2)
    if v1 == v2: return ma_pyexpr(r, v)
    extra = [m(str(t)) for t in [a // b, v1 + 1, v2 - 1, a % b, b * 2, v1 * 2]]
    return match(r, [(f"<code>{e1}</code>", m(str(v1))), (f"<code>{e2}</code>", m(str(v2)))], extra,
        q="Python өрнегі мен оның мәнін сәйкестендіріңіз.", x=f"`{e1}` = {a//b} + {a%b} = {v1}; `{e2}` = {b*b} − {a//b} = {v2}. Алдымен `**`, содан кейін `//`, `%`, соңында `+`, `−` орындалады.",
        sec="i3", t="Операторлар", d="C")

def ma_listslice(r, v):
    a = r.sample(range(1, 40), 7)
    e1 = f"a[{r.randint(1,2)}:{r.randint(4,6)}]"; e2 = r.choice(["a[::-2]", "a[-3:]", "a[::3]"])
    v1, v2 = eval(e1, {"a": a}), eval(e2, {"a": a})
    fmt = lambda L: "[" + ", ".join(map(str, L)) + "]"
    extra = [fmt(a[1:3]), fmt(a[::-1][:3]), fmt(a[::2]), fmt(a[:3]), fmt(a[-2:])]
    return match(r, [(f"<code>{e1}</code>", fmt(v1)), (f"<code>{e2}</code>", fmt(v2))], extra,
        q=f"<code>a = {fmt(a)}</code> тізімі берілген. Кесінді (срез) мен оның нәтижесін сәйкестендіріңіз.",
        x=f"`{e1}` → {fmt(v1)}; `{e2}` → {fmt(v2)}. Кесіндіде соңғы индекс кірмейді, теріс қадам тізімді соңынан бастап өтеді.", sec="i3", t="Тізімдер", d="C")

MATCHES = [ma_bin, ma_sql, ma_units, ma_pyexpr, ma_listslice]


def build(seed=2027):
    out, ctxs = [], []
    for v in range(1, 11):
        r = random.Random(seed * 100 + v)
        pos = 0
        for f in SINGLES:
            pos += 1; out.append(clean_q(dict(f(r, v), s="inf", v=v, pos=pos)))
        text, table, code, qs = ctx_sql(r, v) if v % 2 == 1 else ctx_py(r, v)
        cid = f"IC{v:02d}"
        ctxs.append(dict(id=cid, s="inf", text=text, table=table, code=code, v=v))
        for q in qs:
            pos += 1; out.append(clean_q(dict(q, s="inf", v=v, pos=pos, k="ctx", g=cid, sec="i5" if table else "i3")))
        for f in MULTIS:
            pos += 1; out.append(clean_q(dict(f(r, v), s="inf", v=v, pos=pos)))
        for f in MATCHES:
            pos += 1; out.append(clean_q(dict(f(r, v), s="inf", v=v, pos=pos)))
    return out, ctxs

if __name__ == "__main__":
    qs, cs = build(); print(len(qs), len(cs))
