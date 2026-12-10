let dayChart, subjectChart;
let sessions = [];
let editingId = null;
const $ = (id) => document.getElementById(id);

async function api(path, opts) {
  const res = await fetch(path, opts);
  if (!res.ok && res.status !== 400) throw new Error("Request failed");
  return res;
}

function esc(s) {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}
const escAttr = (s) => esc(s).replace(/"/g, "&quot;");

function draw(chart, canvasId, type, labels, data) {
  if (chart) chart.destroy();
  return new Chart($(canvasId), {
    type,
    data: { labels, datasets: [{ data, backgroundColor: "#4f6bed" }] },
    options: { plugins: { legend: { display: type === "doughnut" } } },
  });
}

function viewRow(s) {
  return `<li><span><b>${esc(s.subject)}</b> · ${s.minutes} min · ${s.day} ${esc(s.note)}</span>
    <span class="actions">
      <button class="edit" data-act="edit" data-id="${s.id}">Edit</button>
      <button data-act="del" data-id="${s.id}">✕</button>
    </span></li>`;
}

function editRow(s) {
  return `<li class="editing">
    <input id="e-subject" value="${escAttr(s.subject)}">
    <input id="e-minutes" type="number" min="1" value="${s.minutes}">
    <input id="e-note" value="${escAttr(s.note)}">
    <span class="actions">
      <button class="save" data-act="save" data-id="${s.id}">Save</button>
      <button class="cancel" data-act="cancel">Cancel</button>
    </span></li>`;
}

function renderList() {
  $("list").innerHTML = sessions.map((s) => (s.id === editingId ? editRow(s) : viewRow(s))).join("");
}

async function refresh() {
  const [list, stats] = await Promise.all([
    api("/api/sessions").then((r) => r.json()),
    api("/api/stats").then((r) => r.json()),
  ]);
  sessions = list;
  $("total").textContent = (stats.total_minutes / 60).toFixed(1);
  $("streak").textContent = stats.streak;
  dayChart = draw(dayChart, "dayChart", "bar",
    stats.last_7_days.map((d) => d.day.slice(5)), stats.last_7_days.map((d) => d.minutes));
  subjectChart = draw(subjectChart, "subjectChart", "doughnut",
    stats.by_subject.map((s) => s.subject), stats.by_subject.map((s) => s.minutes));
  renderList();
}

$("add").addEventListener("click", async () => {
  const body = { subject: $("subject").value, minutes: $("minutes").value, note: $("note").value };
  const res = await api("/api/sessions", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  $("error").textContent = res.ok ? "" : (await res.json()).error;
  if (res.ok) { ["subject", "minutes", "note"].forEach((i) => ($(i).value = "")); refresh(); }
});

$("list").addEventListener("click", async (e) => {
  const { act, id } = e.target.dataset;
  if (!act) return;
  if (act === "edit") { editingId = Number(id); renderList(); }
  else if (act === "cancel") { editingId = null; renderList(); }
  else if (act === "del") { await api(`/api/sessions/${id}`, { method: "DELETE" }); refresh(); }
  else if (act === "save") {
    const body = { subject: $("e-subject").value, minutes: $("e-minutes").value, note: $("e-note").value };
    const res = await api(`/api/sessions/${id}`, {
      method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    });
    $("error").textContent = res.ok ? "" : (await res.json()).error;
    if (res.ok) { editingId = null; refresh(); }
  }
});

refresh();
