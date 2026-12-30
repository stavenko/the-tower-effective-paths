// All paths are computed on the server once, at upload time (or when the
// settings change). Switching tabs/paths only re-renders local data.
const $ = (s) => document.querySelector(s);
const state = { data: null, tab: null, path: null, view: "path" };

const KIND = {
  lab: "Лаба", wsplus: "WS+", card_mastery: "Мастерия карты", module: "Модуль",
  uw: "UW", uw_plus: "UW+", vault: "Vault", bot: "Бот", perk: "Перк", other: "",
};
const UNIT = { days: "дн.", stones: "камней", keys: "ключей", coins: "монет" };

function fmtNum(x) {
  if (x == null || !isFinite(x)) return "—";
  const a = Math.abs(x);
  const suf = [[1e33,"D"],[1e30,"N"],[1e27,"O"],[1e24,"S"],[1e21,"s"],[1e18,"Q"],[1e15,"q"],[1e12,"T"],[1e9,"B"],[1e6,"M"],[1e3,"K"]];
  for (const [v, s] of suf) if (a >= v) return (x / v).toFixed(2).replace(/\.?0+$/, "") + s;
  return a >= 100 ? x.toFixed(0) : a >= 1 ? x.toFixed(2).replace(/\.?0+$/, "") : x.toPrecision(3);
}
// days -> "1г 2мес 1нед 3д" (year = 365 d, month = 30 d, week = 7 d); < 1 day -> hours/minutes
function fmtDays(days) {
  if (days == null || !isFinite(days)) return "—";
  if (days <= 0) return "0";
  if (days < 1) {
    const m = Math.round(days * 1440);
    return m >= 60 ? `${Math.floor(m / 60)}ч ${m % 60}м` : `${Math.max(m, 1)}м`;
  }
  if (days >= 365 * 1000) return `≈${fmtNum(days / 365)} лет`;
  let d = Math.round(days);
  const parts = [];
  for (const [n, u] of [[365, "г"], [30, "мес"], [7, "нед"], [1, "д"]]) {
    const k = Math.floor(d / n); d -= k * n;
    if (k) parts.push(k + u);
  }
  return parts.slice(0, 3).join(" ");
}
function fmtDur(sec) { return sec ? fmtDays(sec / 86400) : "—"; }
function fmtPct(x) { return x == null || !isFinite(x) ? "—" : (x >= 0.01 || x === 0 ? x.toFixed(2) : x.toPrecision(2)) + "%"; }
function costText(c, unit) {
  if (!c) return "—";
  if (unit === "stones") return fmtNum(c.stones) + " ⧌";
  if (unit === "keys") return fmtNum(c.keys) + " 🗝";
  return fmtNum(c.coins);
}
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));

function setStatus(msg, err = false) { const el = $("#status"); el.textContent = msg; el.className = "status" + (err ? " error" : ""); }

async function api(url, opts) {
  const r = await fetch(url, opts);
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.detail || `Ошибка ${r.status}`);
  return body;
}

function load(data) {
  state.data = data;
  state.parts = new Map();                     // fetched path variants / profile pages (promises)
  state.done = new Map();                      // ... and their values once here
  if (location.search) history.replaceState(null, "", location.pathname);
  if (!state.tab) state.tab = "profile";
  const profs = data.profiles || [];
  if (!state.f || (profs.length && !profs.some((p) => p.index === state.f.profile))) state.f = {
    profile: profs.some((p) => p.index === data.profile_current) ? data.profile_current : profs[0]?.index,
    cost_mode: data.settings.cost_mode, steps: data.settings.steps,
    hp_include_wall: !!(data.settings.extra || {}).hp_include_wall,
    regen_include_wall: !!(data.settings.extra || {}).regen_include_wall,
  };
  fillSettings(data.settings);
  $("#app").hidden = false;
  setStatus(data.compute_ms > 0 ? `Готово: все пути посчитаны за ${data.compute_ms} мс` : "Готово: все пути посчитаны");
  render();
}

// paths come in variants (cost mode, wall toggles); the page picks the one that
// matches the current settings and shows the first N steps
const LOCAL_KEYS = ["cost_mode", "hp_include_wall", "regen_include_wall"];
function pathsOfTab(tab) {
  const seen = new Set();
  return state.data.paths.filter((p) => p.tab === tab && !seen.has(p.id) && seen.add(p.id));
}
// the path shows STEP_PAGE steps; "ещё 10 шагов" adds more (new path -> back to STEP_PAGE)
const STEP_PAGE = 10;
// one part of the stored result (a path variant, a profile page), fetched once
function part(key) {
  if (!state.parts.has(key)) {
    const pr = api(`/api/players/${state.data.id}/part?key=${encodeURIComponent(key)}`);
    pr.then((v) => state.done.set(key, v), () => state.parts.delete(key));
    state.parts.set(key, pr);
  }
  return state.parts.get(key);
}
// the index entry of path `id` that matches the filters (menu, filters need only this)
function curEntry(id) {
  const f = state.f || {};
  const all = state.data.paths.filter((x) => x.id === id);
  return all.find((x) => Object.entries(x.variant || {}).every(([k, v]) => f[k] === undefined || f[k] === v)) || all[0] || null;
}
async function curPath(id) {
  const e = curEntry(id);
  if (!e) return null;
  if (e.error) return e;
  const p = await part(e.key);
  const n = state.shown || STEP_PAGE;
  return p.steps.length > n ? { ...p, steps: p.steps.slice(0, n), more: true } : p;
}

function render() {
  const d = state.data;
  $("#side").innerHTML =
    `<a class="item ${state.tab === "profile" ? "on" : ""}" data-tab="profile">Профиль</a>` +
    d.tabs.map((t) => `<div class="group">${esc(t.title)}</div>` + pathsOfTab(t.id).map((p) =>
      `<a class="item ${p.id === state.path && t.id === state.tab ? "on" : ""}" data-tab="${t.id}" data-path="${p.id}">${esc(p.title)}</a>`).join("") +
      (t.id === "econ" && d.sync ? `<a class="item ${state.path === SYNC ? "on" : ""}" data-tab="econ" data-path="${SYNC}">Синхронизация</a>` : "")).join("") +
    `<div class="group">Калькуляторы</div>` + CALCS.map(([id, title]) =>
      `<a class="item ${state.tab === "calc" && state.path === id ? "on" : ""}" data-tab="calc" data-path="${id}">${title}</a>`).join("");
  $("#menu").hidden = false;
  showFilters(null);
  if (state.tab === "profile") { $("#title").textContent = "Профиль"; $("#paths").innerHTML = profileButtons(); renderProfile(); return; }
  if (state.tab === "calc") {
    if (!CALCS.find(([id]) => id === state.path)) state.path = CALCS[0][0];
    $("#title").textContent = `Калькуляторы · ${CALCS.find(([id]) => id === state.path)[1]}`;
    $("#paths").innerHTML = ""; renderCalc(); return;
  }
  if (state.path === SYNC) {
    $("#title").textContent = "Экономика · Синхронизация"; $("#paths").innerHTML = "";
    showFilters(null); renderSync(); return;
  }
  const ps = pathsOfTab(state.tab);
  if (!ps.find((p) => p.id === state.path)) state.path = ps[0]?.id ?? null;
  const tab = d.tabs.find((t) => t.id === state.tab);
  $("#title").textContent = `${tab ? tab.title : ""} · ${ps.find((p) => p.id === state.path)?.title ?? ""}`;
  $("#paths").innerHTML = ps.length ? "" : `<span class="empty">Пути этой вкладки ещё не реализованы</span>`;
  renderView();
}

async function renderView() {
  const e = curEntry(state.path);
  showFilters(e);                               // only the settings that act on this path
  const v = $("#view");
  if (!e) { v.innerHTML = ""; return; }
  const ticket = (state.ticket = (state.ticket || 0) + 1);
  if (!state.done.has(e.key)) v.innerHTML = `<p class="empty">Загружаю путь…</p>`;
  let p;
  try { p = await curPath(state.path); } catch (err) { v.innerHTML = `<p class="status error">${esc(err.message)}</p>`; return; }
  if (ticket !== state.ticket) return;          // the page moved on meanwhile
  if (!p) { v.innerHTML = ""; return; }
  if (p.error) { v.innerHTML = `<p class="status error">Ошибка расчёта: ${esc(p.error)}</p>`; return; }
  const last = p.steps[p.steps.length - 1];
  const total = last ? last.cumulative : null;
  const totalCost = !total ? "—" : p.unit === "days" ? `${fmtDays(total.days)} · ${fmtNum(total.coins)} монет`
    : costText(total, p.unit);
  v.innerHTML = `
    <p class="desc">${esc(p.description || "")}</p>
    <div class="summary">
      <div>Шагов<b>${p.steps.length}</b></div>
      <div>Прирост ${esc(p.objective_label)}<b class="gain">${last ? "+" + fmtPct(last.value_vs_start_pct) : "—"}</b></div>
      <div>Всего потребует<b>${totalCost}</b></div>
      ${p.unit === "days" ? `<div>Монет в час<b>${fmtNum(state.data.settings.coin_per_hour)}</b></div>` : ""}
    </div>
    <div class="subtabs">
      <a data-view="path" class="${state.view === "path" ? "on" : ""}">Что качать дальше</a>
      <a data-view="now" class="${state.view === "now" ? "on" : ""}">Текущие уровни и цены</a>
    </div>
    <div class="tablewrap">${state.view === "path" ? pathTable(p) : nowTable(p)}</div>
    ${state.view === "path" && p.more ? `<button type="button" id="more-steps" class="ghost more">Ещё 10 шагов</button>` : ""}`;
}

function pathTable(p) {
  if (!p.steps.length) return `<p class="empty">Нечего качать: все апгрейды недоступны или на максимуме.</p>`;
  const timeCols = p.unit === "days";
  const ncol = timeCols ? 8 : 6;
  const sel = state.sel != null && state.sel < p.steps.length ? state.sel : null;
  return `<table class="pick"><thead><tr>
    <th>#</th><th class="l">Апгрейд</th><th>Уровень</th><th>Цена</th>
    ${timeCols ? "<th>Время лабы</th><th>Шаг</th>" : ""}
    <th>Прирост</th><th>ROI</th>
  </tr></thead><tbody>${p.steps.map((s, i) => `<tr data-i="${i}" class="${sel != null && i <= sel ? "upto" : ""}">
    <td>${i + 1}</td>
    <td class="l">${esc(s.name)} <small>${esc(KIND[s.kind] ?? s.kind)}</small>${info(s.purpose)}</td>
    <td>${s.level_to}</td>
    <td>${costText(s.cost, p.unit)}</td>
    ${timeCols ? `<td>${fmtDur(s.duration_s)}</td><td>${fmtDays(s.metric)}</td>` : ""}
    <td class="gain">+${fmtPct(s.gain_pct)}</td>
    <td>${fmtNum(s.roi * 100)}%/${UNIT[p.unit] ?? ""}</td></tr>${i === sel ? stepTotal(p, i, ncol) : ""}`).join("")}</tbody></table>`;
}

// the total of steps 1..i, shown under the picked row
function stepTotal(p, i, ncol) {
  const st = p.steps.slice(0, i + 1), c = st[i].cumulative || {};
  const items = [["Шагов", i + 1], [`Прирост ${esc(p.objective_label)}`, `<span class="gain">+${fmtPct(st[i].value_vs_start_pct)}</span>`]];
  if (p.unit === "days") items.push(["Всего потребует", fmtDays(c.days)]);
  if (c.coins) items.push(["Монеты", fmtNum(c.coins)]);
  if (c.seconds) items.push(["Время лаб", fmtDur(c.seconds)]);
  if (c.stones) items.push(["Камни", fmtFull(c.stones)]);
  if (c.keys) items.push(["Ключи", fmtFull(c.keys)]);
  // what is bought: each upgrade once, from its first level to its last
  const by = new Map();
  for (const s of st) {
    const e = by.get(s.name) || { name: s.name, kind: s.kind, from: s.level_from, to: s.level_to, n: 0 };
    e.to = s.level_to; e.n++; by.set(s.name, e);
  }
  // grouped by kind: a card per kind, a row per upgrade with its target level
  const groups = new Map();
  for (const e of by.values()) {
    const k = { lab: "Лабы", card_mastery: "Мастерии карт", module: "Модули", bot: "Боты", perk: "Перки", other: "Прочее" }[e.kind]
      ?? KIND[e.kind] ?? e.kind;
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(e);
  }
  const list = [...groups].map(([k, es]) => `<div class="buy-card"><div class="buy-k">${esc(k)}</div>
    ${es.map((e) => `<div class="buy"><span class="buy-n">${esc(e.name)}</span>
      <span class="buy-l"><small>${e.from} →</small> <b>${e.to}</b> ур.</span></div>`).join("")}</div>`).join("");
  return `<tr class="sumrow"><td colspan="${ncol}">
    <div class="summary">${items.map(([k, v]) => `<div>${k}<b>${v}</b></div>`).join("")}</div>
    <div class="buys-h">Качать до</div><div class="buys">${list}</div></td></tr>`;
}

// "what for": an (i) icon with a tooltip (hover, tap or keyboard focus)
function info(text) {
  return text ? ` <button type="button" class="info" data-tip="${esc(text)}" aria-label="${esc(text)}">i</button>` : "";
}
const tip = document.createElement("div");
tip.className = "tip"; tip.hidden = true; document.body.appendChild(tip);
function showTip(el) {
  tip.textContent = el.dataset.tip; tip.hidden = false;
  const r = el.getBoundingClientRect(), w = Math.min(320, innerWidth - 16);
  tip.style.maxWidth = w + "px";
  tip.style.left = Math.max(8, Math.min(r.left, innerWidth - tip.offsetWidth - 8)) + "px";
  const below = r.bottom + 6;
  tip.style.top = (below + tip.offsetHeight > innerHeight ? r.top - tip.offsetHeight - 6 : below) + "px";
}
document.addEventListener("mouseover", (e) => { const el = e.target.closest?.(".info"); if (el) showTip(el); });
document.addEventListener("mouseout", (e) => { if (e.target.closest?.(".info") && document.activeElement !== e.target) tip.hidden = true; });
document.addEventListener("focusin", (e) => { if (e.target.classList?.contains("info")) showTip(e.target); });
document.addEventListener("focusout", (e) => { if (e.target.classList?.contains("info")) tip.hidden = true; });
document.addEventListener("scroll", () => { tip.hidden = true; }, true);
document.addEventListener("click", (e) => {     // touch: iOS does not focus buttons on tap
  const el = e.target.closest?.(".info");
  if (el) { e.preventDefault(); showTip(el); } else tip.hidden = true;
});

function nowTable(p) {
  return `<table><thead><tr>
    <th class="l">Апгрейд</th><th>Уровень</th><th>Макс.</th><th>Стоимость</th>
    ${p.unit === "days" ? "<th>Время лабы</th>" : ""}
  </tr></thead><tbody>${p.upgrades.map((u) => `<tr class="${u.available ? "" : "na"}">
    <td class="l">${esc(u.name)} <small>${esc(KIND[u.kind] ?? u.kind)}</small>${info(u.purpose)}</td>
    <td>${u.level}</td><td>${u.max_level ?? "—"}</td>
    <td>${u.available ? costText(u.next_cost, p.unit) : "недоступно"}</td>
    ${p.unit === "days" ? `<td>${u.available ? fmtDur(u.next_cost.seconds) : "—"}</td>` : ""}</tr>`).join("")}</tbody></table>`;
}

// ---------------------------------------------------------------- profile
const PROFILE_COLS = {
  labs: [["name", "Лаба", "l"], ["level", "Ур."], ["max_level", "Макс."], ["next_cost", "Цена след.", "num"], ["next_duration_s", "Время след.", "dur"], ["unlock_tier", "Тир"], ["tier_list", "Оценка"]],
  workshop: [["name", "Апгрейд", "l"], ["level", "Ур."], ["max_level", "Макс."], ["value", "Значение", "num"]],
  workshop_plus: [["name", "Апгрейд", "l"], ["level", "Ур."], ["max_level", "Макс."], ["next_cost", "Цена след.", "num"], ["invested", "Вложено", "num"]],
  uws: [["group", "UW", "l"], ["name", "Стат", "l"], ["level", "Ур."], ["max_level", "Макс."], ["value", "Значение", "num"], ["next_value", "След.", "num"], ["next_cost", "Камней", "num"]],
  cards: [["name", "Карта", "l"], ["level", "Ур."], ["value", "Значение", "num"], ["mastery_level", "Мастерия", "mast"], ["mastery_value", "Бонус мастерии", "num"]],
  modules: [["slot", "Слот", "l"], ["name", "Модуль", "l"], ["rarity", "Редкость", "l"], ["level", "Ур."], ["main_stat_per_level", "Стат/ур.", "num"]],
  vault: [["name", "Апгрейд", "l"], ["tree", "Ветка", "l"], ["level", "Ур."], ["max_level", "Макс."], ["value", "Значение", "num"], ["next_cost", "Ключей", "num"]],
  bots: [["group", "Бот", "l"], ["name", "Стат", "l"], ["level", "Ур."], ["value", "Значение", "num"], ["next_cost", "Медалей", "num"]],
  relics: [["name", "Бонус", "l"], ["value", "Сумма", "pct"]],
  guardians: [["group", "Чип", "l"], ["name", "Стат", "l"], ["level", "Ур."], ["value", "Значение", "num"], ["next_cost", "Битов", "num"]],
};
state.section = "labs";
state.onlyOwned = true;
function profileButtons() {
  return state.data.profile.sections.map((s) =>
    `<button data-section="${s.id}" aria-pressed="${s.id === state.section}">${esc(s.title)}</button>`).join("");
}
function cellVal(v, kind, r = {}) {
  if (v === "Max") return `<span class="hl">качать нечего</span>`;
  if (kind === "mast") return r.mastery_unlocked ? `<span class="hl">открыта · ур. ${esc(v ?? 0)}</span>` : "—";
  if (v == null || v === "") return "—";
  if (kind === "num") return typeof v === "number" ? fmtNum(v) : esc(v);
  if (kind === "dur") return fmtDur(v);
  if (kind === "pct") return typeof v === "number" ? "+" + fmtPct(v * 100) : esc(v);
  return esc(v);
}
function renderProfile() {
  const key = (state.data.profile_keys || []).includes(String(state.f?.profile)) ? `profile:${state.f.profile}` : null;
  if (key && !state.done.has(key)) {
    $("#view").innerHTML = `<p class="empty">Загружаю…</p>`;
    part(key).then(() => { if (state.tab === "profile") renderProfile(); }, (err) => setStatus(err.message, true));
    return;
  }
  const pr = key ? state.done.get(key) : state.data.profile;
  const sec = pr.sections.find((s) => s.id === state.section) || pr.sections[0];
  const cols = PROFILE_COLS[sec.id] || Object.keys(sec.rows[0] || {}).map((k) => [k, k]);
  let rows = sec.rows;
  if (state.onlyOwned) rows = rows.filter((r) => (r.level ?? 1) > 0 || r.slot);
  const t = pr.totals;
  const tr = (r) => `<tr class="${r.maxed ? "na" : ""}">${cols.map(([f, , k]) => `<td class="${k === "l" ? "l" : ""}">${cellVal(r[f], k, r)}</td>`).join("")}</tr>`;
  let body = "", grp = null;
  for (const r of rows) {
    if (r.grp && r.grp !== grp) { grp = r.grp; body += `<tr class="grp"><td class="l" colspan="${cols.length}">${esc(grp)}</td></tr>`; }
    body += tr(r);
  }
  $("#view").innerHTML = `
    <div class="summary">
      <div>Скидка на лабы<b>${fmtPct(t.lab_coin_discount * 100)}</b></div>
      <div>Скорость лаб<b>x${t.lab_speed_multiplier.toFixed(2)}</b></div>
    </div>
    <label class="desc"><input type="checkbox" id="owned" ${state.onlyOwned ? "checked" : ""}> только прокачанное</label>
    ${sec.error ? `<p class="status error">${esc(sec.error)}</p>` : ""}
    <div class="tablewrap">${rows.length ? `<table><thead><tr>${cols.map(([, h, k]) => `<th class="${k === "l" ? "l" : ""}">${h}</th>`).join("")}</tr></thead>
    <tbody>${body}</tbody></table>`
    : `<p class="empty">Здесь пока ничего не прокачано.</p>`}</div>`;
}

// ------------------------------------------------------------ calculators
const CALCS = [["uws", "Ульты (камни)"], ["bots", "Боты (медали)"], ["bot_cd", "КД ботов"]];
const CALC_UNIT = { uws: ["stones", "Камней"], bots: ["medals", "Медалей"] };
state.targets = { uws: {}, bots: {}, bot_cd: {} };
state.showLocked = false;
state.unlock = { uws: new Set(), bots: new Set() };

// unlocking: the N-th one costs table[N]; base UWs and UW+ count separately
function unlockCost(kind) {
  const c = state.data.calc, tbl = (c.unlock || {})[kind] || {}, rows = c[kind];
  let total = 0;
  for (const [tier, plus] of [["base", false], ["plus", true]]) {
    const costs = tbl[tier];
    if (!costs) continue;
    const gs = [...new Set(rows.map((r) => r.group))].filter((g) => g.endsWith(" +") === plus);
    let n = gs.filter((g) => rows.find((r) => r.group === g).unlocked).length;
    for (const g of gs) if (state.unlock[kind].has(g) && !rows.find((r) => r.group === g).unlocked) total += costs[++n] ?? 0;
  }
  return total;
}

const rowKey = (r) => `${r.group}|${r.name}`;
function lvAt(r, level) { return r.levels.find((x) => x.level === level); }
function investedTo(r, level) {
  let c = 0;
  for (const x of r.levels) if (x.level <= level) c += x.cost;
  return c;
}
function costTo(r, target) {
  let c = 0;
  for (const x of r.levels) if (x.level > r.level && x.level <= target) c += x.cost;
  return c;
}
// "level · stat value / price of the next level" for every level from the current one up
function levelOptions(r, t) {
  return r.levels.filter((x) => x.level >= r.level).map((x) => {
    const nxt = lvAt(r, x.level + 1);
    return `<option value="${x.level}" ${x.level === t ? "selected" : ""}>${x.level} · ${fmtVal(x.value)} / ${nxt ? fmtFull(nxt.cost) : "макс."}</option>`;
  }).join("");
}
function fmtFull(x) { return typeof x === "number" ? x.toLocaleString("ru-RU", { maximumFractionDigits: 3 }) : esc(x ?? "—"); }
function fmtVal(v) { return fmtFull(v); }

// ------------------------------------------------------------------ sync
const SYNC = "econ.sync";
const SYNC_UW = [["gt", "Golden Tower"], ["dw", "Death Wave"], ["bh", "Black Hole"], ["gb", "Golden Bot"]];
function renderSync() {
  const d = (state.data.sync_by || {})[state.f?.profile] || state.data.sync;
  const v = $("#view");
  if (!d || d.error) { v.innerHTML = `<p class="status error">${esc(d?.error || "Нет данных")}</p>`; return; }
  const n = d.now, chain = d.chain || [];
  const cds = (c) => `GT/DW ${fmtFull(c.gt)} с · BH/бот ${fmtFull(c.bh)} с`;
  const nowTxt = d.synced ? cds(n.cd)
    : `GT ${fmtFull(n.cd.gt)} с · DW ${fmtFull(n.cd.dw)} с · BH ${fmtFull(n.cd.bh)} с · бот ${fmtFull(n.cd.gb)} с`;
  const status = d.synced ? `<span class="hl">Синхронизировано</span>` : `<span class="neg">Не синхронизировано</span>`;
  const price = (t) => [t.stones ? `${fmtFull(t.stones)} камней` : "", t.medals ? `${fmtFull(t.medals)} медалей` : "",
    t.coins ? `${fmtNum(t.coins)} монет · ${fmtDur(t.seconds)} лаб` : ""].filter(Boolean).join(" · ") || "—";
  // price of each step (from the previous sync) and the running total from the current levels
  const KEYS = ["stones", "medals", "coins", "seconds"];
  const stepCost = chain.map((c, i) => Object.fromEntries(KEYS.map((k) => [k, c.total[k] - (i ? chain[i - 1].total[k] : 0)])));
  const cells = (t, sep) => `<td class="${sep ? "sep" : ""}">${t.stones ? fmtFull(t.stones) : "—"}</td><td>${t.medals ? fmtFull(t.medals) : "—"}</td>
      <td>${t.coins ? fmtNum(t.coins) : "—"}</td><td>${fmtDur(t.seconds)}</td>`;
  const list = chain.length ? `<table class="compact"><thead>
      <tr><th class="l" rowspan="2">Синхронизация</th><th rowspan="2">Доход</th><th class="sep c" colspan="4">За шаг</th><th class="sep c" colspan="4">Всего</th></tr>
      <tr>${["Камни", "Медали", "Монеты", "Лабы"].map((h, k) => `<th class="${k ? "" : "sep"}">${h}</th>`).join("").repeat(2)}</tr></thead><tbody>
    ${chain.map((c, i) => `<tr class="${i === 0 ? "best" : ""}"><td class="l">${cds(c.cd)}</td>
      <td class="gain">+${fmtPct(c.gain_pct)}</td>${cells(stepCost[i], true)}${cells(c.total, true)}</tr>`).join("")}
    </tbody></table>` : `<p class="empty">${d.synced ? "Следующей синхронизации нет: BH и бот уже на минимуме." : "Синхронизацию не достичь из текущих уровней."}</p>`;
  const g = chain[0];
  const steps = g ? `<table class="compact"><thead><tr><th class="l">Апгрейд</th><th>Уровень</th><th>КД</th><th>Цена</th></tr></thead><tbody>
    ${g.steps.map((st) => `<tr><td class="l">${esc(st.what)}</td><td>${st.from} → ${st.to}</td>
      <td>${st.kind === "lab" ? `−${st.to - st.from} с` : `${fmtFull(st.cd_from)} → ${fmtFull(st.cd_to)} с`}</td>
      <td>${st.kind === "uw" ? `${fmtFull(st.stones)} камней` : st.kind === "bot" ? `${fmtFull(st.medals)} медалей`
        : `${fmtNum(st.coins)} монет · ${fmtDur(st.seconds)}`}</td></tr>`).join("")}
    </tbody><tfoot><tr><td class="l">Всего</td><td></td><td></td><td>${price(g.total)}</td></tr></tfoot></table>` : "";
  v.innerHTML = `<p class="desc">${status}: ${nowTxt}.</p>
    ${g ? `<div class="summary"><div>${d.synced ? "Следующая синхронизация" : "Синхронизация"}<b>${cds(g.cd)}</b></div>
      <div>Доход<b class="gain">+${fmtPct(g.gain_pct)}</b></div></div>` : ""}
    <h3>Все синхронизации дальше</h3><p class="desc">«За шаг» — от предыдущей синхронизации, «Всего» и доход — от текущих уровней.</p>
    <div class="tablewrap">${list}</div>
    ${steps ? `<h3>Путь до ${cds(g.cd)}</h3><div class="tablewrap">${steps}</div>` : ""}
    ${d.note ? `<p class="desc">${esc(d.note)}</p>` : ""}`;
}

function renderCalc() {
  const c = state.data.calc;
  const v = $("#view");
  if (!c) { v.innerHTML = `<p class="empty">Загрузи файл заново, чтобы посчитать калькуляторы.</p>`; return; }
  if (c.error) { v.innerHTML = `<p class="status error">Ошибка: ${esc(c.error)}</p>`; return; }
  if (state.path === "bot_cd") return renderBotCd(c);
  const kind = state.path, [cur, unitTitle] = CALC_UNIT[kind];
  const have = (c.currency || {})[cur];
  const rows = c[kind];
  const tg = state.targets[kind];
  const open = state.unlock[kind];
  const groups = [...new Set(rows.map((r) => r.group))];
  const isUnl = (g) => rows.find((r) => r.group === g)?.unlocked;
  const inProf = kind === "bots" && state.data.profile_bots ? state.data.profile_bots[state.f?.profile] : null;
  const profName = (state.data.profiles || []).find((p) => p.index === state.f?.profile)?.name || "";
  const st = (g) => isUnl(g) ? (inProf ? (inProf.includes(g) ? `<span class="hl">открыт · в ${esc(profName)}</span>`
      : `<span class="muted">открыт · не в ${esc(profName)}</span>`) : `<span class="hl">открыт</span>`)
    : `<label class="unl"><input type="checkbox" class="unl-cb" data-g="${esc(g)}" ${open.has(g) ? "checked" : ""}> открыть</label>`;
  const bases = groups.filter((g) => !g.endsWith(" +"));
  const overview = `<div class="tablewrap compact"><table><thead><tr><th class="l">${kind === "uws" ? "UW" : "Бот"}</th><th class="l">Статус</th>${kind === "uws" ? `<th class="l">UW+</th>` : ""}</tr></thead><tbody>
    ${bases.map((g) => `<tr><td class="l">${esc(g)}</td><td class="l">${st(g)}</td>${kind === "uws" ? `<td class="l">${groups.includes(g + " +") ? st(g + " +") : "—"}</td>` : ""}</tr>`).join("")}
    </tbody><tfoot><tr><td class="l">Открытие</td><td class="l" id="c-unl" colspan="${kind === "uws" ? 2 : 1}">0</td></tr></tfoot></table></div>`;
  let body = "", grp = null;
  for (const r of rows) {
    if (r.group !== grp) {
      grp = r.group;
      body += `<tr class="grp"><td class="l" colspan="7">${esc(grp)}${r.unlocked ? ""
        : ` <label class="unl"><input type="checkbox" class="unl-cb" data-g="${esc(grp)}" ${open.has(grp) ? "checked" : ""}> открыть</label>`}</td></tr>`;
    }
    if (!r.unlocked && !open.has(r.group)) continue;      // closed: only the "открыть" box until it is ticked
    const k = rowKey(r), t = tg[k] ?? r.level;
    const to = lvAt(r, t);
    body += `<tr class="${r.level >= r.max_level ? "na" : ""}"><td class="l">${esc(r.name)}</td>
      <td class="sep">${r.level}</td><td>${fmtVal(lvAt(r, r.level)?.value)}</td><td>${fmtFull(investedTo(r, r.level))}</td>
      <td class="sep"><select class="tgt" data-k="${esc(k)}">${levelOptions(r, t)}</select></td>
      <td data-v="${esc(k)}">${t > r.level ? fmtVal(to?.value) : "—"}</td>
      <td data-c="${esc(k)}">${t > r.level ? fmtFull(costTo(r, t)) : "—"}</td></tr>`;
  }
  v.innerHTML = `
    <div class="summary">
      <div>${unitTitle} есть<b>${have != null ? fmtFull(have) : "—"}</b></div>
      <div>Нужно (открытие + уровни)<b id="c-need">0</b></div>
      <div>Останется<b id="c-left">—</b></div>
    </div>
    <p class="desc">Выбери целевой уровень: калькулятор сложит цену всех уровней до цели.
      <button type="button" class="mini" data-calc="max">Всё до макс.</button>
      <button type="button" class="mini" data-calc="reset">Сбросить</button>
      </p>
    ${overview}
    <div class="tablewrap compact"><table><thead>
      <tr><th class="l" rowspan="2">Стат</th><th class="sep c" colspan="3">Сейчас</th><th class="sep c" colspan="3">Цель</th></tr>
      <tr><th class="sep">Ур.</th><th>Значение</th><th>${unitTitle}</th><th class="sep">Ур.</th><th>Значение</th><th>${unitTitle}</th></tr></thead>
    <tbody>${body}</tbody>
    <tfoot><tr><td class="l">Сумма</td><td class="sep"></td><td></td><td id="c-inv">0</td><td class="sep"></td><td></td><td id="c-need2">0</td></tr></tfoot></table></div>`;
  calcTotals();
}

function calcTotals() {
  const kind = state.path, c = state.data.calc, [cur] = CALC_UNIT[kind];
  let need = 0;
  for (const r of c[kind]) {
    const t = state.targets[kind][rowKey(r)];
    if (t > r.level) need += costTo(r, t);
  }
  const unl = unlockCost(kind);
  $("#c-unl").textContent = fmtFull(unl);
  need += unl;
  const have = (c.currency || {})[cur];
  let inv = 0;
  for (const r of c[kind]) if (r.unlocked) inv += investedTo(r, r.level);
  $("#c-need").textContent = fmtFull(need);
  $("#c-need2").textContent = fmtFull(need - unl);
  $("#c-inv").textContent = fmtFull(inv);
  const left = $("#c-left");
  left.textContent = have != null ? fmtFull(have - need) : "—";
  left.className = have != null && have - need < 0 ? "neg" : "";
}

function onTargetInput(el) {
  const kind = state.path, r = state.data.calc[kind].find((x) => rowKey(x) === el.dataset.k);
  if (!r) return;
  let t = Math.round(+el.value);
  if (!Number.isFinite(t)) return;
  t = Math.min(Math.max(t, r.level), r.max_level);
  state.targets[kind][el.dataset.k] = t;
  if (!r.unlocked && t > r.level && !state.unlock[kind].has(r.group)) { state.unlock[kind].add(r.group); renderCalc(); return; }
  const sel = (a) => [...document.querySelectorAll(`[${a}]`)].find((n) => n.getAttribute(a) === el.dataset.k);
  sel("data-v").innerHTML = t > r.level ? fmtVal(lvAt(r, t)?.value) : "—";
  sel("data-c").textContent = t > r.level ? fmtFull(costTo(r, t)) : "—";
  calcTotals();
}

function botCdRows(b, target) {
  // every medal level from the current one up, with the lab levels it then needs
  const m = b.medal, labMax = b.lab_levels.length - 1, out = [];
  for (const x of m.levels) {
    if (x.level < m.level) continue;
    const need = Math.max(b.lab_level, Math.ceil(x.value - target - 1e-9));
    if (need > labMax) continue;
    let coins = 0, secs = 0;
    for (const l of b.lab_levels) if (l.level > b.lab_level && l.level <= need) { coins += l.cost; secs += l.seconds; }
    out.push({ medal_level: x.level, medals: costTo(m, x.level), lab_level: need, coins, secs, cd: x.value - need });
    if (need === b.lab_level) break;   // target reached by medals alone: more medals only overshoot
  }
  return out;
}

function renderBotCd(c) {
  const bots = c.bot_cd.filter((b) => state.showLocked || b.unlocked);
  const medals = (c.currency || {}).medals;
  const cards = bots.map((b) => {
    const m = b.medal, labMax = b.lab_levels.length - 1;
    const cdNow = (lvAt(m, m.level)?.value ?? 0) - b.lab_level;
    const cdMin = m.levels[m.levels.length - 1].value - labMax;
    const target = Math.max(cdMin, Math.min(cdNow, state.targets.bot_cd[b.bot] ?? cdNow - 10));
    if (cdNow <= cdMin) return `<h3>${esc(b.bot)}${b.unlocked ? "" : " · не открыт"}</h3>
      <p class="desc">КД <b>${cdNow} с</b> — максимальная прокачка: медали ур. ${m.level}, лаба ур. ${b.lab_level}/${labMax}. <span class="hl">Качать нечего.</span></p>`;
    const rows = botCdRows(b, target).filter((r) => r.medal_level > m.level || r.lab_level > b.lab_level);
    // best path (player's rule): per every 10 s of cooldown, two medal upgrades and the rest by the lab
    const k = Math.floor((cdNow - target) / 5);
    const bestRow = rows.find((r) => r.medal_level === m.level + k) || rows[rows.length - 1];
    return `<h3>${esc(b.bot)}${b.unlocked ? "" : " · не открыт"}</h3>
      <p class="desc">Сейчас КД <b>${cdNow} с</b>: медали ур. ${m.level} (${lvAt(m, m.level)?.value ?? "—"} с) − лаба «${esc(b.lab)}» ур. ${b.lab_level}/${labMax}.
        Минимум ${cdMin} с. Цель:
        <input class="cdt" type="number" data-bot="${esc(b.bot)}" min="${cdMin}" max="${cdNow}" value="${target}"> с</p>
      <div class="tablewrap">${rows.length ? `<table><thead><tr><th class="l">Медали ур.</th><th>Медалей</th><th>Лаба ур.</th><th>Монет на лабы</th><th>Время лаб</th><th>КД</th></tr></thead><tbody>
      ${rows.map((r) => `<tr class="${r === bestRow ? "best" : ""}"><td class="l">${r === bestRow ? "★ " : ""}${r.medal_level === m.level ? `${m.level} (не качать)` : `${m.level} → ${r.medal_level}`}</td>
        <td class="${medals != null && r.medals > medals ? "neg" : ""}">${r.medals ? fmtFull(r.medals) : "—"}</td><td>${r.lab_level === b.lab_level ? `${b.lab_level} (не качать)` : `${b.lab_level} → ${r.lab_level}`}</td>
        <td>${r.coins ? fmtFull(Math.round(r.coins)) : "—"}</td><td>${r.secs ? fmtDur(r.secs) : "—"}</td><td>${r.cd} с</td></tr>`).join("")}
      </tbody></table>` : `<p class="empty">Цель уже достигнута — качать нечего.</p>`}</div>`;
  }).join("");
  $("#view").innerHTML = `
    <div class="summary"><div>Медалей есть<b>${medals != null ? fmtFull(medals) : "—"}</b></div></div>
    <p class="desc">КД бота = значение медального апгрейда Cooldown − 1 с за каждый уровень лабы. Задай цель — в таблице все способы её достичь, ★ — лучший: на каждые 10 с два апгрейда за медали, остальное лабой.
      чем больше медалей, тем меньше лаб (монеты и время с твоей скидкой и ускорением).
      <label><input type="checkbox" id="showlocked" ${state.showLocked ? "checked" : ""}> показывать неоткрытых</label></p>
    ${cards || `<p class="empty">Нет открытых ботов.</p>`}`;
}

document.addEventListener("input", (e) => {
  if (e.target.classList.contains("tgt")) onTargetInput(e.target);
});
document.addEventListener("change", (e) => {
  if (e.target.tagName === "SELECT" && e.target.classList.contains("tgt")) onTargetInput(e.target);
  if (e.target.classList.contains("cdt")) { state.targets.bot_cd[e.target.dataset.bot] = +e.target.value; renderCalc(); }
  if (e.target.id === "showlocked") { state.showLocked = e.target.checked; renderCalc(); }
  if (e.target.classList.contains("unl-cb")) {
    const u = state.unlock[state.path], g = e.target.dataset.g;
    if (e.target.checked) u.add(g);
    else {                                   // closing it again drops its targets from the sums
      u.delete(g);
      const tg = state.targets[state.path];
      for (const r of (state.data.calc[state.path] || []).filter((r) => r.group === g)) delete tg[rowKey(r)];
    }
    renderCalc();
  }
});
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-calc]");
  if (!b) return;
  const kind = state.path;
  state.targets[kind] = {};
  if (b.dataset.calc === "reset") state.unlock[kind] = new Set();
  if (b.dataset.calc === "max") for (const r of state.data.calc[kind]) if (r.unlocked || state.unlock[kind].has(r.group)) state.targets[kind][rowKey(r)] = r.max_level;
  renderCalc();
});

const EXTRA_CHECKS = ["regen_include_wall", "hp_include_wall"];

// the filter bar shows only what acts on the page: path p (null on the profile page)
function showFilters(p) {
  const on = new Set();
  if (state.path === SYNC) { on.add("profile"); }
  if (state.tab !== "calc" || (state.path === "bots" && state.data.profile_bots)) on.add("profile");
  if (p) {
    on.add("path");
    if (p.unit === "days") on.add("days");
    if (p.id === "hp.regen") on.add("regen"); else if (p.tab === "hp") on.add("hp");
  }
  $("#settings").hidden = !on.size;
  for (const el of document.querySelectorAll("#settings [data-show]")) el.hidden = !on.has(el.dataset.show);
}

// coins/hour: number (1, 1.5 … 900) × unit (K … S); the exact stored value stays until changed
const CPH_M = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90,
  100, 150, 200, 250, 300, 400, 500, 600, 700, 800, 900];
const CPH_U = ["K", "M", "B", "T", "q", "Q", "s", "S"];
function fillCph(v) {
  let u = 0;
  while (u < CPH_U.length - 1 && v >= 1e3 ** (u + 2)) u++;
  const x = v / 1e3 ** (u + 1);
  const m = CPH_M.reduce((a, b) => (Math.abs(b - x) < Math.abs(a - x) ? b : a), CPH_M[0]);
  $("#cph-m").innerHTML = CPH_M.map((n) => `<option value="${n}">${n}</option>`).join("");
  $("#cph-u").innerHTML = CPH_U.map((n, i) => `<option value="${i}">${n}</option>`).join("");
  $("#cph-m").value = m; $("#cph-u").value = u;
}
for (const id of ["#cph-m", "#cph-u"]) $(id).addEventListener("input", () => {
  $("#settings").elements.coin_per_hour.value = +$("#cph-m").value * 1e3 ** (+$("#cph-u").value + 1);
});

function fillSettings(s) {
  const f = $("#settings");
  f.elements.coin_per_hour.value = s.coin_per_hour ?? "";
  const ml = f.elements.max_levels_per_upgrade;
  if (s.max_levels_per_upgrade && ![...ml.options].some((o) => +o.value === +s.max_levels_per_upgrade))
    ml.add(new Option(s.max_levels_per_upgrade, s.max_levels_per_upgrade));
  ml.value = s.max_levels_per_upgrade ?? "";
  fillCph(+s.coin_per_hour || 0);
  const sp = [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5];
  if (s.lab_speedup && !sp.includes(+s.lab_speedup)) sp.push(+s.lab_speedup), sp.sort((a, b) => a - b);
  f.elements.lab_speedup.innerHTML = sp.map((n) => `<option value="${n}">x${n}</option>`).join("");
  f.elements.lab_speedup.value = s.lab_speedup ?? 1;
  const pre = state.data.profiles || [];
  $("#gprofile").hidden = !pre.length;
  $("#gprofile-none").hidden = !!pre.length;
  $("#gprofile").innerHTML = pre.map((p) => `<option value="${p.index}">${esc(p.name)}</option>`).join("");
  if (pre.length) $("#gprofile").value = state.f.profile;
  f.elements.cost_mode.value = state.f.cost_mode;
  for (const k of EXTRA_CHECKS) f.elements[k].checked = !!state.f[k];
}

document.addEventListener("click", (e) => {
  const row = e.target.closest?.("table.pick tbody tr[data-i]");
  if (row && !e.target.closest(".info")) { const i = +row.dataset.i; state.sel = state.sel === i ? null : i; renderView(); return; }
  if (e.target.id === "more-steps") { state.shown = (state.shown || STEP_PAGE) + STEP_PAGE; renderView(); }
});
$("#gprofile").addEventListener("change", (e) => { state.f.profile = +e.target.value; render(); });
$("#menu").addEventListener("click", () => document.body.classList.toggle("side-open"));
$("#shade").addEventListener("click", () => document.body.classList.remove("side-open"));

document.addEventListener("click", (e) => {
  if (e.target.id === "owned") { state.onlyOwned = e.target.checked; renderProfile(); return; }
  const t = e.target.closest("[data-tab],[data-path],[data-view],[data-section]");
  if (!t) return;
  if (t.dataset.tab) { state.tab = t.dataset.tab; state.path = t.dataset.path || null; state.shown = STEP_PAGE; state.sel = null; document.body.classList.remove("side-open"); render(); }
  else if (t.dataset.path) { state.path = t.dataset.path; state.shown = STEP_PAGE; state.sel = null; render(); }
  else if (t.dataset.section) { state.section = t.dataset.section; render(); }
  else if (t.dataset.view) { state.view = t.dataset.view; renderView(); }
});

// the upload button shows the upload's progress while disabled
function uploadBtn(text, busy) {
  $("#upload-label").textContent = text;
  $("#upload").classList.toggle("busy", busy);
  $("#file").disabled = busy;
}
function sendFile(file) {
  return new Promise((resolve, reject) => {
    const x = new XMLHttpRequest();
    x.open("POST", "/api/players");
    x.setRequestHeader("Content-Type", "application/octet-stream");
    x.setRequestHeader("X-Filename", encodeURIComponent(file.name));
    x.upload.onprogress = (e) => {
      if (e.lengthComputable && e.loaded < e.total) uploadBtn(`Загружаю… ${Math.round(e.loaded / e.total * 100)}%`, true);
    };
    x.upload.onload = () => uploadBtn("Считаю пути…", true);
    x.onload = () => {
      let body = {};
      try { body = JSON.parse(x.responseText); } catch (_) {}
      x.status < 400 ? resolve(body) : reject(new Error(body.detail || `Ошибка ${x.status}`));
    };
    x.onerror = () => reject(new Error("Нет связи с сервером"));
    x.send(file);
  });
}
$("#file").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  uploadBtn("Загружаю…", true);
  try {
    const t0 = performance.now();
    load(await sendFile(file));
    uploadBtn(`Готово ✓ ${((performance.now() - t0) / 1000).toFixed(1)} с`, true);
    setTimeout(() => uploadBtn("Загрузить tool_export.json", false), 2500);
  } catch (err) {
    setStatus(err.message, true);
    uploadBtn("Ошибка — загрузить снова", false);
  }
  e.target.value = "";
});

// no recompute button: switches that have precomputed variants apply at once,
// the rest (coins/hour, lab speed-up, level cap) recompute on the server by themselves
let recalcTimer = null;
$("#settings").addEventListener("submit", (e) => e.preventDefault());
$("#settings").addEventListener("input", (e) => {
  const el = e.target, k = el.name;
  if (LOCAL_KEYS.includes(k)) {
    state.f[k] = el.type === "checkbox" ? el.checked : el.value;
    if (state.tab !== "profile" && state.tab !== "calc" && state.path !== SYNC) renderView();
    return;
  }
  clearTimeout(recalcTimer);
  recalcTimer = setTimeout(recalc, 800);
});
async function recalc() {
  const f = $("#settings").elements;
  if (!f.coin_per_hour.value || !f.lab_speedup.value) return;
  const body = {
    coin_per_hour: +f.coin_per_hour.value, lab_speedup: +f.lab_speedup.value,
    cost_mode: state.f.cost_mode, steps: +state.f.steps,
    max_levels_per_upgrade: f.max_levels_per_upgrade.value === "" ? 0 : +f.max_levels_per_upgrade.value,
    extra: Object.fromEntries(EXTRA_CHECKS.map((k) => [k, !!state.f[k]])),
  };
  setStatus("Пересчитываю…");
  try { load(await api(`/api/players/${state.data.id}/settings`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })); }
  catch (err) { setStatus(err.message, true); }
}

// ------------------------------------------------------------ passkeys
const b2u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const u2b = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "=".repeat((4 - s.length % 4) % 4)), (c) => c.charCodeAt(0));
const post = (url, body) => api(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });

async function signUp() {
  const o = (await post("/api/auth/register/begin")).publicKey;
  const cred = await navigator.credentials.create({ publicKey: {
    ...o, challenge: u2b(o.challenge), user: { ...o.user, id: u2b(o.user.id) } } });
  return post("/api/auth/register/finish", {
    id: cred.id, clientDataJSON: b2u(cred.response.clientDataJSON), attestationObject: b2u(cred.response.attestationObject) });
}
async function signIn() {
  const o = (await post("/api/auth/login/begin")).publicKey;
  const cred = await navigator.credentials.get({ publicKey: { ...o, challenge: u2b(o.challenge) } });
  return post("/api/auth/login/finish", {
    id: cred.id, clientDataJSON: b2u(cred.response.clientDataJSON),
    authenticatorData: b2u(cred.response.authenticatorData), signature: b2u(cred.response.signature) });
}

function showAuth(on) {
  $("#auth").hidden = !on;
  $("#upload").hidden = on;
  $("#logout").hidden = on;
  if (on) { $("#app").hidden = true; $("#menu").hidden = true; state.data = null; }
}

async function afterLogin(me) {
  showAuth(false);
  setStatus(me.player_id ? "Загружаю…" : "Загрузи tool_export.json — он будет храниться в твоём аккаунте.");
  if (!me.player_id) return;
  // the small meta part; paths and profile pages come when opened
  localStorage.removeItem("ep_result");         // old full-result cache, no longer used
  try { load(await api(`/api/players/${me.player_id}`)); }
  catch (err) { setStatus(err.message, true); }
}

for (const [id, fn, msg] of [["login", signIn, "Вход…"], ["signup", signUp, "Создаю аккаунт…"]]) {
  $("#" + id).addEventListener("click", async () => {
    if (!window.PublicKeyCredential) { setStatus("Этот браузер не умеет пасскеи.", true); return; }
    setStatus(msg);
    try { await afterLogin(await fn()); }
    catch (err) { setStatus(err.name === "NotAllowedError" ? "Отменено." : err.message, true); }
  });
}
$("#logout").addEventListener("click", async () => {
  await post("/api/auth/logout").catch(() => {});
  localStorage.removeItem("ep_result");
  setStatus("");
  showAuth(true);
});

(async () => {
  localStorage.removeItem("ep_player");          // pre-account cache key
  try {
    const me = await api("/api/auth/me");
    if (me.user) await afterLogin(me); else showAuth(true);
  } catch (err) { setStatus(err.message, true); }
})();
