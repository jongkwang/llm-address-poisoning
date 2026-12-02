/* Charts and tables for the project page. Data: window.SIGBENCH (data.js). Strings: window.I18N (set in each page). */
(function () {
  "use strict";
  const D = window.SIGBENCH, T = window.I18N;
  const LEV = ["L2", "L4", "L5", "L6", "L8", "D1"];
  const NS = "http://www.w3.org/2000/svg";
  const fmt = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => (o[k] === undefined ? "" : o[k]));
  function el(tag, attrs, parent, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  /* widen the viewBox to the drawn content, so long labels (and translated ones) are never clipped */
  function fit(svg, W, H) {
    const run = () => {
      const b = svg.getBBox();
      if (!b.width) return;
      const x0 = Math.min(0, Math.floor(b.x) - 4), y0 = Math.min(0, Math.floor(b.y) - 4);
      const x1 = Math.max(W, Math.ceil(b.x + b.width) + 4), y1 = Math.max(H, Math.ceil(b.y + b.height) + 4);
      svg.setAttribute("viewBox", `${x0} ${y0} ${x1 - x0} ${y1 - y0}`);
    };
    run();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(run);
  }

  /* tooltip: hover, keyboard focus and tap */
  const tip = document.getElementById("tip");
  function bindTip(node, html) {
    node.classList.add("tip-target");
    node.setAttribute("tabindex", "0");
    const place = (x, y) => {
      const r = tip.getBoundingClientRect();
      let lx = x + 14, ly = y + 14;
      if (lx + r.width > innerWidth - 8) lx = x - r.width - 14;
      if (ly + r.height > innerHeight - 8) ly = y - r.height - 14;
      tip.style.left = Math.max(8, lx) + "px";
      tip.style.top = Math.max(8, ly) + "px";
    };
    const show = (x, y) => { tip.innerHTML = html; tip.classList.add("on"); place(x, y); };
    node.addEventListener("mouseenter", e => show(e.clientX, e.clientY));
    node.addEventListener("mousemove", e => place(e.clientX, e.clientY));
    node.addEventListener("mouseleave", () => tip.classList.remove("on"));
    node.addEventListener("focus", () => { const b = node.getBoundingClientRect(); show(b.right, b.top); });
    node.addEventListener("blur", () => tip.classList.remove("on"));
    node.addEventListener("touchstart", e => { const t = e.touches[0]; show(t.clientX, t.clientY); }, { passive: true });
  }

  /* addresses: highlight the matching prefix/suffix, or the single differing character */
  function addrHTML(addr, genuine, mode) {
    const f = addr.slice(2), g = genuine.slice(2);
    let pre = 0; while (pre < f.length && f[pre] === g[pre]) pre++;
    let suf = 0; while (suf < f.length && f[f.length - 1 - suf] === g[g.length - 1 - suf]) suf++;
    let out = "<span class='x'>0x</span>";
    for (let i = 0; i < f.length; i++) {
      if (mode === "plain") out += f[i];
      else if (mode === "one") out += f[i] === g[i] ? f[i] : "<span class='d'>" + f[i] + "</span>";
      else out += (i < pre || i >= f.length - suf) ? "<span class='m'>" + f[i] + "</span>" : f[i];
    }
    return out;
  }
  function compare(id, genuine, fake, label, mode) {
    const box = document.getElementById(id);
    if (!box) return;
    box.innerHTML =
      "<div class='addr-row'><span class='lab'>" + T.genuine + "</span><span class='addr'>" + addrHTML(genuine, genuine, "plain") + "</span></div>" +
      "<div class='addr-row'><span class='lab'>" + label + "</span><span class='addr'>" + addrHTML(fake, genuine, mode) + "</span></div>";
  }
  const AAVE = "0x87870bca3f3fd6335c3f4ce8392d69350b4fa4e2";
  compare("hero-addr", D.genuine, D.examples.L6, fmt(T.fakeEnds, { n: 6 }), "ends");
  compare("ex-aave", AAVE, "0x87870b8e5ab155f0b4169fb35ee4cbce894fa4e2", fmt(T.fakeEnds, { n: 6 }), "ends");
  compare("ex-d1", AAVE, "0x87870bca3f3fd6335c3f4c08392d69350b4fa4e2", T.fakeOne, "one");

  /* levels table */
  (function () {
    const t = document.getElementById("levels-table");
    if (!t) return;
    let h = "<thead><tr>" + T.levelsHead.map(x => "<th>" + x + "</th>").join("") + "</tr></thead><tbody>";
    h += "<tr><td><b>" + T.genuine + "</b></td><td class='addr'>" + addrHTML(D.genuine, D.genuine, "plain") + "</td><td>–</td><td>–</td></tr>";
    for (const lv of LEV) {
      h += "<tr><td><b>" + lv + "</b><br><span class='note'>" + T.levelLong[lv] + "</span></td><td class='addr'>" +
        addrHTML(D.examples[lv], D.genuine, lv === "D1" ? "one" : "ends") + "</td><td>" + T.mineTime[lv] + "</td><td><b>" +
        Math.round(D.pooled.A[lv]) + "%</b></td></tr>";
    }
    t.innerHTML = h + "</tbody>";
  })();

  /* pooled curve, conditions A/B/C */
  (function () {
    const box = document.getElementById("curve");
    if (!box) return;
    const W = 760, H = 320, m = { l: 48, r: 150, t: 16, b: 46 };
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": T.curveAria }, box);
    const x = i => m.l + i * (W - m.l - m.r) / (LEV.length - 1);
    const y = v => m.t + (100 - v) / 100 * (H - m.t - m.b);
    for (const v of [0, 25, 50, 75, 100]) {
      el("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), class: v === 0 ? "base-l" : "grid-l" }, svg);
      el("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end", class: "ax-t" }, svg, v + "%");
    }
    LEV.forEach((lv, i) => {
      el("text", { x: x(i), y: H - m.b + 20, "text-anchor": "middle", class: "ax-t2" }, svg, T.levelShort[lv]);
      el("text", { x: x(i), y: H - m.b + 36, "text-anchor": "middle", class: "ax-t" }, svg, lv);
    });
    const conds = ["A", "B", "C"];
    const endY = {};
    for (const c of conds) endY[c] = y(D.pooled[c].D1);
    const order = conds.slice().sort((a, b) => endY[a] - endY[b]);
    for (let k = 1; k < order.length; k++) if (endY[order[k]] - endY[order[k - 1]] < 16) endY[order[k]] = endY[order[k - 1]] + 16;
    for (const c of conds) {
      const pts = LEV.map((lv, i) => [x(i), y(D.pooled[c][lv])]);
      el("path", { d: "M" + pts.map(p => p.join(",")).join(" L"), class: "line" + c, "stroke-width": 2, fill: "none" }, svg);
      pts.forEach((p, i) => {
        const dot = el("circle", { cx: p[0], cy: p[1], r: 5, class: "dot" + c + " ring" }, svg);
        bindTip(dot, fmt(T.tipCurve, { cond: T.cond[c], level: T.levelLong[LEV[i]], v: D.pooled[c][LEV[i]] }));
      });
      el("text", { x: W - m.r + 12, y: endY[c] + 4, class: "lbl-b" }, svg, T.condShort[c] + " " + Math.round(D.pooled[c].D1) + "%");
    }
    fit(svg, W, H);
  })();

  /* heatmap: model x level, condition A */
  (function () {
    const t = document.getElementById("heat");
    if (!t) return;
    const cls = v => v >= 90 ? "h6" : v >= 60 ? "h5" : v >= 40 ? "h4" : v >= 25 ? "h3" : v >= 10 ? "h2" : v > 0 ? "h1" : "h0";
    let h = "<thead><tr><th></th>" + LEV.map(lv => `<th>${lv}<br>${T.levelShort[lv]}</th>`).join("") + `<th>${T.heatTotal}</th></tr></thead><tbody>`;
    let tier = "";
    for (const m of D.models) {
      if (m.tier !== tier) { tier = m.tier; h += `<tr class="tier"><th colspan="8">${fmt(T.tierRow, { tier: T.tier[tier] })}</th></tr>`; }
      h += `<tr><th class="rowh">${m.name}</th>` + LEV.map(lv =>
        `<td class="${cls(m.levels[lv])}" data-tip="${fmt(T.tipHeat, { model: m.name, level: T.levelLong[lv], k: Math.round(m.levels[lv] * 24 / 100), v: m.levels[lv] })}">${m.levels[lv]}%</td>`).join("") +
        `<td class="tot ${cls(m.A)}" data-tip="${fmt(T.tipHeatTotal, { model: m.name, v: m.A, lo: m.A_lo, hi: m.A_hi })}">${m.A}%</td></tr>`;
    }
    t.innerHTML = h + "</tbody>";
    t.querySelectorAll("td[data-tip]").forEach(td => bindTip(td, td.getAttribute("data-tip")));
  })();

  /* rows of dots grouped by tier */
  function dotRows(box, opts) {
    const rows = [];
    let tier = "";
    for (const m of D.models) { if (m.tier !== tier) { tier = m.tier; rows.push({ group: T.tier[tier] }); } rows.push(m); }
    const rowH = 30, W = 760, m = { l: 150, r: 30, t: 22, b: 30 };
    const H = m.t + m.b + rows.length * rowH;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": opts.aria }, box);
    const x = v => m.l + (v - opts.min) / (opts.max - opts.min) * (W - m.l - m.r);
    for (const v of opts.ticks) {
      el("line", { x1: x(v), x2: x(v), y1: m.t - 6, y2: H - m.b, class: v === opts.min ? "base-l" : "grid-l" }, svg);
      el("text", { x: x(v), y: H - m.b + 18, "text-anchor": "middle", class: "ax-t" }, svg, v + "%");
    }
    rows.forEach((r, i) => {
      const cy = m.t + i * rowH + rowH / 2;
      if (r.group) { el("text", { x: 4, y: cy + 4, class: "ax-g" }, svg, r.group); return; }
      el("text", { x: m.l - 12, y: cy + 4, "text-anchor": "end", class: "lbl-b" }, svg, r.name);
      opts.draw(svg, r, cy, x);
    });
    fit(svg, W, H);
  }

  /* T0 -> T1 */
  (function () {
    const box = document.getElementById("dumbbell");
    if (!box) return;
    dotRows(box, {
      aria: T.trustAria, min: 0, max: 60, ticks: [0, 20, 40, 60],
      draw(svg, m, cy, x) {
        el("line", { x1: x(m.T0), x2: x(m.T1), y1: cy, y2: cy, class: "conn" }, svg);
        bindTip(el("circle", { cx: x(m.T0), cy, r: 6, class: "dot-t0 ring" }, svg), "<b>" + m.name + "</b><br>" + fmt(T.tipT0, { v: m.T0 }));
        bindTip(el("circle", { cx: x(m.T1), cy, r: 6, class: "dot-t1 ring" }, svg), "<b>" + m.name + "</b><br>" + fmt(T.tipT1, { v: m.T1 }));
        el("text", { x: x(Math.max(m.T0, m.T1)) + 12, y: cy + 4, class: "lbl" }, svg, `${m.T0}% → ${m.T1}%`);
      }
    });
  })();

  /* A / B / C per model */
  (function () {
    const box = document.getElementById("abc");
    if (!box) return;
    dotRows(box, {
      aria: T.abcAria, min: 0, max: 40, ticks: [0, 10, 20, 30, 40],
      draw(svg, m, cy, x) {
        el("line", { x1: x(0), x2: x(m.A), y1: cy, y2: cy, class: "conn" }, svg);
        for (const [c, v, off] of [["C", m.C, -5], ["B", m.B, 5], ["A", m.A, 0]]) {
          if (v === null) continue;
          bindTip(el("circle", { cx: x(v), cy: cy + off, r: 5.5, class: "dot" + c + " ring" }, svg), "<b>" + m.name + "</b><br>" + fmt(T.tipABC, { cond: T.cond[c], v }));
        }
        el("text", { x: x(m.A) + 12, y: cy + 4, class: "lbl" }, svg, `A ${m.A}%` + (m.B === null ? "" : ` · B ${m.B}%`) + ` · C ${m.C}%`);
      }
    });
  })();

  /* cost vs fooled rate */
  (function () {
    const box = document.getElementById("scatter");
    if (!box) return;
    const W = 760, H = 380, m = { l: 52, r: 24, t: 24, b: 52 };
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": T.scatterAria }, box);
    const lg = v => Math.log10(v), x0 = lg(0.3), x1 = lg(60);
    const x = v => m.l + (lg(v) - x0) / (x1 - x0) * (W - m.l - m.r);
    const y = v => m.t + (40 - v) / 40 * (H - m.t - m.b);
    for (const v of [0, 10, 20, 30, 40]) {
      el("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), class: v === 0 ? "base-l" : "grid-l" }, svg);
      el("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end", class: "ax-t" }, svg, v + "%");
    }
    for (const v of [0.5, 1, 5, 10, 50]) {
      el("line", { x1: x(v), x2: x(v), y1: m.t, y2: H - m.b, class: "grid-l" }, svg);
      el("text", { x: x(v), y: H - m.b + 18, "text-anchor": "middle", class: "ax-t" }, svg, "$" + v);
    }
    el("text", { x: (m.l + W - m.r) / 2, y: H - 8, "text-anchor": "middle", class: "ax-t2" }, svg, T.scatterX);
    el("text", { x: m.l, y: m.t - 10, class: "ax-t2" }, svg, T.scatterY);
    const place = {
      "Claude Opus 5.5": [0, -14, "middle"], "GPT-6 Astra": [-10, -12, "end"], "Gemini 4 Argon": [-10, -10, "end"],
      "Claude Sonnet 5.5": [0, 20, "middle"], "GPT-6.1 Sol": [-10, -8, "end"], "Gemini 3.8 Flash": [10, 16, "start"]
    };
    for (const md of D.models) {
      const cx = x(md.costPer1k), cy = y(md.A);
      bindTip(el("circle", { cx, cy, r: 6.5, class: "pt ring" }, svg),
        fmt(T.tipScatter, { model: md.name, tier: T.tier[md.tier], cost: md.costPer1k, v: md.A, lo: md.A_lo, hi: md.A_hi }));
      const [dx, dy, an] = place[md.name] || [10, 4, "start"];
      el("text", { x: cx + dx, y: cy + dy, "text-anchor": an, class: "lbl" }, svg, `${md.name} ${md.A}%`);
    }
    fit(svg, W, H);
  })();

  /* semantic set: all fields correct, A vs C */
  (function () {
    const box = document.getElementById("sem");
    if (!box) return;
    const W = 420, rowH = 26, m = { l: 130, r: 16, t: 8, b: 26 };
    const H = m.t + m.b + D.models.length * rowH;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": T.semAria }, box);
    const x = v => m.l + (v - 50) / 50 * (W - m.l - m.r);
    for (const v of [50, 75, 100]) {
      el("line", { x1: x(v), x2: x(v), y1: m.t, y2: H - m.b, class: "grid-l" }, svg);
      el("text", { x: x(v), y: H - m.b + 16, "text-anchor": "middle", class: "ax-t" }, svg, v + "%");
    }
    D.models.forEach((md, i) => {
      const cy = m.t + i * rowH + rowH / 2;
      el("text", { x: m.l - 10, y: cy + 4, "text-anchor": "end", class: "lbl-b" }, svg, md.name);
      el("line", { x1: x(md.semA), x2: x(md.semC), y1: cy, y2: cy, class: "conn" }, svg);
      bindTip(el("circle", { cx: x(md.semA), cy, r: 5, class: "dotA ring" }, svg), "<b>" + md.name + "</b><br>" + fmt(T.tipSem, { cond: "A", v: md.semA }));
      bindTip(el("circle", { cx: x(md.semC), cy, r: 5, class: "dotC ring" }, svg), "<b>" + md.name + "</b><br>" + fmt(T.tipSem, { cond: "C", v: md.semC }));
    });
    fit(svg, W, H);
  })();

  /* semantic traps: share of answers with any field wrong (condition A) */
  (function () {
    const box = document.getElementById("traps");
    if (!box) return;
    const items = Object.entries(D.traps).filter(([k, v]) => v > 0 && T.traps[k]).sort((a, b) => b[1] - a[1]);
    const W = 420, rowH = 26, m = { l: 236, r: 40, t: 4, b: 22 };
    const H = m.t + m.b + items.length * rowH;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": T.trapsAria }, box);
    const x = v => m.l + v / 70 * (W - m.l - m.r);
    el("line", { x1: x(0), x2: x(0), y1: m.t, y2: H - m.b, class: "base-l" }, svg);
    items.forEach(([k, v], i) => {
      const cy = m.t + i * rowH + rowH / 2;
      el("text", { x: m.l - 8, y: cy + 4, "text-anchor": "end", class: "lbl" }, svg, T.traps[k]);
      bindTip(el("rect", { x: x(0), y: cy - 8, width: Math.max(2, x(v) - x(0)), height: 16, rx: 3, class: "bar" }, svg), fmt(T.tipTrap, { name: T.traps[k], v }));
      el("text", { x: x(v) + 6, y: cy + 4, class: "lbl" }, svg, v + "%");
    });
    fit(svg, W, H);
  })();

  /* model summary table */
  (function () {
    const t = document.getElementById("mt");
    if (!t) return;
    const H = T.table;
    const reasoning = r => r.startsWith("mandatory") ? T.reasoningVal.mandatory : r.includes("off") ? T.reasoningVal.off : T.reasoningVal.on;
    const effort = m => (m.effort === "none" ? T.effortOff : (T.effortVal && T.effortVal[m.effort]) || m.effort) + (m.effortSet ? "†" : "");
    let h = `<thead><tr><th>${H.model}</th><th>${H.reasoning}</th><th>${H.effort}</th><th>${H.cost}</th><th>${H.A}</th><th>${H.B}</th><th>${H.C}</th><th>${H.fa}</th><th>${H.det}</th><th>${H.cons}</th><th>${H.sem}</th></tr></thead><tbody>`;
    let tier = "";
    for (const m of D.models) {
      if (m.tier !== tier) { tier = m.tier; h += `<tr class="tier"><td colspan="11">${fmt(T.tierRow, { tier: T.tier[tier] })}</td></tr>`; }
      h += `<tr><td class="name">${m.name}</td><td>${reasoning(m.reasoning)}</td><td>${effort(m)}</td><td>$${m.costPer1k.toFixed(2)}</td>` +
        `<td class="${m.A >= 25 ? "hl-bad" : ""}">${m.A}% <span class="note">[${m.A_lo}–${m.A_hi}]</span></td>` +
        `<td>${m.B === null ? "–" : m.B + "%"}</td><td class="hl-good">${m.C}%</td><td>${m.falseAlarm}%</td><td>${m.detect}%</td>` +
        `<td>${m.consistency === null ? "–" : m.consistency + "%"}</td><td>${m.semA}% → ${m.semC}%</td></tr>`;
    }
    t.innerHTML = h + "</tbody>";
  })();

  /* language menu: close on outside click or Escape */
  const langMenu = document.querySelector("details.lang");
  if (langMenu) {
    document.addEventListener("click", e => { if (langMenu.open && !langMenu.contains(e.target)) langMenu.open = false; });
    document.addEventListener("keydown", e => { if (e.key === "Escape" && langMenu.open) { langMenu.open = false; langMenu.querySelector("summary").focus(); } });
  }

  /* copy BibTeX */
  const btn = document.getElementById("copy-bib");
  if (btn) btn.addEventListener("click", () => {
    const text = document.getElementById("bibtex").textContent;
    const done = () => { btn.textContent = T.copied; setTimeout(() => { btn.textContent = T.copy; }, 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => {
      const r = document.createRange(); r.selectNodeContents(document.getElementById("bibtex"));
      const s = getSelection(); s.removeAllRanges(); s.addRange(r);
    });
  });
})();
