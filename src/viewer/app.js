"use strict";
const byId = id => document.getElementById(id);
// Load the bundled variable font directly from memory, including when opened offline.
const fontBytes = Uint8Array.from(atob(byId("geist-font").textContent), char => char.charCodeAt(0));
document.fonts.add(new FontFace("Geist", fontBytes, {weight: "100 900"}));
const register = JSON.parse(byId("audit-data").textContent);
const collections = {
  findings: {name: "Finding", status: "Severity", facets: ["issueType", "field", "severity", "impact", "scopeType", "novelty", "links"]},
  papers: {name: "Paper", status: "Year", facets: ["field", "tier", "readingDepth", "citationBand"]},
  claims: {name: "Claim", status: "Coverage", facets: ["coverage", "field", "outcome", "role"]},
  holds: {name: "Hold", status: "Status", facets: ["field", "links", "rationaleKind"]},
};
const labels = {
  issueType: "Issue type", impact: "Impact", scopeType: "Affected source", novelty: "Prior disclosure",
  links: "Claim links", field: "Field", severity: "Severity", url: "URL", sourceUrl: "Source URL",
  tier: "Tier", readingDepth: "Reading depth", citationBand: "Citation band", role: "Role",
  coverage: "Coverage", outcome: "Outcome", rationaleKind: "Hold reason", doi: "DOI",
  sha256: "SHA-256", id: "ID", claimIds: "Linked claims", claimId: "Primary claim", paperId: "Paper ID",
  whatHolds: "What still holds", nextEvidence: "Evidence still needed", priorityEvidence: "Disclosure evidence",
};
const displayValues = {
  no_prior_found: "No earlier report located", reported_before: "Previously reported",
  unresolved: "Earlier disclosure unresolved", downstream: "Downstream use", release: "Author release",
};
const papers = new Map(register.papers.map(row => [row.id, row]));
const claims = new Map();
for (const row of register.claims) {
  if (!claims.has(row.paperId)) claims.set(row.paperId, new Map());
  claims.get(row.paperId).set(row.id, row);
}
// Reading labels use the register order within each paper. Canonical IDs still
// drive routes, row lookups, raw JSON and searches for a known identifier.
const readingLabels = new WeakMap();
for (const type of ["claims", "holds"]) {
  const counts = new Map();
  for (const row of register[type]) {
    const number = (counts.get(row.paperId) ?? 0) + 1;
    counts.set(row.paperId, number);
    readingLabels.set(row, collections[type].name + " " + number);
  }
}
function readingLabel(type, row) {
  return readingLabels.get(row) ?? collections[type].name + " " + row.id;
}
const format = number => number.toLocaleString("en-US");
const pageSize = 10;
const dialog = byId("record");
let collection = "findings";
let dimension = "issueType";
let page = 1;
let selected = new Map();
let focusOnReturn = null;

function node(tag, text, className) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (className) el.className = className;
  return el;
}
function button(text, action, pressed) {
  const el = node("button", text);
  el.type = "button";
  el.onclick = action;
  if (pressed !== undefined) el.setAttribute("aria-pressed", String(pressed));
  return el;
}
function humanize(text) {
  const spaced = String(text).replace(/([a-z])([A-Z])/g, "$1 $2").replaceAll("_", " ");
  return spaced.charAt(0).toUpperCase() + spaced.slice(1);
}
function label(key) {
  return Object.hasOwn(labels, key) ? labels[key] : humanize(key);
}
function display(key, value) {
  if (value == null) return "Unrecorded";
  if (key === "issueType") return register.issueTypes[value]?.label ?? value;
  if ((key === "novelty" || key === "scopeType") && Object.hasOwn(displayValues, value)) return displayValues[value];
  if (["coverage", "impact", "role", "outcome", "scopeType", "readingDepth"].includes(key)) return humanize(value);
  return String(value);
}
function paperOf(type, row) {
  return type === "papers" ? row : papers.get(row.paperId);
}
function linkedIds(row) {
  return row.claimIds ?? (row.claimId == null ? [] : [row.claimId]);
}
function facet(row, key) {
  if (key === "field") return paperOf(collection, row).field;
  if (key === "links") {
    const n = linkedIds(row).length;
    return n === 0 ? "Paper level" : n === 1 ? "One claim" : "Multiple claims";
  }
  return row[key] ?? null;
}
function titleOf(type, row) {
  if (type === "papers") return row.title;
  if (type === "claims") return row.statement;
  if (type === "holds") return row.plainClaim || row.detail;
  return row.headline || row.plain?.result || row.corrected || row.detail;
}
function idPart(id) {
  // JSON can contain lone UTF-16 surrogates. Reserve an impossible UTF-8 prefix for those IDs.
  try {
    return encodeURIComponent(id);
  } catch (error) {
    if (!(error instanceof URIError)) throw error;
    return "%FF" + encodeURIComponent(JSON.stringify(id));
  }
}
function route(type, row) {
  const id = idPart(row.id);
  if (type === "findings") return "#finding-" + id;
  if (type === "claims") return "#claim/" + idPart(row.paperId) + "/" + id;
  return "#" + collections[type].name.toLowerCase() + "/" + id;
}
// Use the generated routes as keys so IDs are opaque, including slashes, percent signs and fragments.
const records = new Map();
for (const type of Object.keys(collections)) {
  for (const row of register[type]) records.set(route(type, row), {type, row});
}
const sortedFindings = register.findings.slice().sort((a, b) => b.grade - a.grade || a.id - b.id);
const searchable = new WeakMap();
function searchText(type, row) {
  if (!searchable.has(row)) {
    const paper = paperOf(type, row);
    const values = [paper.title, paper.id, paper.doi, ...paper.authors, readingLabel(type, row)];
    function add(value) {
      if (value == null) return;
      if (typeof value === "object") Object.values(value).forEach(add);
      else values.push(value);
    }
    add(row);
    for (const key of collections[type].facets) values.push(display(key, facet(row, key)));
    searchable.set(row, values.join(" ").toLowerCase());
  }
  return searchable.get(row);
}

function renderTabs() {
  byId("collections").replaceChildren(...Object.keys(collections).map(type => {
    const el = button(humanize(type), () => {
      if (collection === type) return;
      collection = type;
      dimension = collections[type].facets[0];
      selected.clear();
      refresh();
      byId("collections").querySelector('[aria-pressed=true]').focus();
    }, collection === type);
    el.dataset.set = type;
    return el;
  }));
  byId("dimensions").replaceChildren(...collections[collection].facets.map(key => {
    const el = button(label(key), () => {
      dimension = key;
      render();
      byId("dimensions").querySelector('[aria-pressed=true]').focus();
    }, dimension === key);
    el.dataset.dim = key;
    return el;
  }));
}
function renderChoices(rows, counts) {
  const values = Array.from(new Set(rows.map(row => facet(row, dimension))));
  const count = value => counts.get(value) || 0;
  values.sort((a, b) => count(b) - count(a) || display(dimension, a).localeCompare(display(dimension, b)));
  const max = count(values[0]) || 1;
  const choices = values.map(value => {
    const active = selected.has(dimension) && selected.get(dimension) === value;
    const el = button("", () => {
      if (active) selected.delete(dimension);
      else selected.set(dimension, value);
      refresh();
      const next = Array.from(byId("choices").children).find(choice => choice.dataset.choice === el.dataset.choice);
      if (next && !next.disabled) next.focus();
      else byId("query").focus();
    }, active);
    el.dataset.choice = value ?? "";
    el.className = "choice";
    el.disabled = !count(value) && !active;
    const bar = node("i");
    bar.style.width = (count(value) * 100 / max) + "%";
    bar.setAttribute("aria-hidden", "true");
    el.append(node("span", display(dimension, value)), node("small", format(count(value))), bar);
    return el;
  });
  byId("choices").replaceChildren(...choices);
  byId("chips").replaceChildren(...Array.from(selected, ([key, value]) => {
    const text = label(key) + " · " + display(key, value);
    const el = button(text + " ×", () => {
      selected.delete(key);
      refresh();
      byId("query").focus();
    });
    el.setAttribute("aria-label", "Remove filter " + text);
    return el;
  }));
  byId("definition").textContent = register.issueTypes[selected.get("issueType")]?.definition || "";
}
function rowLink(row) {
  const paper = paperOf(collection, row);
  const el = node("a", undefined, "row");
  el.href = route(collection, row);
  const title = titleOf(collection, row);
  const subject = node("span", title.length > 185 ? title.slice(0, 182) + "…" : title, "subject");
  if (collection !== "papers") subject.append(node("small", paper.title, "subtitle"));
  const badge = node("span", undefined, "tag");
  if (collection === "findings") {
    badge.textContent = row.severity + " · " + row.grade;
    badge.classList.add(row.severity);
  } else if (collection === "claims") badge.textContent = display("coverage", row.coverage);
  else if (collection === "papers") badge.textContent = row.year ?? "Unrecorded";
  else badge.textContent = "On hold";
  el.append(node("span", readingLabels.get(row) ?? ((collection === "findings" ? "#" : "") + row.id), "id"), subject,
    node("span", paper.field, "field"), badge);
  return el;
}
function render() {
  const rows = collection === "findings" ? sortedFindings : register[collection];
  const query = byId("query").value.trim().toLowerCase();
  const findingId = collection === "findings" && /^#?\d+$/.test(query) ? Number(query.replace("#", "")) : null;
  const counts = new Map();
  const results = [];
  for (const row of rows) {
    if (findingId !== null ? row.id !== findingId : query && !searchText(collection, row).includes(query)) continue;
    if (Array.from(selected).some(([key, value]) => key !== dimension && facet(row, key) !== value)) continue;
    const value = facet(row, dimension);
    counts.set(value, (counts.get(value) || 0) + 1);
    if (!selected.has(dimension) || selected.get(dimension) === value) results.push(row);
  }
  renderTabs();
  renderChoices(rows, counts);
  byId("reset").hidden = !query && !selected.size;
  const pages = Math.max(1, Math.ceil(results.length / pageSize));
  page = Math.min(page, pages);
  const noun = rows.length === 1 ? collections[collection].name.toLowerCase() : collection;
  byId("count").textContent = format(results.length) + (results.length < rows.length ? " of " + format(rows.length) : "") + " " + noun;
  byId("subject-head").textContent = collections[collection].name;
  byId("status-head").textContent = collections[collection].status;
  const links = results.slice((page - 1) * pageSize, page * pageSize).map(rowLink);
  byId("list").replaceChildren(...(links.length ? links : [node("p", query || selected.size
    ? "No matching records. Clear a filter or try another search." : "No " + collection + " in this edition.", "empty")]));
  const pager = byId("pager");
  pager.replaceChildren();
  if (pages > 1) {
    function step(delta) {
      page += delta;
      render();
      byId("list").querySelector("a").focus();
    }
    const prev = button("← Previous", () => step(-1));
    const next = button("Next →", () => step(1));
    prev.disabled = page === 1;
    next.disabled = page === pages;
    pager.append(prev, node("span", "Page " + page + " of " + pages), next);
  }
}
function refresh() {
  page = 1;
  render();
}

function externalLink(text) {
  // Only absolute, credential-free HTTP(S) sources become clickable. All else stays literal.
  if (!/^https?:\/\//i.test(text) || /[\s\\\u0000-\u001f\u007f]/u.test(text)) return node("span", text);
  try {
    const url = new URL(text);
    if (url.username || url.password || !url.hostname) return node("span", text);
    const link = node("a", text);
    link.href = url.href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    return link;
  } catch {
    return node("span", text);
  }
}
function valueNode(key, value) {
  if (value == null || value === "") return node("span", "Unrecorded");
  if (Array.isArray(value)) {
    if (!value.length) return node("span", "None listed");
    const list = node("ul");
    for (const item of value) {
      const li = node("li");
      li.append(valueNode(key, item));
      list.append(li);
    }
    return list;
  }
  if (typeof value === "object") return fieldList(Object.entries(value));
  if (["url", "sourceUrl", "citationUrl", "workUrl"].includes(key)) return externalLink(value);
  return node("span", display(key, value));
}
function fieldList(entries) {
  const dl = node("dl");
  for (const [key, value] of entries) {
    const dd = node("dd");
    dd.append(valueNode(key, value));
    dl.append(node("dt", label(key)), dd);
  }
  return dl;
}
const narrativeOrder = {
  findings: ["reported", "corrected", "detail", "testResult", "derivation", "consequence", "whatHolds", "scope", "gradeReason", "priorityEvidence"],
  claims: ["locator", "method", "derivation", "result", "scope", "nextEvidence"],
  holds: ["detail", "plainResult", "rationale"],
  papers: ["readingLimits"],
};
const narrativeLabels = {reported: "What was reported", corrected: "What the audit found", detail: "Account",
  testResult: "Decisive check", gradeReason: "Reason for the grade", scope: "Scope of the check"};
function relatedLink(type, row, text) {
  const link = node("a", text);
  link.href = route(type, row);
  return link;
}
function related(inside, type, row) {
  const paper = paperOf(type, row);
  if (type !== "papers") {
    inside.append(node("h3", "Paper"), relatedLink("papers", paper, paper.title));
  }
  function group(heading, type, rows) {
    if (!rows.length) return;
    const list = node("ul");
    for (const other of rows) {
      const li = node("li");
      li.append(relatedLink(type, other, readingLabel(type, other) + " · " + titleOf(type, other)));
      list.append(li);
    }
    inside.append(node("h3", heading), list);
  }
  if (type === "findings" || type === "holds") {
    const ids = linkedIds(row);
    group("Linked claims", "claims", ids.map(id => claims.get(paper.id).get(id)));
    if (!ids.length) inside.append(node("p", "Paper-level record. No individual claim is linked."));
    return;
  }
  if (type === "papers") group("Claims", "claims", Array.from(claims.get(paper.id)?.values() || []));
  for (const kind of ["findings", "holds"]) {
    group(humanize(kind), kind, register[kind].filter(issue =>
      issue.paperId === paper.id && (type === "papers" || linkedIds(issue).includes(row.id))));
  }
}
function showRoute() {
  const hash = location.hash;
  if (!hash || hash === "#register") {
    if (dialog.open) dialog.close();
    if (focusOnReturn?.isConnected) focusOnReturn.focus({preventScroll: true});
    focusOnReturn = null;
    return;
  }
  if (!dialog.open) focusOnReturn = document.activeElement;
  const inside = byId("inside");
  inside.replaceChildren();
  const record = records.get(hash);
  const heading = node("h2");
  heading.id = "record-title";
  if (!record) {
    heading.textContent = "Record unavailable";
    inside.append(heading, node("p", "This link does not identify a record in this edition."));
  } else {
    const {type, row} = record;
    const title = titleOf(type, row);
    heading.textContent = title;
    inside.append(node("p", readingLabel(type, row) + " · " + paperOf(type, row).field, "eyebrow"), heading);
    const classification = collections[type].facets.filter(key => Object.hasOwn(row, key));
    if (type === "findings") classification.splice(1, 0, "grade");
    inside.append(fieldList(classification.map(key => [key, row[key]])));
    const shown = new Set(classification);
    for (const key of narrativeOrder[type]) {
      if (row[key]) {
        if (row[key] !== title) inside.append(node("h3", narrativeLabels[key] ?? label(key)), node("p", row[key]));
        shown.add(key);
      }
    }
    const titleKey = {papers: "title", claims: "statement", findings: "headline", holds: "plainClaim"}[type];
    shown.add(titleKey);
    if (readingLabels.has(row)) shown.add("id"); // Already in the heading.
    const claimLabel = id => readingLabels.get(claims.get(row.paperId).get(id));
    const metadata = Object.entries(row).filter(([key]) => !shown.has(key)).map(([key, value]) => {
      if (key === "claimId" && value != null) return [key, claimLabel(value)];
      if (key === "claimIds") return [key, value.map(claimLabel)];
      return [key, value];
    });
    inside.append(node("h3", "Record details"), fieldList(metadata));
    related(inside, type, row);
    const raw = node("details");
    raw.append(node("summary", "Complete public row (JSON)"), node("pre", JSON.stringify(row, null, 2)));
    inside.append(raw);
  }
  if (!dialog.open) dialog.showModal();
  byId("close").focus({preventScroll: true});
  dialog.scrollTop = 0;
}
function closeRecord() {
  // Replace only the fragment. Works for local files without a server or history permission.
  location.replace("#register");
}
byId("query").addEventListener("input", refresh);
byId("reset").onclick = () => {
  selected.clear();
  byId("query").value = "";
  refresh();
  byId("query").focus();
};
byId("close").onclick = closeRecord;
dialog.addEventListener("cancel", event => {
  event.preventDefault();
  closeRecord();
});
dialog.addEventListener("click", event => {
  if (event.target !== dialog) return;
  const box = dialog.getBoundingClientRect();
  if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) closeRecord();
});
window.addEventListener("hashchange", showRoute);
function total(type) {
  const n = register[type].length;
  return format(n) + " " + (n === 1 ? collections[type].name.toLowerCase() : type);
}
function renderPaperChart() {
  // Match the edition's paper-counts query. Several findings can refer to one paper.
  const affected = new Set();
  const serious = new Set();
  const central = new Set();
  for (const finding of register.findings) {
    if (finding.scopeType !== "publication") continue;
    affected.add(finding.paperId);
    if (finding.grade < 5) continue;
    serious.add(finding.paperId);
    if (finding.impact !== "weakened" && finding.impact !== "overturned") continue;
    const paperClaims = claims.get(finding.paperId);
    if (linkedIds(finding).some(id => paperClaims?.get(id)?.role === "central")) central.add(finding.paperId);
  }

  const chart = byId("paper-chart");
  const caption = node("figcaption", "Publication errors across " + total("papers"));
  caption.id = "paper-chart-title";
  chart.append(caption);
  const measures = [
    [affected.size, "with a publication error", "print-bar"],
    [serious.size, "with a serious publication error", "print-bar coral"],
    [central.size, "with an error that undermined a main conclusion", "print-bar red"],
  ];
  for (const [count, description, ink] of measures) {
    const row = node("div", undefined, "paper-measure");
    const label = node("div", undefined, "measure-label");
    label.append(node("strong", format(count)), document.createTextNode(" "), node("span", description));
    const track = node("div", undefined, "measure-track");
    track.setAttribute("aria-hidden", "true");
    const mark = node("i", undefined, ink);
    mark.style.width = (papers.size ? 100 * count / papers.size : 0) + "%";
    track.append(mark);
    row.append(label, track);
    chart.append(row);
  }
}
renderPaperChart();
byId("overview").textContent = ["papers", "claims", "findings", "holds"].map(total).join(" · ");
const checked = register.claims.filter(row => row.coverage === "direct" || row.coverage === "partial");
const differences = checked.filter(row => row.outcome === "discrepancy");
byId("claim-summary").textContent = "Of " + total("claims") + " in this edition, " + format(checked.length) +
  " received a direct or partial check. Of those checked, " + format(differences.length) + " had a discrepancy outcome.";
render();
showRoute();
