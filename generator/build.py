import json, random, re, sys
from collections import Counter, defaultdict
from common import single, SRC, clean_q
import gen_math, gen_inf, hist_data


def hist(seed=2028):
    r = random.Random(seed)
    qs, ctxs = [], []
    # singles: assign to variants with quotas A5 B3 C2, spreading sections
    singles = []
    for i, (sec, t, d, q, a, w, x) in enumerate(hist_data.S):
        singles.append(dict(single(r, a, w, q=q, x=x, sec=sec, t=t, d=d), s="hist", hid=i))
    pool = singles[:]
    r.shuffle(pool)
    quota = {"A": 5, "B": 3, "C": 2}
    assigned = {v: [] for v in range(1, 11)}
    for d in ["C", "B", "A"]:
        items = [q for q in pool if q["d"] == d]
        items.sort(key=lambda q: q["sec"])
        v = 1
        for q in items:
            # find a variant with room, preferring one without this section yet
            cands = [u for u in range(1, 11) if sum(1 for z in assigned[u] if z["d"] == d) < quota[d]]
            if not cands:
                break
            best = min(cands, key=lambda u: (sum(1 for z in assigned[u] if z["sec"] == q["sec"]), len(assigned[u]), (u - v) % 10))
            assigned[best].append(q); q["v"] = best; v = best % 10 + 1
    # fill shortfalls with any remaining
    rest = [q for q in pool if "v" not in q]
    for u in range(1, 11):
        while len(assigned[u]) < 10 and rest:
            q = rest.pop(0); q["v"] = u; assigned[u].append(q)
    for q in rest:
        q["v"] = 0
    for u in range(1, 11):
        for i, q in enumerate(sorted(assigned[u], key=lambda z: z["sec"])):
            q["pos"] = i + 1
            qs.append(q)
    qs += [dict(q, pos=0) for q in rest]
    # contexts
    for ci, (sec, t, text, items) in enumerate(hist_data.C):
        v = ci + 1 if ci < 10 else ci - 9
        cid = f"HC{ci+1:02d}"
        ctxs.append(dict(id=cid, s="hist", text=text, v=v))
        base = 11 if ci < 10 else 16
        for j, (d, q, a, w, x) in enumerate(items):
            qs.append(dict(single(r, a, w, q=q, x=x, sec=sec, t=t, d=d), s="hist", v=v, pos=base + j, k="ctx", g=cid))
    return qs, ctxs


def main():
    mq, mc = gen_math.build()
    iq, ic = gen_inf.build()
    hq, hc = hist()
    allq = mq + iq + hq
    pref = {"math": "M", "inf": "I", "hist": "H"}
    for q in allq:
        q.setdefault("k", "single")
        q["src"] = SRC
        q["id"] = f"{pref[q['s']]}-{q['v']:02d}-{q['pos']:02d}" if q["v"] else f"{pref[q['s']]}-X-{q['hid']:03d}"
        q.pop("hid", None)
    # ---- validation
    errs = []
    ids = Counter(q["id"] for q in allq)
    errs += [f"dup id {k}" for k, c in ids.items() if c > 1]
    sig = Counter((q["s"], q["q"], json.dumps(q.get("o") or q.get("L"), ensure_ascii=False), q.get("c", ""), q.get("g", "")) for q in allq)
    errs += [f"dup question {k[1][:60]}" for k, c in sig.items() if c > 1]
    for q in allq:
        if q["k"] in ("single", "ctx"):
            if len(q["o"]) != 4 or len(set(q["o"])) != 4 or not (0 <= q["a"] < 4): errs.append(f"bad single {q['id']}")
        elif q["k"] == "multi":
            if len(q["o"]) != 6 or not (1 <= len(q["a"]) <= 3): errs.append(f"bad multi {q['id']}")
        elif q["k"] == "match":
            if len(q["L"]) != 2 or len(q["R"]) != 4 or len(set(q["R"])) != 4 or q["a"][0] == q["a"][1]: errs.append(f"bad match {q['id']}")
        for fld in [q["q"]] + q.get("o", []) + q.get("R", []) + q.get("L", []):
            fld = re.sub(r"<code>.*?</code>", "", fld)
            if fld.count("$") % 2: errs.append(f"odd $ {q['id']}: {fld[:50]}")
            for mth in re.findall(r"\$([^$]*)\$", fld):
                if re.search(r"<[A-Za-z/]", mth): errs.append(f"html-ish < in math {q['id']}")
    per = defaultdict(Counter)
    for q in allq:
        if q["v"]:
            per[(q["s"], q["v"])][q["k"]] += 1
    for (s, v), c in sorted(per.items()):
        tot = sum(c.values())
        exp = 20 if s == "hist" else 40
        if tot != exp: errs.append(f"{s} v{v}: {tot} questions {dict(c)}")
    if errs:
        print("\n".join(errs[:50])); print("ERRORS", len(errs))
    diff = defaultdict(Counter)
    for q in allq:
        if q["v"]: diff[q["s"]][q["d"]] += 1
    print({s: dict(c) for s, c in diff.items()}, "total", len(allq), "extra", sum(1 for q in allq if not q["v"]))
    data = dict(questions=allq, contexts=mc + ic + hc,
                sections=dict(math=gen_math.SEC, inf=gen_inf.SEC, hist=hist_data.SEC), version="2026-12", spec="ҰБТ-2026 форматы")
    out = sys.argv[1] if len(sys.argv) > 1 else "../site/bank.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote", out)
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
