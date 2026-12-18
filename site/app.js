/* Qadam ENT — ҰБТ-ға дайындық платформасы (прототип). Plain script, no build step. */
(function () {
"use strict";

// ------------------------------------------------------------------ config
const CONFIG = {
  fullMinutes: 210,                    // Толық сынақ уақыты (3 пән, 100 тапсырма)
  subjMinutes: { math: 80, inf: 80, hist: 40 },
  perQuestionMin: 2,                   // тақырыптық тест: 1 тапсырмаға 2 минут
  intervals: [0, 1, 2, 4, 7, 15],      // аралықты қайталау (күн), Leitner қораптары 1..5
  dailyGoalDefault: 30,
};
const SUBJ = {
  math: { name: "Математика", max: 50, n: 40, color: "#2f6bff", short: "Мат" },
  hist: { name: "Қазақстан тарихы", max: 20, n: 20, color: "#c2410c", short: "Тарих" },
  inf: { name: "Информатика", max: 50, n: 40, color: "#0e9f6e", short: "Инф" },
};
const ORDER = ["hist", "math", "inf"];
const KIND = { single: "Бір дұрыс жауап", ctx: "Мәнмәтін бойынша тапсырма", multi: "Бір немесе бірнеше дұрыс жауап", match: "Сәйкестікті анықтау" };
const DIFF = { A: "A — Базалық", B: "B — Орташа", C: "C — Жоғары" };
const LET = "ABCDEF";

let BANK = null, CONTENT = null, Q = {}, CTX = {};
let S = null;            // persisted state
let EX = null;           // running exam
let DB = null, UID = null, USER = null, SAMPLE = null;
let boardCache = null;

// ------------------------------------------------------------------ utils
const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const ticks = (s) => String(s).replace(/`([^`]+)`/g, (_, c) => "<code>" + esc(c) + "</code>");
const today = () => { const d = new Date(); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); };
const dayKey = (t) => { const d = new Date(t); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); };
const weekKey = (t) => { const d = new Date(t); const day = (d.getDay() + 6) % 7; d.setDate(d.getDate() - day); return "W" + dayKey(d); };
const monthKey = (t) => { const d = new Date(t); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0"); };
const pct = (a, b) => (b ? Math.round((a / b) * 100) : 0);
const MON = ["қаң", "ақп", "нау", "сәу", "мам", "мау", "шіл", "там", "қыр", "қаз", "қар", "жел"];
const WD = ["Жс", "Дс", "Сс", "Ср", "Бс", "Жм", "Сн"];
const fmtDate = (t) => { const d = new Date(t); return d.getDate() + " " + MON[d.getMonth()] + " " + d.getFullYear(); };
const fmtTime = (sec) => { sec = Math.max(0, Math.floor(sec)); const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60; return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0"); };
const shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
function math(el) {
  if (!el) return;
  if (window.renderMathInElement) {
    try { window.renderMathInElement(el, { delimiters: [{ left: "$", right: "$", display: false }], throwOnError: false }); } catch (e) {}
  }
}
function toast(t) { const d = document.createElement("div"); d.className = "toast"; d.textContent = t; document.body.appendChild(d); setTimeout(() => d.remove(), 2600); }
function svgIcon(p) { return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`; }

// ------------------------------------------------------------------ state
const LS = "qadam.v1";
function blank() {
  return { v: 1, upd: 0, profile: null, attempts: [], qs: {}, act: {}, lessons: {}, ach: {}, xp: 0, live: null, lastLesson: null };
}
function loadLocal() {
  try { const t = localStorage.getItem(LS); if (t) return Object.assign(blank(), JSON.parse(t)); } catch (e) {}
  return blank();
}
let saveTimer = null;
function save(remote = true) {
  S.upd = Date.now();
  try { localStorage.setItem(LS, JSON.stringify(S)); } catch (e) {}
  if (remote && DB && UID) { clearTimeout(saveTimer); saveTimer = setTimeout(pushCore, 1200); }
}
async function pushCore() {
  if (!DB || !UID) return;
  try {
    const core = { upd: S.upd, profile: S.profile, qs: S.qs, act: S.act, lessons: S.lessons, ach: S.ach, xp: S.xp, lastLesson: S.lastLesson };
    await DB.doc(`data/users/${UID}/core`).set(core);
  } catch (e) { console.warn("core save", e); }
}
async function pushAttempt(a) {
  if (!DB || !UID) return;
  try { await DB.doc(`data/users/${UID}/lists/attempts/${a.id}`).set(a); } catch (e) { console.warn("attempt save", e); }
}

// ------------------------------------------------------------------ question helpers
function maxPts(q) { return q.k === "multi" || q.k === "match" ? 2 : 1; }
function scoreQ(q, r) {
  if (r == null) return 0;
  if (q.k === "single" || q.k === "ctx") return r === q.a ? 1 : 0;
  if (q.k === "multi") {
    const sel = new Set(r), cor = new Set(q.a);
    if (!sel.size) return 0;
    let miss = 0, extra = 0;
    cor.forEach((i) => { if (!sel.has(i)) miss++; });
    sel.forEach((i) => { if (!cor.has(i)) extra++; });
    const err = miss + extra;
    return err === 0 ? 2 : err === 1 ? 1 : 0;
  }
  if (q.k === "match") {
    let ok = 0; q.a.forEach((v, i) => { if (r[i] === v) ok++; });
    return ok === 2 ? 2 : ok === 1 ? 1 : 0;
  }
  return 0;
}
function answered(q, r) {
  if (r == null) return false;
  if (q.k === "multi") return r.length > 0;
  if (q.k === "match") return r.some((x) => x != null);
  return true;
}
function topicsOf(subj) {
  const m = new Map();
  BANK.questions.forEach((q) => { if (q.s === subj) { const k = q.sec + "|" + q.t; if (!m.has(k)) m.set(k, { sec: q.sec, t: q.t, n: 0 }); m.get(k).n++; } });
  return [...m.values()];
}
function topicStats(subj) {
  const st = {};
  for (const id in S.qs) { const q = Q[id]; if (!q || (subj && q.s !== subj)) continue; const k = q.s + "|" + q.sec + "|" + q.t; st[k] = st[k] || { n: 0, ok: 0, s: q.s, sec: q.sec, t: q.t }; st[k].n += S.qs[id].n; st[k].ok += S.qs[id].ok; }
  return st;
}
function level(acc, n) { if (!n) return "n"; if (acc >= 80) return "g"; if (acc >= 50) return "y"; return "r"; }

// record per-question stats + spaced repetition
function recordAnswer(q, r, pts, wasAnswered = true) {
  const st = S.qs[q.id] || { n: 0, ok: 0, box: 0, due: 0, w: 0 };
  st.n++;
  const full = pts === maxPts(q);
  if (full) { st.ok++; st.box = Math.min(5, (st.box || 0) + 1); }
  else { st.w = (st.w || 0) + 1; st.box = 1; st.lr = r; st.lw = Date.now(); st.m = false; }
  st.due = Date.now() + CONFIG.intervals[st.box] * 86400000;
  if (full && st.box >= 4 && st.w) st.m = true;   // тұрақты түрде дұрыс → меңгерілді
  S.qs[q.id] = st;
  if (!wasAnswered) return;
  const d = today(); S.act[d] = S.act[d] || { q: 0, ok: 0, sec: 0 }; S.act[d].q++; if (full) { S.act[d].ok++; S.xp += 1; }
}
function mistakes() {
  return Object.entries(S.qs).filter(([id, s]) => s.w && !s.m && Q[id]).map(([id, s]) => ({ q: Q[id], s })).sort((a, b) => a.s.due - b.s.due);
}
function streak() {
  let n = 0; const d = new Date();
  if (!(S.act[today()] && S.act[today()].q)) d.setDate(d.getDate() - 1);
  for (;;) { const k = dayKey(d); if (S.act[k] && S.act[k].q) { n++; d.setDate(d.getDate() - 1); } else break; }
  return n;
}

// ------------------------------------------------------------------ navigation
const NAV = [
  ["home", "Басты бет", '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>'],
  ["g", "Пәндер"],
  ["math", "Математика", '<path d="M4 7h16M4 17h16M9 3v18"/>'],
  ["hist", "Қазақстан тарихы", '<path d="M4 19V5a2 2 0 012-2h12v16H6a2 2 0 00-2 2z"/><path d="M8 7h6"/>'],
  ["inf", "Информатика", '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M9 9l-2 2 2 2M15 9l2 2-2 2"/>'],
  ["g", "Дайындық"],
  ["tests", "Тақырыптық тест", '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 01-2 2H6a2 2 0 01-2-2V5a2 2 0 012-2h9"/>'],
  ["mock", "Толық байқау ҰБТ", '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2 2M9 2h6"/>'],
  ["mistakes", "Қателермен жұмыс", '<path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9L1.8 18a2 2 0 001.7 3h17a2 2 0 001.7-3L13.7 3.9a2 2 0 00-3.4 0z"/>'],
  ["ai", "AI көмекші", '<path d="M12 3l2.5 5.5L20 11l-5.5 2.5L12 19l-2.5-5.5L4 11l5.5-2.5z"/>'],
  ["g", "Прогресс"],
  ["results", "Менің нәтижелерім", '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>'],
  ["rating", "Рейтинг", '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 01-10 0z"/><path d="M17 5h3v2a3 3 0 01-3 3M7 5H4v2a3 3 0 003 3"/>'],
  ["achievements", "Жетістіктер", '<circle cx="12" cy="8" r="6"/><path d="M9 13.5L7 22l5-3 5 3-2-8.5"/>'],
  ["profile", "Профиль", '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0116 0"/>'],
];
function renderNav() {
  const cur = location.hash.slice(1) || "home";
  $("#nav").innerHTML = NAV.map((n) => n[0] === "g" ? `<div class="grp">${n[1]}</div>` : `<a href="#${n[0]}" class="${cur === n[0] ? "on" : ""}">${svgIcon(n[2])}<span>${n[1]}</span></a>`).join("");
  const p = S.profile;
  $("#me").innerHTML = p ? `<b style="color:#fff">${esc(p.nick || p.name)}</b><br>${S.xp} XP · ${streak()} күн қатарынан<br><span style="opacity:.8">${DB && UID ? "Деректер аккаунтқа сақталады" : "Деректер осы браузерде сақталады"}</span>` : "Профиль толтырылмаған";
}
const VIEWS = {};
function go() {
  if (!BANK) return;
  let r = location.hash.slice(1) || "home";
  if (EX && EX.done && r !== "exam") EX = null;
  if (r === "exam" && !EX) r = "home";
  if (!S.profile && r !== "profile") r = "welcome";
  renderNav();
  $("#side").classList.remove("open");
  const v = $("#view");
  v.innerHTML = "";
  try { (VIEWS[r] || VIEWS.home)(v); }
  catch (e) { console.error(e); v.innerHTML = `<div class="empty">Бұл бөлімді ашу кезінде қате шықты: ${esc(e && e.message)}. <a href="#home">Басты бетке</a></div>`; }
  math(v);
  window.scrollTo(0, 0);
}

// ------------------------------------------------------------------ welcome / profile
VIEWS.welcome = (v) => {
  v.innerHTML = `<div class="hero"><div><h1>Qadam ENT-ке қош келдің!</h1><p class="mute">Математика, Қазақстан тарихы және информатика бойынша ҰБТ-ға дайындық: 10 толық нұсқа, 1000-нан астам жаттығу тапсырмасы, қателермен жұмыс және прогресс талдауы.</p><p class="mute small">Барлық тапсырмалар — ресми ҰБТ құрылымы бойынша құрастырылған жаттығу тапсырмалары. Олар Ұлттық тестілеу орталығының нақты тапсырмалары емес.</p></div><div class="stat"><b>3 пән · 120 балл</b><span class="mute">Тарих 20 · Математика 50 · Информатика 50</span></div></div>
  <div class="card" style="max-width:640px"><h2>Профиль құру</h2><p class="mute small">Рейтингте тек лақап атың көрсетіледі. Аты-жөнің ешкімге көрінбейді.</p>${profileForm({})}</div>`;
  bindProfile(v);
};
function profileForm(p) {
  return `<form id="pf" class="grid g2" style="margin-top:12px">
   <div><label for="pf-name">Атың</label><input type="text" id="pf-name" required value="${esc(p.name || "")}" autocomplete="given-name"></div>
   <div><label for="pf-nick">Рейтингтегі лақап атың</label><input type="text" id="pf-nick" required maxlength="24" value="${esc(p.nick || "")}"></div>
   <div><label for="pf-grade">Сынып / курс</label><select id="pf-grade">${["10-сынып", "11-сынып", "Колледж", "Түлек"].map((g) => `<option ${p.grade === g ? "selected" : ""}>${g}</option>`).join("")}</select></div>
   <div><label for="pf-target">Мақсат: 3 пән бойынша балл (120-дан)</label><input type="number" id="pf-target" min="20" max="120" value="${esc(p.target || 90)}"></div>
   <div><label for="pf-date">Емтихан күні</label><input type="date" id="pf-date" value="${esc(p.examDate || "")}"></div>
   <div><label for="pf-goal">Күнделікті мақсат (тапсырма)</label><input type="number" id="pf-goal" min="5" max="200" value="${esc(p.goal || CONFIG.dailyGoalDefault)}"></div>
   <div style="grid-column:1/-1"><label style="display:flex;gap:8px;align-items:center;font-weight:500;color:var(--ink)"><input type="checkbox" id="pf-hide" ${p.hide ? "checked" : ""} style="width:20px;height:20px"> Рейтингте мені көрсетпеу</label></div>
   <div style="grid-column:1/-1"><button class="btn" type="submit">Сақтау</button></div></form>`;
}
function bindProfile(v) {
  $("#pf", v).addEventListener("submit", (e) => {
    e.preventDefault();
    const first = !S.profile;
    S.profile = { name: $("#pf-name").value.trim(), nick: $("#pf-nick").value.trim(), grade: $("#pf-grade").value, target: +$("#pf-target").value || 90, examDate: $("#pf-date").value, goal: +$("#pf-goal").value || 30, hide: $("#pf-hide").checked, created: (S.profile && S.profile.created) || Date.now() };
    save(); pushBoard(); toast("Профиль сақталды");
    if (first) location.hash = "home"; else go();
  });
}
VIEWS.profile = (v) => {
  const p = S.profile || {};
  v.innerHTML = `<h1>Профиль</h1><div class="card">${profileForm(p)}</div>
  <div class="card" style="margin-top:16px"><h3>Деректер қайда сақталады?</h3><p class="mute small">${DB && UID ? "Сен Claude аккаунтың арқылы кірдің: нәтижелерің аккаунтыңа сақталады және басқа құрылғыда да ашылады. Рейтингке тек лақап атың мен байқау сынақтарының нәтижелері жіберіледі." : "Ортақ сақтау қолжетімсіз, сондықтан нәтижелер тек осы браузерде сақталады. Рейтинг пен басқа құрылғыда синхрондау аккаунт арқылы кіргенде қосылады."}</p>
  <button class="btn ghost sm" id="reset">Барлық нәтижені өшіру</button></div>`;
  bindProfile(v);
  $("#reset").onclick = () => confirmBox("Барлық нәтиже, қате және жетістік өшіріледі. Жалғастырасың ба?", () => { const p0 = S.profile; S = blank(); S.profile = p0; save(); toast("Нәтижелер өшірілді"); go(); });
};
function confirmBox(text, yes) {
  const m = document.createElement("div"); m.className = "modal";
  m.innerHTML = `<div class="card"><p style="margin-top:0">${esc(text)}</p><div class="row" style="justify-content:flex-end"><button class="btn ghost" data-n>Жоқ</button><button class="btn" data-y>Иә</button></div></div>`;
  document.body.appendChild(m);
  m.querySelector("[data-n]").onclick = () => m.remove();
  m.querySelector("[data-y]").onclick = () => { m.remove(); yes(); };
}

// ------------------------------------------------------------------ dashboard
function lastSubjResult(s) {
  for (let i = S.attempts.length - 1; i >= 0; i--) { const a = S.attempts[i]; if ((a.mode === "full" || a.mode === "subject") && a.per[s]) return a.per[s]; }
  return null;
}
function subjProgress(s) {
  const tops = topicsOf(s), st = topicStats(s);
  let done = 0; const weak = [];
  tops.forEach((t) => { const x = st[s + "|" + t.sec + "|" + t.t]; if (x && x.n) { const acc = pct(x.ok, x.n); if (acc >= 70) done++; if (x.n >= 2 && acc < 60) weak.push({ t: t.t, acc }); } });
  weak.sort((a, b) => a.acc - b.acc);
  return { total: tops.length, done, weak, p: pct(done, tops.length) };
}
function recommendations() {
  const out = [];
  const st = topicStats();
  const weak = Object.values(st).filter((x) => x.n >= 3 && pct(x.ok, x.n) < 60).sort((a, b) => pct(a.ok, a.n) - pct(b.ok, b.n));
  weak.slice(0, 3).forEach((w) => out.push({ t: `Саған «${w.t}» тақырыбын қайталау ұсынылады`, d: `${SUBJ[w.s].name} · дұрыс жауап ${pct(w.ok, w.n)}% (${w.ok}/${w.n})`, a: `topic:${w.s}:${w.sec}:${w.t}` }));
  const due = mistakes().filter((m) => m.s.due <= Date.now()).length;
  if (due) out.push({ t: `${due} қате сұрақты қайталау уақыты келді`, d: "Аралықты қайталау әдісі бойынша", a: "review" });
  ORDER.forEach((s) => {
    const last = S.attempts.filter((a) => a.per[s]).reduce((m, a) => Math.max(m, a.t), 0);
    if (S.attempts.length && Date.now() - last > 5 * 86400000) out.push({ t: `${SUBJ[s].name} пәнін 5 күннен бері жаттықпадың`, d: "Қысқа тақырыптық тесттен баста", a: `subj:${s}` });
  });
  if (!S.attempts.some((a) => a.mode === "full")) out.push({ t: "Алғашқы толық байқау ҰБТ-ны тапсыр", d: "Бастапқы деңгейіңді анықтап, әлсіз тақырыптарды табамыз", a: "mock" });
  return out.slice(0, 5);
}
function doAction(a) {
  if (a === "review") return startReview();
  if (a === "mock") { location.hash = "mock"; return; }
  if (a.startsWith("subj:")) { location.hash = a.slice(5); return; }
  if (a.startsWith("topic:")) { const [, s, sec, ...t] = a.split(":"); return startTopic({ s, sec, t: t.join(":"), n: 10 }); }
}
VIEWS.home = (v) => {
  const p = S.profile, full = S.attempts.filter((a) => a.mode === "full");
  const all = S.attempts.filter((a) => a.mode === "full" || a.mode === "subject" || a.mode === "topic");
  const avgP = all.length ? Math.round(all.reduce((s, a) => s + pct(a.score, a.max), 0) / all.length) : 0;
  const best = full.length ? Math.max(...full.map((a) => a.score)) : null;
  const totalSec = S.attempts.reduce((s, a) => s + (a.dur || 0), 0);
  const d = S.act[today()] || { q: 0 }, goal = p.goal || CONFIG.dailyGoalDefault;
  const lvl = avgP >= 80 ? "Жоғары" : avgP >= 55 ? "Орташа" : all.length ? "Базалық" : "Анықталмаған";
  const days = p.examDate ? Math.ceil((new Date(p.examDate) - new Date(today())) / 86400000) : null;
  const week = [...Array(7)].map((_, i) => { const dd = new Date(); dd.setDate(dd.getDate() - 6 + i); const k = dayKey(dd); return { k, n: (S.act[k] || {}).q || 0, l: WD[dd.getDay()] }; });
  const wmax = Math.max(10, ...week.map((w) => w.n));
  const recs = recommendations();
  v.innerHTML = `
  <div class="hero"><div><p class="mute" style="margin:0 0 6px">Сәлем, ${esc(p.name)}!</p><h1>Бүгінгі мақсатың: ${goal} тапсырма</h1>
   <div class="row" style="margin:14px 0"><div style="flex:1;min-width:200px"><div class="bar" style="background:#ffffff22;height:12px"><i style="width:${Math.min(100, pct(d.q, goal))}%"></i></div></div><b>Орындалды: ${d.q}/${goal}</b></div>
   <p class="mute" style="margin:0">${streak()} күн қатарынан оқып келесің${days != null && days >= 0 ? ` · ҰБТ-ға ${days} күн қалды` : ""} · мақсат ${p.target}/120 балл</p>
   <div class="row" style="margin-top:16px">${EX && !EX.done ? `<button class="btn" data-go="exam">Тестті жалғастыру</button>` : `<button class="btn" data-act="mock">Байқау ҰБТ бастау</button>`}<button class="btn ghost" style="color:#fff;border-color:#ffffff44" data-act="review">Қателерді қайталау</button></div></div>
   <div class="grid" style="gap:10px;align-content:start;grid-template-columns:1fr 1fr">
    <div class="stat"><span class="mute small">Орындалған тест</span><b>${all.length}</b></div>
    <div class="stat"><span class="mute small">Орташа нәтиже</span><b>${all.length ? avgP + "%" : "—"}</b></div>
    <div class="stat"><span class="mute small">Ең жоғары (толық сынақ)</span><b>${best != null ? best + "/120" : "—"}</b></div>
    <div class="stat"><span class="mute small">Дайындық деңгейі</span><b style="font-size:20px">${lvl}</b></div>
    <div class="stat"><span class="mute small">Жалпы оқу уақыты</span><b>${Math.round(totalSec / 60)} мин</b></div>
    <div class="stat"><span class="mute small">XP</span><b>${S.xp}</b></div>
   </div></div>
  <div class="grid g3">${ORDER.map((s) => { const L = lastSubjResult(s), pr = subjProgress(s); return `<div class="card subj ${s}"><div class="row sp"><h3 style="margin:0">${SUBJ[s].name.toUpperCase()}</h3><span class="chip">max ${SUBJ[s].max}</span></div>
     <div class="row" style="align-items:baseline;margin:10px 0"><span class="big">${L ? L.s : "—"}</span><span class="mute">/ ${SUBJ[s].max} соңғы нәтиже</span></div>
     <div class="bar"><i style="width:${pr.p}%;background:${SUBJ[s].color}"></i></div>
     <div class="kv" style="margin-top:10px"><span class="mute">Меңгерілген тақырыптар</span><b>${pr.done}/${pr.total}</b><span class="mute">Прогресс</span><b>${pr.p}%</b></div>
     <p class="small mute" style="margin:10px 0 0">Әлсіз тақырыптар: ${pr.weak.length ? pr.weak.slice(0, 3).map((w) => esc(w.t)).join(", ") : "әзірге жоқ"}</p>
     <div class="row" style="margin-top:12px"><a class="btn soft sm" href="#${s}">Оқу материалдары</a><button class="btn ghost sm" data-subjtest="${s}">10 сұрақ</button></div></div>`; }).join("")}</div>
  <div class="grid g2" style="margin-top:16px">
   <div class="card"><h3>Ұсынылатын әрекеттер</h3>${recs.length ? `<div class="list">${recs.map((r, i) => `<div class="row sp" style="border-top:1px solid var(--line);padding-top:10px"><div><b>${esc(r.t)}</b><div class="small mute">${esc(r.d)}</div></div><button class="btn sm" data-rec="${i}">Бастау</button></div>`).join("")}</div>` : `<div class="empty">Тест тапсырғаннан кейін ұсыныстар нақты нәтижеңе қарай пайда болады.</div>`}</div>
   <div class="card"><h3>Апталық белсенділік</h3><div style="display:grid;grid-template-columns:repeat(7,1fr);gap:8px;align-items:end;height:150px;margin-top:10px">${week.map((w) => `<div style="display:grid;gap:4px;justify-items:center;height:100%;align-content:end"><span class="small mute">${w.n || ""}</span><div style="width:100%;max-width:34px;height:${Math.max(4, (w.n / wmax) * 110)}px;border-radius:8px;background:${w.k === today() ? "var(--acc)" : "var(--acc2)"}"></div><span class="small mute">${esc(w.l)}</span></div>`).join("")}</div>
   ${S.lastLesson ? `<p class="small" style="margin:14px 0 0">Оқуды жалғастыру: <a href="#${S.lastLesson.s}">${esc(S.lastLesson.title)}</a></p>` : ""}</div></div>`;
  v.querySelectorAll("[data-act]").forEach((b) => (b.onclick = () => doAction(b.dataset.act)));
  v.querySelectorAll("[data-go]").forEach((b) => (b.onclick = () => (location.hash = b.dataset.go)));
  v.querySelectorAll("[data-rec]").forEach((b) => (b.onclick = () => doAction(recs[+b.dataset.rec].a)));
  v.querySelectorAll("[data-subjtest]").forEach((b) => (b.onclick = () => startTopic({ s: b.dataset.subjtest, n: 10 })));
};

// ------------------------------------------------------------------ subject pages
function lessonHTML(sec, L) {
  if (!L) return "";
  return `<p>${L.intro}</p>
   ${L.formulas && L.formulas.length ? `<h3>Негізгі формулалар</h3><div class="formulas">${L.formulas.map((f) => `<div>$${f}$</div>`).join("")}</div>` : ""}
   ${L.blocks.map((b) => `<h3 style="margin-top:14px">${b.h}</h3><p>${b.b}</p>`).join("")}
   ${L.example ? `<h3>Шешілген мысал</h3><div class="ctx"><b>${L.example.q}</b><ol style="margin:8px 0 0;padding-left:20px">${L.example.steps.map((s) => `<li>${s}</li>`).join("")}</ol></div>` : ""}
   ${L.mistakes && L.mistakes.length ? `<h3>Жиі кездесетін қателер</h3><ul>${L.mistakes.map((m) => `<li>${m}</li>`).join("")}</ul>` : ""}`;
}
function subjectView(s) {
  return (v) => {
    const secs = BANK.sections[s], tops = topicsOf(s), st = topicStats(s);
    const extras = s === "hist" ? `<div class="tabs" id="xt"><button class="on" data-x="sec">Тақырыптар</button><button data-x="dates">Тарихи даталар</button><button data-x="people">Тарихи тұлғалар</button><button data-x="chrono">Хронология</button></div>`
      : s === "inf" ? `<div class="tabs" id="xt"><button class="on" data-x="sec">Тақырыптар</button><button data-x="gloss">Информатикадағы негізгі терминдер</button><button data-x="py">Python практикасы</button></div>`
      : `<div class="tabs" id="xt"><button class="on" data-x="sec">Тақырыптар</button><button data-x="formulas">Формулалар парағы</button></div>`;
    v.innerHTML = `<div class="row sp"><h1>${SUBJ[s].name}</h1><div class="row"><button class="btn soft" data-t="${s}">Пән бойынша 10 сұрақ</button><button class="btn" data-sm="${s}">Пән бойынша байқау сынағы</button></div></div>
     <p class="mute">${Object.keys(secs).length} бөлім · ${tops.length} тақырып · ${BANK.questions.filter((q) => q.s === s).length} жаттығу тапсырмасы. Әр тақырыптың тесті — сол тақырыптағы барлық нұсқалардан құралады.</p>${extras}<div id="xb"></div>`;
    const body = $("#xb", v);
    const showSec = () => {
      body.innerHTML = Object.entries(secs).map(([k, name]) => {
        const T = tops.filter((t) => t.sec === k);
        const n = T.reduce((a, t) => a + ((st[s + "|" + t.sec + "|" + t.t] || {}).n || 0), 0), ok = T.reduce((a, t) => a + ((st[s + "|" + t.sec + "|" + t.t] || {}).ok || 0), 0);
        return `<details class="sec" data-sec="${k}"><summary><span>${esc(name)}</span><span class="row"><span class="chip">${T.length} тақырып</span>${n ? `<span class="chip ${level(pct(ok, n), n) === "g" ? "a" : level(pct(ok, n), n) === "y" ? "b" : "c"}">${pct(ok, n)}%</span>` : ""}</span></summary>
          <div class="secbody">${S.lessons[s + k] ? '<span class="chip a">Оқылды</span>' : ""}${lessonHTML(k, CONTENT.lessons[k])}
          <h3 style="margin-top:16px">Тақырыптар және тақырыптық тесттер</h3>
          ${T.map((t) => { const x = st[s + "|" + t.sec + "|" + t.t]; const acc = x ? pct(x.ok, x.n) : 0; return `<div class="topic"><div><b>${esc(t.t)}</b><div class="small mute">${t.n} тапсырма${x ? ` · ${x.ok}/${x.n} дұрыс` : ""}</div></div><div class="bar"><i style="width:${acc}%;background:${x ? (acc >= 80 ? "var(--ok)" : acc >= 50 ? "var(--warn)" : "var(--bad)") : "transparent"}"></i></div><button class="btn sm soft" data-topic="${esc(t.t)}" data-tsec="${t.sec}">Тест</button></div>`; }).join("")}
          <div class="row" style="margin-top:14px"><button class="btn sm" data-sect="${k}">Бөлім бойынша тест</button><button class="btn sm ghost" data-read="${k}">Оқыдым деп белгілеу</button></div></div></details>`;
      }).join("");
      body.querySelectorAll("details.sec").forEach((d) => d.addEventListener("toggle", () => { if (d.open) { S.lastLesson = { s, title: secs[d.dataset.sec] }; save(); math(d); } }));
      body.querySelectorAll("[data-topic]").forEach((b) => (b.onclick = () => startTopic({ s, sec: b.dataset.tsec, t: b.dataset.topic, n: 10 })));
      body.querySelectorAll("[data-sect]").forEach((b) => (b.onclick = () => startTopic({ s, sec: b.dataset.sect, n: 15 })));
      body.querySelectorAll("[data-read]").forEach((b) => (b.onclick = () => { const k = s + b.dataset.read; if (!S.lessons[k]) { S.lessons[k] = Date.now(); S.xp += 5; save(); checkAch(); } toast("Белгіленді"); }));
    };
    const X = {
      sec: showSec,
      formulas: () => { body.innerHTML = Object.entries(secs).map(([k, n]) => `<div class="card" style="margin-bottom:12px"><h3>${esc(n)}</h3><div class="formulas">${(CONTENT.lessons[k].formulas || []).map((f) => `<div>$${f}$</div>`).join("")}</div></div>`).join(""); math(body); },
      dates: () => {
        body.innerHTML = `<div class="card"><label for="dq">Даталар бойынша іздеу (жыл, оқиға, тұлға)</label><input type="text" id="dq" placeholder="мысалы: 1465 немесе Абылай"><div class="scroll" style="margin-top:12px"><table class="t stack"><thead><tr><th>Жыл</th><th>Оқиға</th><th>Тарихи маңызы</th><th>Қатысқан тұлғалар</th></tr></thead><tbody id="dt"></tbody></table></div><p class="note">Негізгі даталардың тізімі мектеп оқулықтарына сүйеніп құрастырылды. ҰТО-ның жыл сайынғы ресми «маңызды даталар» тізімі жарияланғанда, осы бөлімді соған сәйкестендіру керек.</p></div>`;
        const draw = () => { const q = $("#dq").value.trim().toLowerCase(); $("#dt").innerHTML = CONTENT.dates.filter((d) => !q || (d.y + d.e + d.m + d.p).toLowerCase().includes(q)).map((d) => `<tr><td><b>${esc(d.y)}</b></td><td>${esc(d.e)}</td><td>${esc(d.m)}</td><td>${esc(d.p)}</td></tr>`).join("") || `<tr><td colspan="4">Ештеңе табылмады</td></tr>`; };
        $("#dq").oninput = draw; draw();
      },
      people: () => { body.innerHTML = `<div class="grid g3">${CONTENT.people.map((p) => `<div class="card"><h3>${esc(p.n)}</h3><div class="small mute">${esc(p.y)}</div><p style="margin:8px 0 4px"><b>Қызметі:</b> ${esc(p.r)}</p><p style="margin:0"><b>Тарихи маңызы:</b> ${esc(p.f)}</p></div>`).join("")}</div>`; },
      chrono: () => chronoGame(body),
      gloss: () => {
        body.innerHTML = `<div class="card"><label for="gq">Терминді іздеу</label><input type="text" id="gq" placeholder="мысалы: рекурсия"><div class="list" id="gl" style="margin-top:12px"></div></div>`;
        const draw = () => { const q = $("#gq").value.trim().toLowerCase(); $("#gl").innerHTML = CONTENT.glossary.filter((g) => !q || (g.t + g.d).toLowerCase().includes(q)).map((g) => `<div style="border-top:1px solid var(--line);padding-top:8px"><b>${esc(g.t)}</b> — ${g.d}</div>`).join(""); };
        $("#gq").oninput = draw; draw();
      },
      py: () => {
        const pyq = BANK.questions.filter((q) => q.s === "inf" && (q.c || (q.g && CTX[q.g].code)));
        body.innerHTML = `<div class="card"><h3>Python практикасы</h3><p class="mute">Кодты оқу, программа нәтижесін болжау, циклдерді талдау, тізімдермен жұмыс. Базада ${pyq.length} код тапсырмасы бар.</p>
        <div class="row"><button class="btn" id="py10">10 код тапсырмасы</button><button class="btn soft" id="py20">20 тапсырма</button></div></div>`;
        const go2 = (n) => startCustom(shuffle(pyq).slice(0, n), { title: "Python практикасы", mode: "topic", s: "inf" });
        $("#py10").onclick = () => go2(10); $("#py20").onclick = () => go2(20);
      },
    };
    $("#xt", v).querySelectorAll("button").forEach((b) => (b.onclick = () => { $("#xt", v).querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b)); X[b.dataset.x](); math(body); }));
    showSec();
    v.querySelector("[data-t]").onclick = () => startTopic({ s, n: 10 });
    v.querySelector("[data-sm]").onclick = () => { location.hash = "mock"; };
  };
}
VIEWS.math = subjectView("math"); VIEWS.hist = subjectView("hist"); VIEWS.inf = subjectView("inf");

function chronoGame(body) {
  const pick = shuffle(CONTENT.dates.filter((d) => /^\d{3,4}/.test(d.y))).slice(0, 5);
  let order = shuffle(pick);
  const yr = (d) => parseInt(d.y, 10);
  const draw = (checked) => {
    body.innerHTML = `<div class="card"><h3>Оқиғаларды хронологиялық ретпен орналастыр</h3><p class="mute small">Ең ертесі жоғарыда болсын. Жылжыту үшін ↑ ↓ батырмаларын бас.</p><div class="order">${order.map((d, i) => `<div style="${checked ? (yr(d) === Math.min(...order.slice(i).map(yr)) && (i === 0 || yr(order[i - 1]) <= yr(d)) ? "border-color:var(--ok)" : "border-color:var(--bad)") : ""}"><b>${i + 1}</b><span>${esc(d.e)}${checked ? ` — <b>${esc(d.y)}</b>` : ""}</span><span class="row"><button class="btn ghost sm" data-u="${i}" aria-label="Жоғары">↑</button><button class="btn ghost sm" data-d="${i}" aria-label="Төмен">↓</button></span></div>`).join("")}</div>
    <div class="row" style="margin-top:12px"><button class="btn" id="ck">Тексеру</button><button class="btn ghost" id="nw">Жаңа оқиғалар</button></div><p id="cr" style="font-weight:700"></p></div>`;
    body.querySelectorAll("[data-u]").forEach((b) => (b.onclick = () => { const i = +b.dataset.u; if (i > 0) { [order[i - 1], order[i]] = [order[i], order[i - 1]]; draw(); } }));
    body.querySelectorAll("[data-d]").forEach((b) => (b.onclick = () => { const i = +b.dataset.d; if (i < order.length - 1) { [order[i + 1], order[i]] = [order[i], order[i + 1]]; draw(); } }));
    $("#ck", body).onclick = () => { const ok = order.every((d, i) => i === 0 || yr(order[i - 1]) <= yr(d)); draw(true); $("#cr", body).textContent = ok ? "Дұрыс! Хронология толық сақталған." : "Қате бар — қызыл белгіленген оқиғаларды қайта қарап шық."; $("#cr", body).style.color = ok ? "var(--ok)" : "var(--bad)"; if (ok) { S.xp += 3; save(); } };
    $("#nw", body).onclick = () => chronoGame(body);
  };
  draw();
}

// ------------------------------------------------------------------ topic test builder
VIEWS.tests = (v) => {
  v.innerHTML = `<h1>Тақырыптық тест</h1><p class="mute">Пәнді, бөлімді, тақырыпты, деңгейді және сұрақ санын таңда. Сұрақтар барлық 10 нұсқадан кездейсоқ іріктеледі.</p>
  <div class="card"><form id="tf" class="grid g3">
   <div><label for="ts">Пән</label><select id="ts">${ORDER.map((s) => `<option value="${s}">${SUBJ[s].name}</option>`).join("")}</select></div>
   <div><label for="tsec">Бөлім</label><select id="tsec"></select></div>
   <div><label for="ttop">Тақырып</label><select id="ttop"></select></div>
   <div><label for="td">Деңгей</label><select id="td"><option value="">Барлығы</option><option value="A">A — Базалық</option><option value="B">B — Орташа</option><option value="C">C — Жоғары</option></select></div>
   <div><label for="tk">Тапсырма түрі</label><select id="tk"><option value="">Барлығы</option>${Object.entries(KIND).map(([k, n]) => `<option value="${k}">${n}</option>`).join("")}</select></div>
   <div><label for="tn">Сұрақ саны</label><select id="tn"><option>5</option><option selected>10</option><option>20</option><option>30</option></select></div>
   <div style="grid-column:1/-1" class="row"><button class="btn" type="submit">Тестті бастау</button><span class="small mute" id="tcount"></span></div></form></div>`;
  const ts = $("#ts"), tsec = $("#tsec"), ttop = $("#ttop");
  const fill = () => {
    const s = ts.value; tsec.innerHTML = `<option value="">Барлық бөлімдер</option>` + Object.entries(BANK.sections[s]).map(([k, n]) => `<option value="${k}">${esc(n)}</option>`).join("");
    fillTop();
  };
  const fillTop = () => { const s = ts.value, sec = tsec.value; ttop.innerHTML = `<option value="">Барлық тақырыптар</option>` + topicsOf(s).filter((t) => !sec || t.sec === sec).map((t) => `<option>${esc(t.t)}</option>`).join(""); count(); };
  const filt = () => ({ s: ts.value, sec: tsec.value, t: ttop.value, d: $("#td").value, k: $("#tk").value, n: +$("#tn").value });
  const count = () => { $("#tcount").textContent = `Сәйкес келетін тапсырмалар: ${poolFor(filt()).length}`; };
  ts.onchange = fill; tsec.onchange = fillTop; ttop.onchange = count; $("#td").onchange = count; $("#tk").onchange = count;
  fill();
  $("#tf").onsubmit = (e) => { e.preventDefault(); const f = filt(); if (!poolFor(f).length) return toast("Бұл сүзгімен тапсырма табылмады"); startTopic(f); };
};
function poolFor(f) {
  return BANK.questions.filter((q) => q.s === f.s && (!f.sec || q.sec === f.sec) && (!f.t || q.t === f.t) && (!f.d || q.d === f.d) && (!f.k || q.k === f.k));
}
function startTopic(f) {
  const pool = poolFor(f);
  const pick = shuffle(pool).slice(0, f.n || 10);
  const title = f.t ? f.t : f.sec ? BANK.sections[f.s][f.sec] : SUBJ[f.s].name;
  startCustom(pick, { title: "Тақырыптық тест: " + title, mode: "topic", s: f.s });
}
function startCustom(list, meta) {
  if (!list.length) return toast("Тапсырма табылмады");
  // keep context groups adjacent
  list = list.slice().sort((a, b) => (a.g || "").localeCompare(b.g || "") || 0);
  list = shuffle(list.filter((q) => !q.g)).concat(list.filter((q) => q.g));
  startExam({ ...meta, items: list.map((q) => q.id), minutes: Math.max(5, Math.ceil(list.length * CONFIG.perQuestionMin)) });
}
function startReview() {
  const ms = mistakes();
  if (!ms.length) { toast("Қайталайтын қате жоқ — алдымен тест тапсыр"); return; }
  const due = ms.filter((m) => m.s.due <= Date.now()), rest = ms.filter((m) => m.s.due > Date.now());
  const list = due.concat(rest).slice(0, 20).map((m) => m.q);
  startCustom(list, { title: "Қайталау сынағы (қателер бойынша)", mode: "review", s: null });
}

// ------------------------------------------------------------------ mock exams
function variantQs(s, v) { return BANK.questions.filter((q) => q.s === s && q.v === v).sort((a, b) => a.pos - b.pos); }
function attemptsFor(mode, s, v) { return S.attempts.filter((a) => a.mode === mode && a.v === v && (mode === "full" || a.s === s)); }
VIEWS.mock = (v) => {
  let tab = "full"; try { tab = sessionStorage.getItem("mocktab") || "full"; } catch (e) {}
  const draw = () => {
    const cell = (mode, s, vv) => { const at = attemptsFor(mode, s, vv); const best = at.length ? Math.max(...at.map((a) => a.score)) : null; const max = mode === "full" ? 120 : SUBJ[s].max; return `<button class="card" style="text-align:left;cursor:pointer;padding:16px" data-v="${vv}"><div class="row sp"><b>${vv}-нұсқа</b>${at.length ? `<span class="chip a">${best}/${max}</span>` : `<span class="chip">жаңа</span>`}</div><div class="small mute" style="margin-top:6px">${at.length ? `${at.length} рет тапсырылды${at.length > 1 ? " · рейтингке алғашқысы есептеледі" : ""}` : mode === "full" ? "100 тапсырма · 210 мин" : `${SUBJ[s].n} тапсырма · ${CONFIG.subjMinutes[s]} мин`}</div></button>`; };
    v.innerHTML = `<h1>Толық байқау ҰБТ</h1><p class="mute">Тапсырмалар ҰБТ-2026 құрылымы бойынша: Қазақстан тарихы — 20 (10 + 2 мәнмәтін × 5), математика мен информатика — 40-тан (25 бір жауапты, 5 мәнмәтіндік, 5 бірнеше жауапты, 5 сәйкестік). Бір жауапты тапсырма — 1 балл, бірнеше жауапты және сәйкестік — 2 балл (бір қате болса — 1 балл).</p>
    <div class="note">Бұл — платформадағы жаттығу нәтижесі. Толық ҰБТ-ға математикалық сауаттылық пен оқу сауаттылығы да кіреді (максимум 140 балл), ал мұнда 3 пән бойынша максимум 120 балл.</div>
    <div class="tabs" id="mt"><button data-m="full">Толық сынақ</button>${ORDER.map((s) => `<button data-m="${s}">${SUBJ[s].name}</button>`).join("")}<button data-m="review">Қайталау сынағы</button></div><div id="mb"></div>`;
    $("#mt").querySelectorAll("button").forEach((b) => { b.classList.toggle("on", b.dataset.m === tab); b.onclick = () => { tab = b.dataset.m; try { sessionStorage.setItem("mocktab", tab); } catch (e) {} draw(); }; });
    const mb = $("#mb");
    if (tab === "review") {
      const n = mistakes().length;
      mb.innerHTML = `<div class="card"><h3>Қайталау сынағы</h3><p class="mute">Бұрын қате жауап берген сұрақтардан құралады (ең көбі 20). Қазір қайталауда: ${n} сұрақ.</p><button class="btn" id="rv" ${n ? "" : "disabled"}>Бастау</button></div>`;
      $("#rv").onclick = startReview; return;
    }
    const mode = tab === "full" ? "full" : "subject";
    mb.innerHTML = `<div class="grid g4">${[...Array(10)].map((_, i) => cell(mode, tab, i + 1)).join("")}</div>`;
    mb.querySelectorAll("[data-v]").forEach((b) => (b.onclick = () => {
      const vv = +b.dataset.v;
      if (mode === "full") startExam({ mode: "full", v: vv, title: `Толық байқау ҰБТ · ${vv}-нұсқа`, items: ORDER.flatMap((s) => variantQs(s, vv).map((q) => q.id)), minutes: CONFIG.fullMinutes, keepOrder: true });
      else startExam({ mode: "subject", s: tab, v: vv, title: `${SUBJ[tab].name} · ${vv}-нұсқа`, items: variantQs(tab, vv).map((q) => q.id), minutes: CONFIG.subjMinutes[tab], keepOrder: true });
    }));
  };
  draw();
};

// ------------------------------------------------------------------ exam engine
function startExam(meta) {
  if (EX && !EX.done) { toast("Алдымен басталған тестті аяқта"); location.hash = "exam"; return; }
  const perm = {};
  meta.items.forEach((id) => { const q = Q[id]; if (q.k === "match") perm[id] = [0, 1, 2, 3]; else perm[id] = shuffle(q.o.map((_, i) => i)); });
  EX = { id: uid(), ...meta, perm, resp: {}, flags: {}, cur: 0, started: Date.now(), ends: Date.now() + meta.minutes * 60000, done: false };
  S.live = EX; save(false);
  if (location.hash === "#exam") go(); else location.hash = "exam";
}
let tick = null;
VIEWS.exam = (v) => {
  if (!EX) { location.hash = "home"; return; }
  if (EX.done) return showResult(v, EX.result);
  clearInterval(tick);
  const q = () => Q[EX.items[EX.cur]];
  const draw = () => {
    const id = EX.items[EX.cur], qq = Q[id], r = EX.resp[id], P = EX.perm[id];
    const ctx = qq.g ? CTX[qq.g] : null;
    const subjTabs = EX.mode === "full" ? `<div class="tabs" style="margin:0">${ORDER.map((s) => { const i0 = EX.items.findIndex((x) => Q[x].s === s); return `<button data-jump="${i0}" class="${qq.s === s ? "on" : ""}">${SUBJ[s].short}</button>`; }).join("")}</div>` : "";
    let opts = "";
    if (qq.k === "match") {
      opts = `<div class="ctx" style="background:var(--gray)">${qq.R.map((t, i) => `<div><b>${LET[i]})</b> ${t}</div>`).join("")}</div>` +
        qq.L.map((l, li) => `<div class="mrow"><div><b>${li + 1}.</b> ${l}</div><div class="ch">${qq.R.map((_, ri) => `<button data-m="${li}:${ri}" class="${r && r[li] === ri ? "sel" : ""}" aria-label="${li + 1} — ${LET[ri]}">${LET[ri]}</button>`).join("")}</div></div>`).join("");
    } else {
      opts = P.map((oi, di) => { const sel = qq.k === "multi" ? (r || []).includes(oi) : r === oi; return `<button class="opt ${qq.k === "multi" ? "multi" : ""} ${sel ? "sel" : ""}" data-o="${oi}"><span class="l">${LET[di]}</span><span>${qq.o[oi]}</span></button>`; }).join("");
    }
    const left = Math.max(0, (EX.ends - Date.now()) / 1000);
    const nAns = EX.items.filter((x) => answered(Q[x], EX.resp[x])).length;
    v.innerHTML = `<div class="exhead"><div><div class="small mute">${esc(EX.title)}</div><h2 style="margin:0">${EX.cur + 1}-тапсырма / ${EX.items.length}</h2></div>${subjTabs}<div class="timer ${left < 300 ? "low" : ""}" id="tm">${fmtTime(left)}</div></div>
     <div class="exam"><div class="card">
      <div class="row" style="margin-bottom:6px"><span class="chip acc">${SUBJ[qq.s].name}</span><span class="chip">${KIND[qq.k]}</span><span class="chip ${qq.d.toLowerCase()}">${qq.d}</span>${qq.k === "multi" ? '<span class="chip b">2 балл</span>' : qq.k === "match" ? '<span class="chip b">2 балл</span>' : ""}</div>
      ${ctx ? ctxHTML(ctx) : ""}
      <div class="qtext">${ticks(qq.q)}</div>${qq.c ? `<pre class="code">${esc(qq.c)}</pre>` : ""}
      ${qq.k === "multi" ? '<p class="small mute">Бір немесе бірнеше дұрыс жауапты таңда.</p>' : qq.k === "match" ? '<p class="small mute">Әр сол жақ элементке оң жақтан сәйкес жауапты таңда.</p>' : ""}
      <div id="opts">${opts}</div>
      <div class="row sp" style="margin-top:14px"><button class="btn ghost" id="prev" ${EX.cur ? "" : "disabled"}>← Алдыңғы</button>
       <button class="btn ghost" id="flag">${EX.flags[id] ? "Белгіні алу" : "Қарауға белгілеу"}</button>
       ${EX.cur < EX.items.length - 1 ? `<button class="btn" id="next">Келесі →</button>` : `<button class="btn" id="fin">Аяқтау</button>`}</div>
     </div>
     <div class="card navp"><div class="row sp"><b>Навигация</b><span class="small mute">${nAns}/${EX.items.length} жауап</span></div>
      <div class="nums">${EX.items.map((x, i) => `<button data-i="${i}" class="${answered(Q[x], EX.resp[x]) ? "ans" : ""} ${i === EX.cur ? "cur" : ""} ${EX.flags[x] ? "flag" : ""}" aria-label="${i + 1}-тапсырма">${i + 1}</button>`).join("")}</div>
      <div class="legend"><span><i style="background:var(--acc2);border:1px solid var(--acc)"></i>Жауап берілген</span><span><i style="background:var(--card);border:1px solid var(--line)"></i>Бос</span><span><i style="background:var(--warn);border-radius:50%"></i>Белгіленген</span></div>
      <button class="btn navy" id="fin2" style="width:100%;margin-top:14px">Тестті аяқтау</button>
      <p class="small mute" style="margin-bottom:0">Прогресс автоматты түрде сақталады — бетті жапсаң да, кейін жалғастыра аласың.</p></div></div>`;
    math(v);
    v.querySelectorAll("[data-o]").forEach((b) => (b.onclick = () => {
      const oi = +b.dataset.o;
      if (qq.k === "multi") { const cur = new Set(EX.resp[id] || []); cur.has(oi) ? cur.delete(oi) : cur.add(oi); EX.resp[id] = [...cur].sort((a, b) => a - b); }
      else EX.resp[id] = oi;
      persist(); draw();
    }));
    v.querySelectorAll("[data-m]").forEach((b) => (b.onclick = () => { const [li, ri] = b.dataset.m.split(":").map(Number); const cur = (EX.resp[id] || [null, null]).slice(); cur[li] = cur[li] === ri ? null : ri; EX.resp[id] = cur; persist(); draw(); }));
    v.querySelectorAll("[data-i]").forEach((b) => (b.onclick = () => { EX.cur = +b.dataset.i; persist(); draw(); }));
    v.querySelectorAll("[data-jump]").forEach((b) => (b.onclick = () => { EX.cur = +b.dataset.jump; persist(); draw(); }));
    $("#prev").onclick = () => { EX.cur--; persist(); draw(); };
    $("#flag").onclick = () => { EX.flags[id] = !EX.flags[id]; persist(); draw(); };
    const n = $("#next"); if (n) n.onclick = () => { EX.cur++; persist(); draw(); };
    const ask = () => { const empty = EX.items.length - EX.items.filter((x) => answered(Q[x], EX.resp[x])).length; confirmBox(empty ? `${empty} тапсырмаға жауап берілмеген. Тестті аяқтайсың ба?` : "Тестті аяқтап, нәтижені көресің бе?", finishExam); };
    const f = $("#fin"); if (f) f.onclick = ask; $("#fin2").onclick = ask;
  };
  draw();
  tick = setInterval(() => {
    const el = $("#tm"); if (!EX || EX.done) return clearInterval(tick);
    const left = (EX.ends - Date.now()) / 1000;
    if (el) { el.textContent = fmtTime(left); el.classList.toggle("low", left < 300); }
    if (left <= 0) { clearInterval(tick); toast("Уақыт бітті — тест аяқталды"); finishExam(); }
  }, 1000);
};
function persist() { S.live = EX; save(false); }
function ctxHTML(c) {
  return `<div class="ctx"><div>${c.text}</div>${c.table ? `<div class="scroll" style="margin-top:10px"><table class="t"><thead><tr>${c.table[0].map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${c.table.slice(1).map((r) => `<tr>${r.map((x) => `<td>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>` : ""}${c.code ? `<pre class="code">${esc(c.code)}</pre>` : ""}</div>`;
}
function finishExam() {
  if (!EX || EX.done) return;
  clearInterval(tick);
  const per = {}, ans = [];
  let score = 0, max = 0;
  EX.items.forEach((id) => {
    const q = Q[id], r = EX.resp[id] ?? null, p = scoreQ(q, r), m = maxPts(q);
    score += p; max += m;
    per[q.s] = per[q.s] || { s: 0, m: 0, ok: 0, n: 0 }; per[q.s].s += p; per[q.s].m += m; per[q.s].n++; if (p === m) per[q.s].ok++;
    ans.push({ q: id, r, p });
    recordAnswer(q, r, p, answered(q, r));
  });
  const dur = Math.round((Math.min(Date.now(), EX.ends) - EX.started) / 1000);
  const counted = (EX.mode === "full" || EX.mode === "subject") && !S.attempts.some((a) => a.mode === EX.mode && a.v === EX.v && (EX.mode === "full" || a.s === EX.s));
  const a = { id: EX.id, mode: EX.mode, s: EX.s || null, v: EX.v || null, title: EX.title, t: Date.now(), dur, score, max, per, ans, counted, flags: Object.keys(EX.flags).filter((k) => EX.flags[k]) };
  S.attempts.push(a);
  const d = today(); S.act[d] = S.act[d] || { q: 0, ok: 0, sec: 0 }; S.act[d].sec += dur;
  S.xp += 10;
  EX.done = true; EX.result = a.id; S.live = null;
  save(); pushAttempt(a); checkAch(); if (counted) pushBoard();
  location.hash = "exam"; go();
}
function showResult(v, aid) {
  const a = S.attempts.find((x) => x.id === aid);
  if (!a) { EX = null; location.hash = "home"; return; }
  const prev = S.attempts.filter((x) => x.mode === a.mode && x.id !== a.id && x.t < a.t && (a.mode === "full" || x.s === a.s)).pop();
  const delta = prev && prev.max === a.max ? a.score - prev.score : null;
  let filter = "all";
  const drawList = () => {
    const items = a.ans.map((x, i) => ({ ...x, i })).filter((x) => filter === "all" || (filter === "wrong" ? x.p < maxPts(Q[x.q]) : x.p === maxPts(Q[x.q])));
    $("#rl").innerHTML = items.map((x) => reviewCard(Q[x.q], x.r, x.p, x.i)).join("") || `<div class="empty">Бұл сүзгіде тапсырма жоқ</div>`;
    math($("#rl"));
    $("#rl").querySelectorAll("[data-ai]").forEach((b) => (b.onclick = () => { const q = Q[b.dataset.ai]; aiSeed = { q, r: a.ans.find((z) => z.q === q.id).r }; EX = null; location.hash = "ai"; }));
  };
  v.innerHTML = `<div class="row sp"><div><div class="small mute">${esc(a.title)}</div><h1>Нәтиже</h1></div><button class="btn" id="close">Басты бетке</button></div>
   <div class="grid g2"><div class="card"><div class="row" style="align-items:baseline"><span class="big-score">${a.score}</span><span class="mute" style="font-size:22px">/ ${a.max} балл</span></div>
    <div class="bar" style="margin:14px 0;height:12px"><i style="width:${pct(a.score, a.max)}%"></i></div>
    ${delta != null ? `<p style="font-weight:700;color:${delta >= 0 ? "var(--ok)" : "var(--bad)"}">${delta > 0 ? `Сенің нәтижең +${delta} балға өсті!` : delta === 0 ? "Нәтижең алдыңғымен бірдей." : `Нәтиже алдыңғыдан ${-delta} балға төмен — қателерді талдап көр.`}</p>` : ""}
    <div class="kv"><span class="mute">Уақыт</span><b>${fmtTime(a.dur)}</b><span class="mute">Толық дұрыс</span><b>${a.ans.filter((x) => x.p === maxPts(Q[x.q])).length}/${a.ans.length}</b><span class="mute">Рейтингке есептеледі</span><b>${a.counted ? "Иә (алғашқы талпыныс)" : "Жоқ"}</b></div>
    <p class="note">Платформадағы жаттығу нәтижесі — ресми ҰБТ нәтижесі емес.</p></div>
    <div class="card"><h3>Пәндер бойынша</h3>${Object.entries(a.per).map(([s, p]) => `<div style="margin:10px 0"><div class="row sp"><b>${SUBJ[s].name}</b><span>${p.s}/${p.m}</span></div><div class="bar"><i style="width:${pct(p.s, p.m)}%;background:${SUBJ[s].color}"></i></div></div>`).join("")}
    <div class="row" style="margin-top:14px"><button class="btn soft sm" id="again">Қателерді қайталау</button><a class="btn ghost sm" href="#results">Аналитика</a></div></div></div>
   <h2 style="margin-top:24px">Жауаптарды талдау</h2><div class="tabs" id="rf"><button class="on" data-f="all">Барлығы</button><button data-f="wrong">Қате / толық емес</button><button data-f="right">Дұрыс</button></div><div class="list" id="rl"></div>`;
  $("#close").onclick = () => { EX = null; location.hash = "home"; };
  $("#again").onclick = () => { EX = null; startReview(); };
  $("#rf").querySelectorAll("button").forEach((b) => (b.onclick = () => { filter = b.dataset.f; $("#rf").querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b)); drawList(); }));
  drawList();
}
function respText(q, r) {
  if (r == null || (Array.isArray(r) && !r.some((x) => x != null))) return "<i>жауап жоқ</i>";
  if (q.k === "multi") return r.map((i) => q.o[i]).join("; ");
  if (q.k === "match") return q.L.map((l, i) => `${i + 1} → ${r[i] == null ? "—" : LET[r[i]]}`).join(", ");
  return q.o[r];
}
function reviewCard(q, r, p, i) {
  const m = maxPts(q), ctx = q.g ? CTX[q.g] : null;
  let body = "";
  if (q.k === "match") {
    body = `<div class="ctx" style="background:var(--gray)">${q.R.map((t, j) => `<div><b>${LET[j]})</b> ${t}</div>`).join("")}</div>` + q.L.map((l, li) => `<div class="mrow"><div><b>${li + 1}.</b> ${l}</div><div class="ch">${q.R.map((_, ri) => `<button tabindex="-1" class="${q.a[li] === ri ? "right" : r && r[li] === ri ? "wrong" : ""}">${LET[ri]}</button>`).join("")}</div></div>`).join("");
  } else {
    const sel = q.k === "multi" ? new Set(r || []) : new Set(r == null ? [] : [r]);
    const cor = new Set(q.k === "multi" ? q.a : [q.a]);
    body = q.o.map((o, oi) => `<div class="opt ${cor.has(oi) ? "right" : sel.has(oi) ? "wrong" : ""}" style="cursor:default"><span class="l">${LET[oi]}</span><span>${o}</span></div>`).join("");
  }
  return `<div class="card"><div class="row sp"><div class="row"><b>${i + 1}.</b><span class="chip">${SUBJ[q.s].short} · ${esc(q.t)}</span><span class="chip ${q.d.toLowerCase()}">${q.d}</span></div><span class="chip ${p === m ? "a" : p ? "b" : "c"}">${p}/${m} балл</span></div>
   ${ctx ? `<details style="margin-top:10px"><summary class="small" style="cursor:pointer">Мәнмәтінді көрсету</summary>${ctxHTML(ctx)}</details>` : ""}
   <div class="qtext">${ticks(q.q)}</div>${q.c ? `<pre class="code">${esc(q.c)}</pre>` : ""}${body}
   ${p < m ? `<p class="small" style="margin:8px 0 0">Сенің жауабың: ${respText(q, r)}</p>` : ""}
   <div class="expl"><b>Түсіндірме.</b> ${ticks(q.x)}</div>
   <div class="row sp" style="margin-top:8px"><span class="small mute">${esc(q.src)} · ${esc(q.id)}</span>${SAMPLE && p < m ? `<button class="btn ghost sm" data-ai="${q.id}">AI-мен талдау</button>` : ""}</div></div>`;
}

// ------------------------------------------------------------------ mistakes
VIEWS.mistakes = (v) => {
  let fs = "", ft = "";
  const draw = () => {
    const all = mistakes();
    const list = all.filter((m) => (!fs || m.q.s === fs) && (!ft || m.q.t === ft));
    const due = all.filter((m) => m.s.due <= Date.now()).length;
    const topics = [...new Set(all.filter((m) => !fs || m.q.s === fs).map((m) => m.q.t))];
    v.innerHTML = `<div class="row sp"><h1>Қателермен жұмыс</h1><button class="btn" id="rv" ${all.length ? "" : "disabled"}>Жеке қайталау тесті</button></div>
     <p class="mute">Әр қате жауап автоматты түрде сақталады. Сұрақ 1, 2, 4, 7, 15 күндік аралықпен қайта шығады; бірнеше рет қатарынан дұрыс жауап берсең — меңгерілді деп белгіленеді.</p>
     <div class="grid g4" style="margin-bottom:14px"><div class="card"><span class="small mute">Барлық қате</span><div class="big">${all.length}</div></div><div class="card"><span class="small mute">Бүгін қайталау керек</span><div class="big">${due}</div></div><div class="card"><span class="small mute">Меңгерілген</span><div class="big">${Object.values(S.qs).filter((s) => s.m).length}</div></div></div>
     <div class="row" style="margin-bottom:14px"><div style="flex:1;min-width:180px"><label for="mf">Пән</label><select id="mf"><option value="">Барлық пән</option>${ORDER.map((s) => `<option value="${s}" ${fs === s ? "selected" : ""}>${SUBJ[s].name}</option>`).join("")}</select></div>
      <div style="flex:2;min-width:220px"><label for="mt2">Тақырып</label><select id="mt2"><option value="">Барлық тақырып</option>${topics.map((t) => `<option ${ft === t ? "selected" : ""}>${esc(t)}</option>`).join("")}</select></div></div>
     <div class="list" id="ml">${list.length ? list.slice(0, 60).map((m) => `<div class="card"><div class="row sp"><div class="row"><span class="chip">${SUBJ[m.q.s].short} · ${esc(m.q.t)}</span><span class="small mute">${fmtDate(m.s.lw)}</span>${m.s.due <= Date.now() ? '<span class="chip c">қайталау уақыты</span>' : `<span class="chip">келесі: ${fmtDate(m.s.due)}</span>`}</div><button class="btn ghost sm" data-ms="${m.q.id}">Меңгердім</button></div>
        ${m.q.g ? `<details style="margin-top:8px"><summary class="small" style="cursor:pointer">Мәнмәтін</summary>${ctxHTML(CTX[m.q.g])}</details>` : ""}
        <div class="qtext">${ticks(m.q.q)}</div>${m.q.c ? `<pre class="code">${esc(m.q.c)}</pre>` : ""}
        <p style="margin:4px 0"><b style="color:var(--bad)">Сенің жауабың:</b> ${respText(m.q, m.s.lr)}</p>
        <p style="margin:4px 0"><b style="color:var(--ok)">Дұрыс жауап:</b> ${m.q.k === "multi" ? m.q.a.map((i) => m.q.o[i]).join("; ") : m.q.k === "match" ? m.q.L.map((l, i) => `${l} → ${m.q.R[m.q.a[i]]}`).join("; ") : m.q.o[m.q.a]}</p>
        <div class="expl">${ticks(m.q.x)}</div></div>`).join("") : `<div class="empty">${all.length ? "Сүзгіге сәйкес қате жоқ" : "Әзірге қате жоқ. Тест тапсырғанда қате жауаптар осында жиналады."}</div>`}</div>`;
    math(v);
    $("#mf").onchange = (e) => { fs = e.target.value; ft = ""; draw(); };
    $("#mt2").onchange = (e) => { ft = e.target.value; draw(); };
    $("#rv").onclick = () => {
      const pick = list.length ? list : all;
      const due2 = pick.filter((m) => m.s.due <= Date.now()), rest = pick.filter((m) => m.s.due > Date.now());
      startCustom(due2.concat(rest).slice(0, 20).map((m) => m.q), { title: "Қайталау сынағы", mode: "review" });
    };
    v.querySelectorAll("[data-ms]").forEach((b) => (b.onclick = () => { S.qs[b.dataset.ms].m = true; save(); checkAch(); draw(); }));
  };
  draw();
};

// ------------------------------------------------------------------ results / analytics
function lineChart(el, series, max) {
  const draw = () => {
    const W = el.clientWidth || 600, H = 240, pl = 36, pr = 14, pt = 14, pb = 28;
    const n = Math.max(...series.map((s) => s.pts.length), 1);
    const X = (i) => pl + (n === 1 ? (W - pl - pr) / 2 : (i * (W - pl - pr)) / (n - 1));
    const Y = (v) => pt + (1 - v / max) * (H - pt - pb);
    let g = "";
    for (let k = 0; k <= 4; k++) { const val = Math.round((max * k) / 4); g += `<line x1="${pl}" x2="${W - pr}" y1="${Y(val)}" y2="${Y(val)}" stroke="var(--line)"/><text x="${pl - 6}" y="${Y(val) + 4}" text-anchor="end" font-size="11" fill="var(--mute)">${val}</text>`; }
    for (let i = 0; i < n; i++) g += `<text x="${X(i)}" y="${H - 8}" text-anchor="middle" font-size="11" fill="var(--mute)">${i + 1}</text>`;
    series.forEach((s) => {
      if (!s.pts.length) return;
      g += `<polyline fill="none" stroke="${s.c}" stroke-width="2.5" points="${s.pts.map((p, i) => `${X(i)},${Y(p)}`).join(" ")}"/>`;
      s.pts.forEach((p, i) => { g += `<circle cx="${X(i)}" cy="${Y(p)}" r="4" fill="${s.c}"><title>${i + 1}-тест: ${p}</title></circle>`; });
      const li = s.pts.length - 1; g += `<text x="${X(li)}" y="${Y(s.pts[li]) - 9}" text-anchor="middle" font-size="12" font-weight="700" fill="${s.c}">${s.pts[li]}</text>`;
    });
    el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Балл динамикасы">${g}</svg>`;
  };
  draw();
  if (el._ro) el._ro.disconnect();
  el._ro = new ResizeObserver(draw); el._ro.observe(el);
}
VIEWS.results = (v) => {
  const at = S.attempts;
  const full = at.filter((a) => a.mode === "full");
  const scored = at.filter((a) => a.mode !== "review");
  const totOk = at.reduce((s, a) => s + a.ans.filter((x) => x.p === maxPts(Q[x.q] || { k: "single" })).length, 0), totN = at.reduce((s, a) => s + a.ans.length, 0);
  const last = scored[scored.length - 1];
  let tab = "full";
  v.innerHTML = `<h1>Менің нәтижелерім</h1>
   ${at.length ? "" : `<div class="empty" style="margin-bottom:16px">Әзірге нәтиже жоқ. Барлық графиктер мен көрсеткіштер тек сенің нақты тест нәтижелеріңнен құрылады.</div>`}
   <div class="grid g4"><div class="card"><span class="small mute">Соңғы нәтиже</span><div class="big">${last ? `${last.score}<span class="mute" style="font-size:16px">/${last.max}</span>` : "—"}</div></div>
    <div class="card"><span class="small mute">Ең жоғары (толық)</span><div class="big">${full.length ? Math.max(...full.map((a) => a.score)) : "—"}</div></div>
    <div class="card"><span class="small mute">Орташа (толық)</span><div class="big">${full.length ? Math.round(full.reduce((s, a) => s + a.score, 0) / full.length) : "—"}</div></div>
    <div class="card"><span class="small mute">Барлық тест</span><div class="big">${at.length}</div></div>
    <div class="card"><span class="small mute">Дұрыс жауаптар</span><div class="big" style="color:var(--ok)">${totOk}</div></div>
    <div class="card"><span class="small mute">Қате жауаптар</span><div class="big" style="color:var(--bad)">${totN - totOk}</div></div></div>
   <div class="card" style="margin-top:16px"><div class="row sp"><h3 style="margin:0">Балл динамикасы</h3><div class="tabs" id="ct" style="margin:0"><button data-c="full" class="on">Толық сынақ</button>${ORDER.map((s) => `<button data-c="${s}">${SUBJ[s].short}</button>`).join("")}</div></div>
    <div id="growth" style="margin:10px 0;font-weight:700"></div><div class="chartbox" id="chart"></div><div class="small mute" id="clabel"></div></div>
   <h2 style="margin-top:24px">Тақырыптар картасы</h2><div class="legend" style="margin-bottom:10px"><span><i style="background:var(--ok)"></i>Мықты (80%+)</span><span><i style="background:var(--warn)"></i>Орташа (50–79%)</span><span><i style="background:var(--bad)"></i>Әлсіз (&lt;50%)</span><span><i style="background:var(--gray)"></i>Оқылмаған</span></div>
   ${ORDER.map((s) => { const st = topicStats(s), tops = topicsOf(s); const sa = Object.values(st); const acc = pct(sa.reduce((x, y) => x + y.ok, 0), sa.reduce((x, y) => x + y.n, 0)); const times = at.filter((a) => a.per[s] && a.mode !== "review"); const avgT = times.length ? Math.round(times.reduce((x, a) => x + a.dur * (a.per[s].n / a.ans.length), 0) / times.reduce((x, a) => x + a.per[s].n, 0)) : 0;
     const ranked = tops.map((t) => ({ t: t.t, x: st[s + "|" + t.sec + "|" + t.t] })).filter((z) => z.x && z.x.n >= 2).sort((a, b) => pct(b.x.ok, b.x.n) - pct(a.x.ok, a.x.n));
     return `<div class="card" style="margin-bottom:14px"><div class="row sp"><h3 style="margin:0">${SUBJ[s].name}</h3><span class="small mute">Дәлдік ${sa.length ? acc + "%" : "—"} · бір тапсырмаға орташа ${avgT ? avgT + " с" : "—"}</span></div>
      ${ranked.length ? (() => { const strong = ranked.filter((z) => pct(z.x.ok, z.x.n) >= 60).slice(0, 2), weakT = ranked.filter((z) => pct(z.x.ok, z.x.n) < 60).slice(-2).reverse(); return `<p class="small" style="margin:8px 0"><b>Ең мықты:</b> ${strong.length ? strong.map((z) => esc(z.t)).join(", ") : "әзірге жоқ"} · <b>Ең әлсіз:</b> ${weakT.length ? weakT.map((z) => esc(z.t)).join(", ") : "жоқ"}</p>`; })() : ""}
      <div class="heat" style="margin-top:10px">${tops.map((t) => { const x = st[s + "|" + t.sec + "|" + t.t]; const a2 = x ? pct(x.ok, x.n) : 0; return `<div class="h-${level(a2, x ? x.n : 0)}">${esc(t.t)}<div style="font-weight:500;opacity:.85">${x ? a2 + "% · " + x.n : "—"}</div></div>`; }).join("")}</div></div>`; }).join("")}
   <h2 style="margin-top:24px">Тесттер тарихы</h2><div class="scroll"><table class="t stack"><thead><tr><th>Күні</th><th>Тест</th><th>Балл</th><th>Уақыт</th><th></th></tr></thead><tbody>${at.slice().reverse().map((a) => `<tr><td>${fmtDate(a.t)}</td><td>${esc(a.title)}</td><td><b>${a.score}/${a.max}</b></td><td>${fmtTime(a.dur)}</td><td><button class="btn ghost sm" data-open="${a.id}">Талдау</button></td></tr>`).join("") || `<tr><td colspan="5">—</td></tr>`}</tbody></table></div>`;
  const drawChart = () => {
    let pts, max, label;
    if (tab === "full") { pts = full.map((a) => a.score); max = 120; label = "Толық байқау сынақтары (120 балдан)"; }
    else { pts = at.filter((a) => (a.mode === "full" || a.mode === "subject") && a.per[tab]).map((a) => a.per[tab].s); max = SUBJ[tab].max; label = `${SUBJ[tab].name}: толық және пәндік сынақтар (${max} балдан)`; }
    $("#clabel").textContent = label;
    const ch = $("#chart");
    if (!pts.length) { ch.innerHTML = `<div class="empty">Бұл бағыт бойынша сынақ әлі тапсырылмаған</div>`; $("#growth").textContent = ""; return; }
    lineChart(ch, [{ pts, c: tab === "full" ? "#2f6bff" : SUBJ[tab].color }], max);
    if (pts.length > 1) {
      const dlt = pts[pts.length - 1] - pts[0], per = pts[0] ? Math.round((dlt / pts[0]) * 100) : 0, avgG = (dlt / (pts.length - 1)).toFixed(1).replace(".", ",");
      const wk = (tab === "full" ? full : at.filter((a) => a.per[tab])).filter((a) => Date.now() - a.t < 7 * 864e5).length;
      $("#growth").innerHTML = dlt > 0 ? `<span style="color:var(--ok)">Сенің нәтижең +${dlt} балға өсті!</span> <span class="small mute">(+${per}% · орташа өсім ${avgG} балл/сынақ · соңғы 7 күнде ${wk} сынақ)</span>` : `<span>Өзгеріс: ${dlt} балл</span> <span class="small mute">(${per}% · соңғы 7 күнде ${wk} сынақ)</span>`;
    } else $("#growth").innerHTML = `<span class="small mute">Өсімді көру үшін кемінде екі сынақ қажет.</span>`;
  };
  $("#ct").querySelectorAll("button").forEach((b) => (b.onclick = () => { tab = b.dataset.c; $("#ct").querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b)); drawChart(); }));
  drawChart();
  v.querySelectorAll("[data-open]").forEach((b) => (b.onclick = () => { EX = { done: true, result: b.dataset.open }; location.hash = "exam"; }));
};

// ------------------------------------------------------------------ leaderboard
function myBoard() {
  const c = S.attempts.filter((a) => a.counted);
  const fulls = c.filter((a) => a.mode === "full");
  const subj = {}; ORDER.forEach((s) => { const xs = c.filter((a) => a.per[s] && (a.mode === "full" || a.s === s)).map((a) => a.per[s].s); if (xs.length) subj[s] = Math.max(...xs); });
  const wk = {}, mo = {};
  fulls.forEach((a) => { const w = weekKey(a.t), m = monthKey(a.t); wk[w] = Math.max(wk[w] || 0, a.score); mo[m] = Math.max(mo[m] || 0, a.score); });
  return { nick: (S.profile && S.profile.nick) || "Оқушы", best: fulls.length ? Math.max(...fulls.map((a) => a.score)) : null, first: fulls.length ? fulls[0].score : null, last: fulls.length ? fulls[fulls.length - 1].score : null, tests: c.length, subj, wk, mo, upd: Date.now() };
}
async function pushBoard() {
  if (!DB || !UID || !S.profile) return;
  try {
    if (S.profile.hide) { await DB.doc(`leaderboard/${UID}`).delete(); return; }
    await DB.doc(`leaderboard/${UID}`).set(myBoard());
  } catch (e) { console.warn("board", e); }
}
async function loadBoard() {
  if (!DB) return null;
  try { const snap = await DB.collection("leaderboard").get(); return snap.docs.map((d) => ({ id: d.id, ...d.data() })); } catch (e) { console.warn(e); return null; }
}
VIEWS.rating = (v) => {
  let tab = "all";
  v.innerHTML = `<h1>Рейтинг</h1><p class="mute">Рейтинг тек байқау сынақтарының <b>алғашқы талпыныстарымен</b> есептеледі: бір нұсқаны қайта тапсыру ұпайды жасанды түрде көбейтпейді. Мұнда тек нақты қатысушылар көрсетіледі — ойдан шығарылған оқушылар жоқ.</p>
   <div class="tabs" id="rt"><button data-r="all" class="on">Жалпы</button><button data-r="week">Апталық</button><button data-r="month">Айлық</button>${ORDER.map((s) => `<button data-r="${s}">${SUBJ[s].name}</button>`).join("")}</div>
   <div class="grid g2" style="grid-template-columns:minmax(0,2fr) minmax(0,1fr)"><div class="card" id="rb"><div class="empty">Рейтинг жүктелуде…</div></div><div class="card" id="rme"></div></div>
   <p class="note">Платформадағы жаттығу нәтижелері ресми ҰБТ нәтижелерінен бөлек. Рейтингте тек лақап ат көрсетіледі; оны профильде өзгертуге немесе рейтингтен жасырынуға болады.</p>`;
  const draw = (rows) => {
    const rb = $("#rb"), me = $("#rme");
    const mine = myBoard();
    if (!rows) {
      rb.innerHTML = `<div class="empty">Ортақ рейтинг қазір қолжетімсіз: ол басқа қатысушылармен ортақ сақтау қосылғанда ғана жұмыс істейді. Төменде өз көрсеткіштерің.</div>`;
    }
    const wk = weekKey(Date.now()), mk = monthKey(Date.now());
    const val = (r) => tab === "all" ? r.best : tab === "week" ? (r.wk || {})[wk] : tab === "month" ? (r.mo || {})[mk] : (r.subj || {})[tab];
    const maxV = tab === "all" || tab === "week" || tab === "month" ? 120 : SUBJ[tab].max;
    let list = (rows || []).filter((r) => val(r) != null).sort((a, b) => val(b) - val(a) || (b.tests || 0) - (a.tests || 0));
    const pos = list.findIndex((r) => r.id === UID);
    if (rows) rb.innerHTML = list.length ? list.slice(0, 50).map((r, i) => { const imp = r.first != null && r.last != null ? r.last - r.first : null; const hue = [...(r.nick || "?")].reduce((h, c) => h + c.charCodeAt(0), 0) % 360;
        return `<div class="lb ${r.id === UID ? "me" : ""}"><b style="font-size:18px">${i + 1}</b><div class="av" style="background:hsl(${hue} 60% 45%)">${esc((r.nick || "?").slice(0, 1).toUpperCase())}</div><div><b>${esc(r.nick || "Оқушы")}</b><div class="small mute">${r.tests || 0} сынақ${imp != null && tab === "all" ? ` · өсім ${imp >= 0 ? "+" : ""}${imp}` : ""}</div></div><b style="font-size:18px">${val(r)}</b><span class="small mute">/${maxV}</span></div>`; }).join("")
      : `<div class="empty">Бұл рейтингте әзірге ешкім жоқ. ${tab === "week" ? "Осы аптада" : tab === "month" ? "Осы айда" : ""} байқау сынағын бірінші болып тапсыр!</div>`;
    const myV = val(mine);
    const lastWeek = (mine.wk || {})[weekKey(Date.now() - 7 * 864e5)];
    me.innerHTML = `<h3>Менің орным</h3>${S.profile.hide ? `<p class="mute small">Сен рейтингтен жасырынғансың.</p>` : ""}
      <div class="kv"><span class="mute">Орын</span><b>${pos >= 0 ? pos + 1 : "—"}</b><span class="mute">Жоғарыда</span><b>${pos >= 0 ? pos : "—"}</b><span class="mute">Төменде</span><b>${pos >= 0 ? list.length - pos - 1 : "—"}</b>
      <span class="mute">Менің ұпайым</span><b>${myV != null ? myV + "/" + maxV : "—"}</b><span class="mute">Есептелген сынақ</span><b>${mine.tests}</b>
      <span class="mute">Өткен аптамен салыстыру</span><b>${tab === "week" && myV != null && lastWeek != null ? (myV - lastWeek >= 0 ? "+" : "") + (myV - lastWeek) : "—"}</b></div>`;
  };
  $("#rt").querySelectorAll("button").forEach((b) => (b.onclick = () => { tab = b.dataset.r; $("#rt").querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b)); draw(boardCache); }));
  draw(boardCache);
  loadBoard().then((rows) => { boardCache = rows; if (location.hash === "#rating") draw(rows); });
};

// ------------------------------------------------------------------ achievements
const ACH = [
  ["first", "Алғашқы тест", "Бірінші тестті аяқтау", () => S.attempts.length >= 1],
  ["t10", "10 тест орындады", "Кез келген 10 тест", () => S.attempts.length >= 10],
  ["q100", "100 сұрақ шешті", "Барлығы 100 тапсырмаға жауап беру", () => Object.values(S.act).reduce((s, d) => s + d.q, 0) >= 100],
  ["s7", "7 күн қатарынан оқыды", "Бір апта үзбей жаттығу", () => streak() >= 7],
  ["acc90", "90% дұрыс жауап", "Кемінде 10 тапсырмалы тестте 90%+", () => S.attempts.some((a) => a.ans.length >= 10 && pct(a.score, a.max) >= 90)],
  ["p100", "100 балл жинады", "Толық байқау сынағында 100+ балл", () => S.attempts.some((a) => a.mode === "full" && a.score >= 100)],
  ["rec", "Жеке рекорд", "Толық сынақта алдыңғы ең жақсы нәтижені жаңарту", () => { const f = S.attempts.filter((a) => a.mode === "full"); return f.some((a, i) => i > 0 && a.score > Math.max(...f.slice(0, i).map((x) => x.score))); }],
  ["topic", "Тақырыпты толық меңгерді", "Бір тақырыпта кемінде 10 жауап, 90%+ дәлдік", () => Object.values(topicStats()).some((x) => x.n >= 10 && pct(x.ok, x.n) >= 90)],
  ["mist", "Қатемен дос", "10 қатені меңгерілді деп белгілеу", () => Object.values(S.qs).filter((s) => s.m).length >= 10],
  ["read", "Білімқұмар", "5 бөлімнің теориясын оқу", () => Object.keys(S.lessons).length >= 5],
];
function checkAch() {
  let got = 0;
  ACH.forEach(([id, n, , f]) => { try { if (!S.ach[id] && f()) { S.ach[id] = Date.now(); S.xp += 20; got++; toast("Жаңа жетістік: " + n); } } catch (e) {} });
  if (got) save();
}
VIEWS.achievements = (v) => {
  checkAch();
  v.innerHTML = `<h1>Жетістіктер</h1><p class="mute">XP — оқу белсенділігі үшін беріледі (дұрыс жауап +1, тест +10, теория +5, жетістік +20). XP тест балын алмастырмайды және рейтингке әсер етпейді.</p>
   <div class="card" style="margin-bottom:16px"><div class="row sp"><b>${S.xp} XP</b><span class="mute">${Object.keys(S.ach).length}/${ACH.length} жетістік</span></div><div class="bar" style="margin-top:8px"><i style="width:${pct(Object.keys(S.ach).length, ACH.length)}%"></i></div></div>
   <div class="grid g3">${ACH.map(([id, n, d]) => `<div class="ach ${S.ach[id] ? "got" : ""}"><div class="ic">${S.ach[id] ? "✓" : "·"}</div><div><b>${n}</b><div class="small mute">${d}${S.ach[id] ? " · " + fmtDate(S.ach[id]) : ""}</div></div></div>`).join("")}</div>`;
};

// ------------------------------------------------------------------ AI assistant
let aiSeed = null, chat = [];
const AI_SYS = `Сен — Qadam ENT платформасындағы ҰБТ-ға дайындық бойынша жеке оқу көмекшісісің. Тек қазақ тілінде, жоғары сынып оқушысына түсінікті, қысқа әрі нақты жаз. Пәндер: математика, Қазақстан тарихы, информатика (Python). Формулаларды $...$ ішінде LaTeX түрінде жаз. Ережелер: 1) Ұғымды түсіндір, керекті формулаларды көрсет, шешілген мысал келтір. 2) Ұқсас жаттығу тапсырмасын берсең, оқушы жауап бермейінше дұрыс жауапты АШПА. 3) Тарихи даталар мен фактілерде сенімді болмасаң, оны ашық айт, ойдан шығарма. 4) Markdown кестелерін қолданба; тізімдер үшін жай нөмірлеу жеткілікті.`;
VIEWS.ai = (v) => {
  v.innerHTML = `<h1>AI жеке оқу көмекшісі</h1><p class="mute">Математика есептерін, тарихи оқиғаларды, Python кодын түсіндіреді; қатеңді талдайды; ұқсас жаттығу мен апталық оқу жоспарын құрады.</p>
   <div class="row" id="presets"></div><div class="chat" id="ch"></div>
   <form id="af" class="row" style="align-items:flex-end"><div style="flex:1;min-width:220px"><label for="aq">Сұрағың</label><textarea id="aq" rows="2" placeholder="Мысалы: Логарифмдік теңдеуді қалай шығарамын?"></textarea></div><button class="btn" type="submit" id="send">Жіберу</button></form>
   <p class="note">AI жауаптарында қате болуы мүмкін. AI жасаған тапсырмалар ресми базаға тексерусіз енгізілмейді.</p>`;
  const presets = ["Логарифмдік теңдеуді қалай шығарамын?", "Маған әлсіз тақырыптарыма қарай апталық оқу жоспарын құр", "Python-да рекурсия деген не? Мысал келтір", "Қазақ хандығының құрылуын қысқаша түсіндір"];
  $("#presets").innerHTML = presets.map((p, i) => `<button class="btn ghost sm" data-p="${i}">${esc(p)}</button>`).join("");
  const box = $("#ch");
  const drawChat = () => { box.innerHTML = ""; chat.forEach((m) => { const d = document.createElement("div"); d.className = "msg " + (m.role === "user" ? "u" : "a"); d.textContent = m.content; box.appendChild(d); if (m.role !== "user") math(d); }); };
  drawChat();
  if (!SAMPLE) { $("#af").innerHTML = `<div class="empty" style="width:100%">AI көмекші бұл жерде қолжетімсіз: ол Claude-та ашылған кезде ғана жұмыс істейді.</div>`; $("#presets").innerHTML = ""; return; }
  let busy = false;
  const ask = async (text, ctxNote) => {
    if (busy || !text.trim()) return; busy = true; $("#send").disabled = true;
    chat.push({ role: "user", content: text });
    drawChat();
    const out = document.createElement("div"); out.className = "msg a"; out.textContent = "Ойланып жатыр…"; box.appendChild(out);
    const weak = Object.values(topicStats()).filter((x) => x.n >= 2).sort((a, b) => pct(a.ok, a.n) - pct(b.ok, b.n)).slice(0, 5).map((x) => `${SUBJ[x.s].name}: ${x.t} (${pct(x.ok, x.n)}%)`).join("; ");
    const msgs = chat.slice(-10).map((m) => ({ role: m.role, content: m.content }));
    msgs[0] = { role: "user", content: AI_SYS + (weak ? `\nОқушының әлсіз тақырыптары (нақты нәтижелері бойынша): ${weak}.` : "") + (ctxNote ? "\n" + ctxNote : "") + "\n\n" + msgs[0].content };
    if (msgs[0].role !== "user") msgs.unshift({ role: "user", content: AI_SYS });
    try {
      const res = await SAMPLE(msgs, { cache: false, onText: ({ text }) => { out.textContent = text; } });
      out.textContent = res.text; chat.push({ role: "assistant", content: res.text }); math(out);
    } catch (e) {
      out.textContent = e && e.code === "rate_limited" ? "Сұраулар тым көп — сәл күтіп, қайта жібер." : e && e.code === "not_granted" ? "AI көмекшіге рұқсат берілмеді." : "AI жауап бере алмады. Кейінірек қайталап көр.";
      chat.pop();
    }
    busy = false; const sb = $("#send"); if (sb) sb.disabled = false;
  };
  $("#af").onsubmit = (e) => { e.preventDefault(); const t = $("#aq").value; $("#aq").value = ""; ask(t); };
  v.querySelectorAll("[data-p]").forEach((b) => (b.onclick = () => ask(presets[+b.dataset.p])));
  if (aiSeed) {
    const { q, r } = aiSeed; aiSeed = null;
    const plain = (h) => { const d = document.createElement("div"); d.innerHTML = h; return d.textContent; };
    const cor = q.k === "multi" ? q.a.map((i) => q.o[i]).join("; ") : q.k === "match" ? q.L.map((l, i) => `${l} → ${q.R[q.a[i]]}`).join("; ") : q.o[q.a];
    const note = `Талдауға арналған тапсырма (${SUBJ[q.s].name}, ${q.t}): ${plain(q.q)}${q.c ? "\nКод:\n" + q.c : ""}${q.g ? "\nМәнмәтін: " + plain(CTX[q.g].text) : ""}\nНұсқалар: ${(q.o || q.R).map(plain).join(" | ")}\nОқушының жауабы: ${plain(respText(q, r))}\nДұрыс жауап: ${plain(cor)}\nПлатформа түсіндірмесі: ${plain(q.x)}`;
    ask("Осы тапсырмада неге қателестім? Қадамдап түсіндіріп, ұқсас бір жаттығу бер (жауабын бірден айтпа).", note);
  }
};

// ------------------------------------------------------------------ platform capabilities
async function connect() {
  if (!window.claude || !window.claude.use) return;
  const use = (n) => Promise.race([window.claude.use(n).catch(() => null), new Promise((r) => setTimeout(() => r(null), 20000))]);
  use("sample").then((x) => { SAMPLE = x || null; if (location.hash === "#ai") go(); });
  try {
    const [db, user] = await Promise.all([use("db"), use("user")]);
    if (user) { USER = user; try { UID = await user.id(); } catch (e) { UID = null; } }
    if (db && UID) {
      DB = db;
      await pullRemote();
    }
    renderNav();
    const r = location.hash.slice(1);
    if (["home", "", "profile", "welcome", "ai", "rating", "results"].includes(r)) go();
  } catch (e) { console.warn("connect", e); }
}
async function pullRemote() {
  try {
    const snap = await DB.doc(`data/users/${UID}/core`).get();
    if (snap.exists) {
      const rc = snap.data();
      if ((rc.upd || 0) > (S.upd || 0)) {
        Object.assign(S, { profile: rc.profile || S.profile, qs: rc.qs || {}, act: rc.act || {}, lessons: rc.lessons || {}, ach: rc.ach || {}, xp: rc.xp || 0, lastLesson: rc.lastLesson || null, upd: rc.upd });
      } else if (S.profile) pushCore();
    } else if (S.profile) pushCore();
    const as = await DB.collection(`data/users/${UID}/lists/attempts`).get();
    const have = new Set(S.attempts.map((a) => a.id));
    const remote = as.docs.map((d) => d.data());
    remote.forEach((a) => { if (!have.has(a.id)) S.attempts.push(a); });
    const rids = new Set(remote.map((a) => a.id));
    S.attempts.filter((a) => !rids.has(a.id)).forEach(pushAttempt);
    S.attempts.sort((a, b) => a.t - b.t);
    try { localStorage.setItem(LS, JSON.stringify(S)); } catch (e) {}
    pushBoard();
  } catch (e) { console.warn("pull", e); }
}

// ------------------------------------------------------------------ boot
async function fetchJSON(url, onProg) {
  const res = await fetch(url);
  if (!res.body || !res.body.getReader) return res.json();
  const rd = res.body.getReader(); const chunks = []; let got = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; chunks.push(value); got += value.length; onProg && onProg(got); }
  const all = new Uint8Array(got); let o = 0; chunks.forEach((c) => { all.set(c, o); o += c.length; });
  return JSON.parse(new TextDecoder().decode(all));
}
async function boot() {
  S = loadLocal();
  renderNav();
  $("#menu").onclick = () => $("#side").classList.toggle("open");
  try {
    const [bank, content] = await Promise.all([fetchJSON("bank.json", (n) => { const p = $("#bootp"); if (p) p.textContent = Math.round(n / 1024) + " КБ"; }), fetchJSON("content.json")]);
    BANK = bank; CONTENT = content;
  } catch (e) { $("#view").innerHTML = `<div class="empty">Сұрақтар базасы жүктелмеді. Бетті жаңартып көр.</div>`; return; }
  BANK.questions.forEach((q) => (Q[q.id] = q));
  BANK.contexts.forEach((c) => (CTX[c.id] = c));
  if (S.live && !S.live.done && S.live.items && S.live.items.every((id) => Q[id])) EX = S.live; else S.live = null;
  window.addEventListener("hashchange", go);
  go();
  connect();
}
document.addEventListener("DOMContentLoaded", boot);
})();
