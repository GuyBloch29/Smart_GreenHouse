async function fetchJSON(url) {
  const r = await fetch(url);
  return await r.json();
}

function tsToLocal(ts) { try { return new Date(ts).toLocaleTimeString(); } catch(e){ return ts; } }

let dhtChart, lightChart;

function makeLineChart(ctx, label, datasets) {
  return new Chart(ctx, {
    type: "line",
    data: { datasets },
    options: {
      responsive: true,
      interaction: { mode: "nearest", intersect: false },
      scales: { x: { type: "time", time: { unit: "minute" } }, y: { beginAtZero: false } },
      plugins: { legend: { labels: { color: "#eef2ff" } } }
    }
  });
}

function mapDHT(readings) {
  const t = [], h = [];
  readings.filter(r => r.sensor === "dht").forEach(r => {
    t.push({ x: r.ts, y: r.temperature });
    h.push({ x: r.ts, y: r.humidity });
  });
  return { t, h };
}

function mapLIGHT(readings) {
  const l = [];
  readings.filter(r => r.sensor === "light").forEach(r => l.push({ x: r.ts, y: r.lux }));
  return l;
}

function renderRelays(relays) {
  const relaysDiv = document.getElementById("relays");
  relaysDiv.innerHTML = `
    <div class="chip ${relays.fan ? "on" : ""}">Fan: ${relays.fan ? "ON" : "OFF"}</div>
    <div class="chip ${relays.pump ? "on" : ""}">Pump: ${relays.pump ? "ON" : "OFF"}</div>
    <div class="chip">Updated: ${relays.ts ? tsToLocal(relays.ts) : "-"}</div>
    <a href="/manual" style="color: var(--accent); text-decoration:none; margin-left:8px;">Manual →</a>
  `;
}

async function refresh() {
  const [readings, alerts, relays] = await Promise.all([
    fetchJSON("/api/latest"),
    fetchJSON("/api/alerts"),
    fetchJSON("/api/relays"),
  ]);

  renderRelays(relays);

  const { t, h } = mapDHT(readings);
  dhtChart.data.datasets = [
    { label: "Temperature (°C)", data: t },
    { label: "Humidity (%)", data: h },
  ];
  dhtChart.update();

  const l = mapLIGHT(readings);
  lightChart.data.datasets = [{ label: "Lux", data: l }];
  lightChart.update();

  const list = document.getElementById("alertsList");
  list.innerHTML = alerts
    .map(
      (a) =>
        `<li class="alert ${a.level}"><strong>${a.level.toUpperCase()}</strong> - ${a.message} <small>(${tsToLocal(
          a.ts
        )})</small></li>`
    )
    .join("");
}

async function refreshRelaysOnly() {
  const relays = await fetchJSON("/api/relays");
  renderRelays(relays);
}

async function init() {
  dhtChart = makeLineChart(document.getElementById("dhtChart"), "DHT", [
    { label: "Temperature (°C)", data: [] },
    { label: "Humidity (%)", data: [] },
  ]);
  lightChart = makeLineChart(document.getElementById("lightChart"), "Light", [
    { label: "Lux", data: [] },
  ]);

  await refresh();
  setInterval(refresh, 60000);        // גרפים + התראות: כל דקה
  setInterval(refreshRelaysOnly, 5000); // סטטוס Fan/Pump: כל 5 שניות
}
window.addEventListener("load", init);
