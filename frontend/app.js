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
  localStorage.setItem("ep_player", data.id);
  try { localStorage.setItem("ep_result", JSON.stringify(data)); } catch { /* quota */ }
  history.replaceState(null, "", `?p=${data.id}`);
  if (!state.tab) state.tab = "profile";
  fillSettings(data.settings);
  $("#app").hidden = false;
  setStatus(data.compute_ms > 0 ? `Готово: все пути посчитаны за ${data.compute_ms} мс` : "Готово: все пути посчитаны");
  render();
}

function pathsOfTab(tab) { return state.data.paths.filter((p) => p.tab === tab); }

function render() {
  const d = state.data;
  $("#side").innerHTML =
    `<a class="item ${state.tab === "profile" ? "on" : ""}" data-tab="profile">Профиль</a>` +
    d.tabs.map((t) => `<div class="group">${esc(t.title)}</div>` + pathsOfTab(t.id).map((p) =>
      `<a class="item ${p.id === state.path && t.id === state.tab ? "on" : ""}" data-tab="${t.id}" data-path="${p.id}">${esc(p.title)}</a>`).join("")).join("");
  $("#menu").hidden = false;
  if (state.tab === "profile") { $("#title").textContent = "Профиль"; $("#paths").innerHTML = profileButtons(); renderProfile(); return; }
  const ps = pathsOfTab(state.tab);
  if (!ps.find((p) => p.id === state.path)) state.path = ps[0]?.id ?? null;
  const tab = d.tabs.find((t) => t.id === state.tab);
  $("#title").textContent = `${tab ? tab.title : ""} · ${ps.find((p) => p.id === state.path)?.title ?? ""}`;
  $("#paths").innerHTML = ps.length ? "" : `<span class="empty">Пути этой вкладки ещё не реализованы</span>`;
  renderView();
}

function renderView() {
  const p = state.data.paths.find((x) => x.id === state.path);
  const v = $("#view");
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
    <div class="tablewrap">${state.view === "path" ? pathTable(p) : nowTable(p)}</div>`;
}

function pathTable(p) {
  if (!p.steps.length) return `<p class="empty">Нечего качать: все апгрейды недоступны или на максимуме.</p>`;
  const timeCols = p.unit === "days";
  return `<table><thead><tr>
    <th>#</th><th class="l">Апгрейд</th><th>Уровень</th><th>Цена</th>
    ${timeCols ? "<th>Время лабы</th><th>Шаг</th>" : ""}
    <th>Прирост</th><th>ROI</th><th>Итого</th><th class="l">Для чего</th>
  </tr></thead><tbody>${p.steps.map((s, i) => `<tr>
    <td>${i + 1}</td>
    <td class="l">${esc(s.name)} <small>${esc(KIND[s.kind] ?? s.kind)}</small></td>
    <td>${s.level_to}</td>
    <td>${costText(s.cost, p.unit)}</td>
    ${timeCols ? `<td>${fmtDur(s.duration_s)}</td><td>${fmtDays(s.metric)}</td>` : ""}
    <td class="gain">+${fmtPct(s.gain_pct)}</td>
    <td>${fmtNum(s.roi * 100)}%/${UNIT[p.unit] ?? ""}</td>
    <td>${timeCols ? fmtDays(s.cumulative.days) : costText(s.cumulative, p.unit)}</td>
    <td class="purpose">${esc(s.purpose)}</td></tr>`).join("")}</tbody></table>`;
}

function nowTable(p) {
  return `<table><thead><tr>
    <th class="l">Апгрейд</th><th>Уровень</th><th>Макс.</th><th>Стоимость</th>
    ${p.unit === "days" ? "<th>Время лабы</th>" : ""}<th class="l">Для чего</th>
  </tr></thead><tbody>${p.upgrades.map((u) => `<tr class="${u.available ? "" : "na"}">
    <td class="l">${esc(u.name)} <small>${esc(KIND[u.kind] ?? u.kind)}</small></td>
    <td>${u.level}</td><td>${u.max_level ?? "—"}</td>
    <td>${u.available ? costText(u.next_cost, p.unit) : "недоступно"}</td>
    ${p.unit === "days" ? `<td>${u.available ? fmtDur(u.next_cost.seconds) : "—"}</td>` : ""}
    <td class="purpose">${esc(u.purpose)}</td></tr>`).join("")}</tbody></table>`;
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
  if (kind === "mast") return r.mastery_unlocked ? `<span class="hl">открыта · ур. ${esc(v ?? 0)}</span>` : "—";
  if (v == null || v === "") return "—";
  if (kind === "num") return typeof v === "number" ? fmtNum(v) : esc(v);
  if (kind === "dur") return fmtDur(v);
  if (kind === "pct") return typeof v === "number" ? "+" + fmtPct(v * 100) : esc(v);
  return esc(v);
}
function renderProfile() {
  const pr = state.data.profile;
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

const EXTRA_CHECKS = ["regen_include_wall", "hp_include_wall"];

function fillSettings(s) {
  const f = $("#settings");
  for (const k of ["coin_per_hour", "lab_speedup", "cost_mode", "steps", "max_levels_per_upgrade"]) f.elements[k].value = s[k] ?? "";
  for (const k of EXTRA_CHECKS) f.elements[k].checked = !!(s.extra || {})[k];
}

$("#menu").addEventListener("click", () => document.body.classList.toggle("side-open"));
$("#shade").addEventListener("click", () => document.body.classList.remove("side-open"));

document.addEventListener("click", (e) => {
  if (e.target.id === "owned") { state.onlyOwned = e.target.checked; renderProfile(); return; }
  const t = e.target.closest("[data-tab],[data-path],[data-view],[data-section]");
  if (!t) return;
  if (t.dataset.tab) { state.tab = t.dataset.tab; state.path = t.dataset.path || null; document.body.classList.remove("side-open"); render(); }
  else if (t.dataset.path) { state.path = t.dataset.path; render(); }
  else if (t.dataset.section) { state.section = t.dataset.section; render(); }
  else if (t.dataset.view) { state.view = t.dataset.view; renderView(); }
});

$("#file").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  setStatus("Загружаю и считаю пути…");
  try {
    load(await api("/api/players", {
      method: "POST", body: file,
      headers: { "Content-Type": "application/octet-stream", "X-Filename": encodeURIComponent(file.name) },
    }));
  }
  catch (err) { setStatus(err.message, true); }
  e.target.value = "";
});

$("#settings").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = e.target.elements;
  const body = {
    coin_per_hour: +f.coin_per_hour.value, lab_speedup: +f.lab_speedup.value,
    cost_mode: f.cost_mode.value, steps: +f.steps.value, max_levels_per_upgrade: f.max_levels_per_upgrade.value === "" ? 0 : +f.max_levels_per_upgrade.value,
    extra: Object.fromEntries(EXTRA_CHECKS.map((k) => [k, f[k].checked])),
  };
  setStatus("Пересчитываю…");
  try { load(await api(`/api/players/${state.data.id}/settings`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })); }
  catch (err) { setStatus(err.message, true); }
});

(async () => {
  const pid = new URLSearchParams(location.search).get("p") || localStorage.getItem("ep_player");
  if (!pid) return;
  // render the cached result instantly, then refresh from the server
  try {
    const cached = JSON.parse(localStorage.getItem("ep_result") || "null");
    if (cached && cached.id === pid) load(cached);
  } catch { /* ignore broken cache */ }
  try { load(await api(`/api/players/${pid}`)); }
  catch { if (!state.data) { localStorage.removeItem("ep_player"); localStorage.removeItem("ep_result"); } }
})();
