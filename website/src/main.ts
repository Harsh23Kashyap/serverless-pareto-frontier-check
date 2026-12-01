import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Result = { enumerated: number; exhaustive_frontier: number; as_written_recall: number; as_written_kept_max: number; keyed_recall: number; keyed_kept_max: number };
type Query = { seed: number; cards: number[]; coupled: Result; separable: Result };
type ModelName = "coupled" | "separable";

const PREFS_KEY = "study-025-desk";
const SAVED_SEED = 1004;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const rec = (x: number) => x.toFixed(3);
const hits = (r: Result) => Math.round(r.as_written_recall * r.exhaustive_frontier);
const missed = (r: Result) => r.exhaustive_frontier - hits(r);
const size = (bytes: number) => bytes >= 1e9 ? `${(bytes / 1e9).toLocaleString("en-US", { maximumFractionDigits: 1 })} GB` : `${(bytes / 1e6).toLocaleString("en-US", { maximumFractionDigits: 1 })} MB`;
const int = (x: number) => x.toLocaleString("en-US");
const modelLabel = (m: ModelName) => (m === "coupled" ? "coupled cost model" : "separable cost model");
const STEP = `<svg class="step" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M2 14V10h4V6h4V2h4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>`;

let started = false;

function render(data: StudyData): void {
  const queries = data.queries as Query[];
  const seeds = queries.map((q) => q.seed);
  const prefs = readPrefs(PREFS_KEY, { seed: SAVED_SEED, compare: seeds[0], model: "coupled" as ModelName });
  const state = {
    seed: seeds.includes(prefs.seed) ? prefs.seed : SAVED_SEED,
    compare: seeds.includes(prefs.compare) ? prefs.compare : seeds[0],
    model: (prefs.model === "separable" ? "separable" : "coupled") as ModelName,
  };
  const bySeed = (seed: number) => queries.find((q) => q.seed === seed)!;

  renderSaved(bySeed(SAVED_SEED), "separable", "#saved-case");
  renderSaved(bySeed(SAVED_SEED), "coupled", "#coupled-case");
  renderClaims(data);
  renderChart(queries);

  const list = $<HTMLUListElement>("#query-list");
  list.replaceChildren(...queries.map((q) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.seed = String(q.seed);
    const lost = q.coupled.as_written_recall < 1;
    b.innerHTML = `<span class="mono">Query ${q.seed}</span><span class="mono small${lost ? " lost" : ""}">${lost ? `${STEP} recall ${rec(q.coupled.as_written_recall)}` : "recall 1.000"}</span>`;
    b.addEventListener("click", () => { state.seed = q.seed; update(); });
    li.append(b);
    return li;
  }));

  const pick = $<HTMLSelectElement>("#compare-pick");
  pick.replaceChildren(...queries.map((q) => new Option(`Query ${q.seed}`, String(q.seed))));
  pick.addEventListener("change", () => { state.compare = Number(pick.value); update(); });

  document.querySelectorAll<HTMLButtonElement>("[data-model]").forEach((b) =>
    b.addEventListener("click", () => { state.model = b.dataset.model as ModelName; update(); }));

  function update(): void {
    writePrefs(PREFS_KEY, state);
    list.querySelectorAll<HTMLButtonElement>("button").forEach((b) => {
      if (Number(b.dataset.seed) === state.seed) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
    });
    document.querySelectorAll<HTMLButtonElement>("[data-model]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.model === state.model)));
    pick.value = String(state.compare);
    renderEvidence(bySeed(state.seed), state.model);
    renderCompare(bySeed(state.seed), bySeed(state.compare), state.model);
    document.querySelectorAll<SVGElement>("#chart .tick-mark").forEach((t) => t.classList.toggle("sel", Number(t.dataset.seed) === state.seed));
  }

  $("#export").addEventListener("click", () => {
    const row = (q: Query) => {
      const r = q[state.model];
      return { seed: q.seed, exhaustive_frontier: r.exhaustive_frontier, as_written_recall: r.as_written_recall, keyed_recall: r.keyed_recall,
        as_written_kept_max: r.as_written_kept_max, keyed_kept_max: r.keyed_kept_max, missed: missed(r) };
    };
    const claimIds = state.model === "coupled" ? ["C1", "C2", "C5", "C6"] : ["C3"];
    downloadJson(`query-${state.seed}-vs-${state.compare}-${state.model}.json`,
      { model: state.model, queries: [row(bySeed(state.seed)), row(bySeed(state.compare))] }, data, claimIds);
  });

  const play = $<HTMLButtonElement>("#play");
  const playState = $<HTMLElement>("#playstate");
  const playback = new Playback(seeds.length, 600, (i) => { state.seed = seeds[i]; update(); }, (s) => { playState.textContent = s; });
  const syncMotion = () => { play.hidden = reducedMotion.matches; $<HTMLButtonElement>("#pause").hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { playback.reset(); playback.play(); });
  $("#pause").addEventListener("click", () => playback.pause());

  update();
}

function stageLines(q: Query): string {
  return q.cards.map((c, i) => `<li><span class="mono">Stage ${i + 1}</span><span class="mono">${size(c)} in</span></li>`).join("");
}

function renderSaved(q: Query, model: ModelName, target: string): void {
  const r = q[model];
  const lost = r.as_written_recall < 1;
  const tally = model === "coupled"
    ? `In this setup the query lost the most frontier points of the 64: ${missed(r)} plans that exhaustive search keeps were pruned before the next stage fixed the partition count.`
    : `Under this cost model the search as written returned every exhaustive frontier point for this query.`;
  $(target).innerHTML = `
    <p class="saved-seed mono">Query ${q.seed}</p>
    <ol class="stage-chain">${stageLines(q)}</ol>
    <dl class="pair-list">
      <dt>Plans enumerated</dt><dd class="mono">${int(r.enumerated)}</dd>
      <dt>Exhaustive frontier</dt><dd class="mono">${r.exhaustive_frontier} plans</dd>
      <dt>Found, search as written</dt><dd class="mono${lost ? " lost" : ""}">${lost ? STEP + " " : ""}${hits(r)} of ${r.exhaustive_frontier}</dd>
      <dt>Found, keyed by (w, s, m)</dt><dd class="mono">${Math.round(r.keyed_recall * r.exhaustive_frontier)} of ${r.exhaustive_frontier}</dd>
    </dl>
    <p class="tally">${tally}</p>`;
}

function renderEvidence(q: Query, model: ModelName): void {
  const r = q[model];
  const lost = r.as_written_recall < 1;
  $("#evidence").innerHTML = `
    <p class="evidence-head">Query <span class="mono">${q.seed}</span>, ${modelLabel(model)}: ${int(r.enumerated)} plans enumerated, ${r.exhaustive_frontier} on the exhaustive frontier</p>
    <div class="scroll-region" tabindex="0" role="region" aria-label="Frontier table for query ${q.seed}">
      <table class="mono-table">
        <thead><tr><th scope="col">Search</th><th scope="col">Frontier points found</th><th scope="col">Recall</th><th scope="col">Largest kept set</th></tr></thead>
        <tbody>
          <tr><th scope="row">As written, keyed by (w, s)</th><td class="${lost ? "lost" : ""}">${lost ? STEP + " " : ""}${hits(r)} of ${r.exhaustive_frontier}</td><td>${rec(r.as_written_recall)}</td><td>${int(r.as_written_kept_max)}</td></tr>
          <tr><th scope="row">Keyed by (w, s, m)</th><td>${Math.round(r.keyed_recall * r.exhaustive_frontier)} of ${r.exhaustive_frontier}</td><td>${rec(r.keyed_recall)}</td><td>${int(r.keyed_kept_max)}</td></tr>
        </tbody>
      </table>
    </div>
    <p>Stage inputs: ${q.cards.map((c) => `<span class="mono">${size(c)}</span>`).join(", ")}. ${lost ? `The search as written pruned ${missed(r)} frontier plans.` : "Both searches returned the full frontier."}</p>`;
}

function renderCompare(a: Query, b: Query, model: ModelName): void {
  const ra = a[model], rb = b[model];
  $("#compare-out").innerHTML = a.seed === b.seed
    ? `<p>Pick a different query to compare.</p>`
    : `<p>Query <span class="mono">${a.seed}</span>: as-written recall <span class="mono">${rec(ra.as_written_recall)}</span>, ${missed(ra)} missed of ${ra.exhaustive_frontier}. Query <span class="mono">${b.seed}</span>: <span class="mono">${rec(rb.as_written_recall)}</span>, ${missed(rb)} missed of ${rb.exhaustive_frontier}. Both under the ${modelLabel(model)}.</p>`;
}

function renderChart(queries: Query[]): void {
  const W = 720, H = 230, padL = 200, padR = 24, lo = 0.9, hi = 1.0;
  const x = (v: number) => padL + ((v - lo) / (hi - lo)) * (W - padL - padR);
  const rows: { label: string; get: (q: Query) => number; y: number }[] = [
    { label: "As written, coupled", get: (q) => q.coupled.as_written_recall, y: 60 },
    { label: "Keyed (w, s, m), coupled", get: (q) => q.coupled.keyed_recall, y: 110 },
    { label: "As written, separable", get: (q) => q.separable.as_written_recall, y: 160 },
  ];
  const ticks = [0.9, 0.925, 0.95, 0.975, 1.0];
  const marks = rows.map((row) => queries.map((q) => {
    const v = row.get(q);
    return `<line data-seed="${q.seed}" x1="${x(v).toFixed(1)}" x2="${x(v).toFixed(1)}" y1="${row.y - 14}" y2="${row.y + 14}" class="tick-mark${v < 1 ? " lost" : ""}"><title>Query ${q.seed}, ${row.label}: ${rec(v)}</title></line>`;
  }).join("")).join("");
  $("#chart").innerHTML = `
  <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Recall strip for 64 queries in three settings. As written under the coupled model, 28 queries fall between about 0.91 and 1.0; the other two settings sit at 1.0 for every query.">
    ${ticks.map((t) => `<line x1="${x(t)}" x2="${x(t)}" y1="34" y2="${H - 36}" class="grid"/><text x="${x(t)}" y="${H - 14}" class="axis">${t.toFixed(3)}</text>`).join("")}
    ${rows.map((r) => `<text x="8" y="${r.y + 5}" class="row-label">${r.label}</text>`).join("")}
    ${marks}
  </svg>`;
  $("#chart-table").innerHTML = `<caption>Frontier recall per query, 64 synthetic 4-stage queries</caption>
    <thead><tr><th scope="col">Query</th><th scope="col">As written, coupled</th><th scope="col">Keyed, coupled</th><th scope="col">As written, separable</th></tr></thead>
    <tbody>${queries.map((q) => `<tr><th scope="row" class="mono">${q.seed}</th><td class="mono">${rec(q.coupled.as_written_recall)}</td><td class="mono">${rec(q.coupled.keyed_recall)}</td><td class="mono">${rec(q.separable.as_written_recall)}</td></tr>`).join("")}</tbody>`;
}

function renderClaims(data: StudyData): void {
  $("#claims-list").innerHTML = data.claims.map((c) => `<li><span class="mono">${c.id}</span> ${c.text}</li>`).join("");
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.queries) || !data.summary) throw new Error("unexpected data shape");
    if (!started) { render(data); started = true; }
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
