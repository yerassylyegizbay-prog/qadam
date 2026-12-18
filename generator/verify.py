"""Independent re-check of the math bank: reads only bank.json text, re-solves with sympy / brute force."""
import json, re, sys
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

x, y = sp.symbols("x y")
T = standard_transformations + (implicit_multiplication_application, convert_xor)


def tex2py(s):
    s = s.replace("$", "").replace("\\displaystyle", "").replace("\\,dx", "").replace("\\,", "")
    s = s.replace("\\cdot", "*").replace("\\left", "").replace("\\right", "").replace("{,}", ".")
    s = re.sub(r"\^\{(\d+)\}", r"^(\1)", s)
    for _ in range(3):
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", s)
        s = re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    s = re.sub(r"\\log_\{(\d+)\}\(([^()]*)\)", r"log(\2,\1)", s)
    s = re.sub(r"\\(sin|cos) (\d+)\^\\circ", lambda m: f"{m.group(1)}(({m.group(2)})*pi/180)", s)
    s = s.replace("\\pi", "*pi").replace("^\\circ", "")
    s = re.sub(r"\^\{([^{}]*)\}", r"^(\1)", s)
    s = s.replace("{", "(").replace("}", ")")
    s = s.replace("\\le", "<=").replace("\\ge", ">=")
    return s.strip()


def val(opt):
    t = tex2py(opt)
    t = t.lstrip("*")
    return sp.nsimplify(parse_expr(t, transformations=T, local_dict={"x": x, "pi": sp.pi}))


def math_part(q):
    return re.findall(r"\$([^$]*)\$", q)


bad, checked = [], 0
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../site/bank.json"))
for q in d["questions"]:
    if q["s"] != "math": continue
    t, k = q["t"], q["k"]
    try:
        if k == "single":
            ans = q["o"][q["a"]]
            mp = math_part(q["q"])
            exp = None
            if t in ("Түбірлер", "Дәрежелер", "Тригонометрия"):
                exp = val(mp[0])
            elif t == "Квадрат теңдеулер":
                lhs = mp[0].split("=")[0]; exp = max(sp.solve(parse_expr(tex2py(lhs), transformations=T), x))
            elif t in ("Иррационал теңдеулер", "Көрсеткіштік теңдеулер", "Логарифмдік теңдеулер"):
                l, rr = mp[0].split("=")
                sol = [s for s in sp.solve(sp.Eq(parse_expr(tex2py(l), transformations=T), parse_expr(tex2py(rr), transformations=T)), x) if s.is_real]
                exp = sol[0] if len(sol) == 1 else ("multi", sol)
            elif t in ("Сызықтық теңсіздіктер", "Квадрат теңсіздіктер", "Көрсеткіштік және логарифмдік теңсіздіктер", "Сызықтық теңсіздіктер жүйесі"):
                body = mp[0]
                parts = re.findall(r"([^\\\\]+?)(\\le|<|>)\s*(-?\d+)", body.replace("\\begin{cases}", "").replace("\\end{cases}", "").replace("\\\\", "\\\\"))
                conds = []
                for seg in body.replace("\\begin{cases}", "").replace("\\end{cases}", "").split("\\\\"):
                    m = re.match(r"\s*(.+?)\s*(\\le|<|>|\\ge)\s*(.+)$", seg.strip())
                    if m:
                        conds.append((parse_expr(tex2py(m.group(1)), transformations=T), m.group(2), parse_expr(tex2py(m.group(3)), transformations=T)))
                def ok(n):
                    for L, op, R in conds:
                        lv = L.subs(x, n)
                        if not lv.is_real: return False
                        if any(a.is_Function and a.func == sp.log for a in [L]) or "log" in str(L):
                            arg = [a for a in sp.preorder_traversal(L) if isinstance(a, sp.log)]
                            if any(a.args[0].subs(x, n) <= 0 for a in arg): return False
                        lv = sp.N(lv); rv = sp.N(R.subs(x, n))
                        if op == "<" and not lv < rv: return False
                        if op == ">" and not lv > rv: return False
                        if op == "\\le" and not lv <= rv + 1e-9: return False
                        if op == "\\ge" and not lv >= rv - 1e-9: return False
                    return True
                sols = [n for n in range(-200, 201) if ok(n)]
                exp = min(sols) if t == "Сызықтық теңсіздіктер" else len(sols)
            elif t == "Туынды":
                f = parse_expr(tex2py(mp[0].split("=")[1]), transformations=T); x0 = int(re.search(r"f'\((-?\d+)\)", q["q"]).group(1))
                exp = sp.diff(f, x).subs(x, x0)
            elif t == "Алғашқы функция және интеграл":
                m = re.search(r"\\int_0\^\{(\d+)\} \((.*)\)", mp[0]); exp = sp.integrate(parse_expr(tex2py(m.group(2)), transformations=T), (x, 0, int(m.group(1))))
            elif t == "Туындының қолданылуы":
                f = parse_expr(tex2py(mp[0].split("=")[1]), transformations=T)
                crit = sp.solve(sp.diff(f, x), x); mins = [c for c in crit if sp.diff(f, x, 2).subs(x, c) > 0]; exp = f.subs(x, mins[0])
            elif t == "Сызықтық емес жүйелер":
                s_ = int(re.search(r"x \+ y = (-?\d+)", mp[0]).group(1)); p_ = int(re.search(r"xy = (-?\d+)", mp[0]).group(1))
                sols = sp.solve([x + y - s_, x * y - p_], [x, y]); exp = sp.simplify(sols[0][0] ** 2 + sols[0][1] ** 2)
            elif t == "Сызықтық жүйелер":
                rows = mp[-1].replace("\\begin{cases}", "").replace("\\end{cases}", "").split("\\\\")
                eqs = [sp.Eq(parse_expr(tex2py(r_.split("=")[0]), transformations=T, local_dict={"x": x, "y": y}), int(r_.split("=")[1])) for r_ in rows]
                so = sp.solve(eqs, [x, y]); exp = so[x] * so[y]
            elif t == "Арифметикалық прогрессия":
                a1, dd, n = map(int, re.findall(r"a_1 = (-?\d+)|d = (-?\d+)|a_\{(\d+)\}", q["q"]) and [re.search(r"a_1 = (-?\d+)", q["q"]).group(1), re.search(r"d = (-?\d+)", q["q"]).group(1), re.search(r"a_\{(\d+)\}", q["q"]).group(1)])
                exp = a1 + (n - 1) * dd
            elif t == "Геометриялық прогрессия":
                b1 = int(re.search(r"b_1 = (-?\d+)", q["q"]).group(1)); qq = int(re.search(r"q = (-?\d+)", q["q"]).group(1)); n = int(re.search(r"Алғашқы \$(\d+)\$", q["q"]).group(1))
                exp = sum(b1 * qq ** i for i in range(n))
            elif t == "Тригонометриялық теңдеулер":
                eq = mp[0]; l, rr = eq.split("=")
                fn = sp.sin if "sin" in l else sp.cos if "cos" in l else sp.tan
                rv = parse_expr(tex2py(rr), transformations=T)
                exp = sum(dg for dg in range(0, 360) if abs(sp.N(fn(dg * sp.pi / 180) - rv)) < 1e-9)
                ans = ans.replace("^\\circ", "")
            if exp is not None:
                checked += 1
                got = val(ans)
                if isinstance(exp, tuple) or sp.simplify(got - exp) != 0:
                    bad.append((q["id"], t, q["q"][:90], ans, exp))
        elif k == "multi" and t in ("Квадрат теңдеулер", "Модулі бар теңсіздіктер"):
            mp = math_part(q["q"])[0]
            if t == "Квадрат теңдеулер":
                roots = set(sp.solve(parse_expr(tex2py(mp.split("=")[0]), transformations=T), x))
                truth = [val(o) in roots for o in q["o"]]
            else:
                m = re.match(r"\|(.*)\| \\le (\d+)", mp); e = parse_expr(tex2py(m.group(1)), transformations=T)
                truth = [abs(e.subs(x, val(o))) <= int(m.group(2)) for o in q["o"]]
            checked += 1
            if [i for i, tv in enumerate(truth) if tv] != sorted(q["a"]):
                bad.append((q["id"], t, q["q"][:80], q["a"], truth))
    except Exception as ex:
        bad.append((q["id"], t, "EXC", repr(ex)[:120], q["q"][:80]))

print("checked", checked, "problems", len(bad))
for b in bad[:40]: print(b)
