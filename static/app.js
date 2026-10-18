let dayChart, subjectChart;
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

function draw(chart, canvasId, type, labels, data) {
  if (chart) chart.destroy();
  return new Chart($(canvasId), {
    type,
    data: { labels, datasets: [{ data, backgroundColor: "#4f6bed" }] },
    options: { plugins: { legend: { display: type === "doughnut" } } },
  });
}

async function refresh() {
  const [sessions, stats] = await Promise.all([
    api("/api/sessions").then((r) => r.json()),
    api("/api/stats").then((r) => r.json()),
  ]);
  $("total").textContent = (stats.total_minutes / 60).toFixed(1);
  $("streak").textContent = stats.streak;
  dayChart = draw(dayChart, "dayChart", "bar",
    stats.last_7_days.map((d) => d.day.slice(5)), stats.last_7_days.map((d) => d.minutes));
  subjectChart = draw(subjectChart, "subjectChart", "doughnut",
    stats.by_subject.map((s) => s.subject), stats.by_subject.map((s) => s.minutes));
  $("list").innerHTML = sessions.map((s) =>
    `<li><span><b>${esc(s.subject)}</b> · ${s.minutes} min · ${s.day} ${esc(s.note)}</span>
     <button data-id="${s.id}">✕</button></li>`).join("");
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
  if (e.target.dataset.id) { await api(`/api/sessions/${e.target.dataset.id}`, { method: "DELETE" }); refresh(); }
});

refresh();
