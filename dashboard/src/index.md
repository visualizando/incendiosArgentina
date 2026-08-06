---
title: Incendios en Argentina
---

```js
import {aggregateCells, fireMap} from "./components/fire-map.js";

const source = await FileAttachment("./data/generated/summary.json").json();
const argentina = await FileAttachment("./data/argentina-outline-simplified.geojson").json();
const gridFiles = new Map([
  [2019, FileAttachment("./data/generated/grid-2019.json")],
  [2020, FileAttachment("./data/generated/grid-2020.json")],
  [2021, FileAttachment("./data/generated/grid-2021.json")],
  [2022, FileAttachment("./data/generated/grid-2022.json")],
  [2023, FileAttachment("./data/generated/grid-2023.json")],
  [2024, FileAttachment("./data/generated/grid-2024.json")],
  [2025, FileAttachment("./data/generated/grid-2025.json")],
  [2026, FileAttachment("./data/generated/grid-2026.json")]
]);

const defaultEnd = source.meta.lastDate;
const defaultStart = `${Math.max(2019, Number(defaultEnd.slice(0, 4)) - 1)}-${defaultEnd.slice(5)}`;
const startInput = Inputs.date({label: "Desde", value: defaultStart, min: source.meta.firstDate, max: source.meta.lastDate});
const endInput = Inputs.date({label: "Hasta", value: defaultEnd, min: source.meta.firstDate, max: source.meta.lastDate});
```

```js
const selectedStart = Generators.input(startInput);
```

```js
const selectedEnd = Generators.input(endInput);
```

```js
const inputDate = (value) => {
  const text = String(value);
  return /^d{4}-d{2}-d{2}$/.test(text) ? text : new Date(value).toISOString().slice(0, 10);
};
const selectedStartDate = inputDate(selectedStart);
const selectedEndDate = inputDate(selectedEnd);
const from = selectedStartDate <= selectedEndDate ? selectedStartDate : selectedEndDate;
const to = selectedStartDate <= selectedEndDate ? selectedEndDate : selectedStartDate;
const fromDate = new Date(`${from}T00:00:00Z`);
const toDate = new Date(`${to}T00:00:00Z`);
const epoch = new Date("2019-01-01T00:00:00Z");
const firstDay = Math.round((fromDate - epoch) / 86400000);
const lastDay = Math.round((toDate - epoch) / 86400000);
const filteredDaily = source.daily.filter((d) => d.date >= from && d.date <= to);
const years = d3.range(fromDate.getUTCFullYear(), toDate.getUTCFullYear() + 1);
const gridRows = (await Promise.all(years.map((year) => gridFiles.get(year).json()))).flat();
const mapCells = aggregateCells(gridRows, firstDay, lastDay);

const detections = d3.sum(filteredDaily, (d) => d.count);
const frpTotal = d3.sum(filteredDaily, (d) => d.frpSum);
const peak = d3.greatest(filteredDaily, (d) => d.count);
const selectedDays = filteredDaily.length;
```

<div class="hero">
  <div>
    <p class="eyebrow">Serie histórica · 2019–2026</p>
    <h1>Incendios en Argentina</h1>
    <p class="dek">Una exploración de las detecciones de anomalías térmicas registradas por VIIRS. Cada punto es una señal satelital, no una estimación de superficie quemada.</p>
  </div>
  <div class="source-note">
    <span>Fuente</span>
    <strong>NASA FIRMS · NOAA-20</strong>
    <small>Actualizado hasta ${source.meta.lastDate}</small>
  </div>
</div>

<div class="filter-panel">
  <div class="filter-copy">
    <span>Período seleccionado</span>
    <strong>${formatDate(from)} — ${formatDate(to)}</strong>
  </div>
  <div class="date-controls">${startInput}${endInput}</div>
</div>

<div class="kpi-grid">
  <div class="kpi"><span>Detecciones</span><strong>${detections.toLocaleString("es-AR")}</strong><small>${selectedDays.toLocaleString("es-AR")} días con observaciones</small></div>
  <div class="kpi"><span>Potencia radiativa acumulada</span><strong>${formatCompact(frpTotal)} MW</strong><small>Suma de FRP de las detecciones</small></div>
  <div class="kpi"><span>Pico diario</span><strong>${peak?.count.toLocaleString("es-AR") ?? "—"}</strong><small>${peak ? formatDate(peak.date) : "Sin datos"}</small></div>
  <div class="kpi"><span>Celdas activas</span><strong>${mapCells.length.toLocaleString("es-AR")}</strong><small>Cuadrícula nacional de 0,1°</small></div>
</div>

<div class="chart-card">
  <div class="card-heading">
    <div><span>Evolución temporal</span><h2>Detecciones por día</h2></div>
    <p>La banda encendida corresponde al período filtrado.</p>
  </div>
  ${resize((width) => Plot.plot({
    width,
    height: 300,
    marginLeft: 52,
    x: {type: "utc", label: null},
    y: {grid: true, label: "Detecciones", nice: true},
    marks: [
      Plot.areaY(source.daily, {x: (d) => new Date(`${d.date}T00:00:00Z`), y: "count", fill: "#342729"}),
      Plot.lineY(source.daily, {x: (d) => new Date(`${d.date}T00:00:00Z`), y: "count", stroke: "#73585d", strokeWidth: 1}),
      Plot.areaY(filteredDaily, {x: (d) => new Date(`${d.date}T00:00:00Z`), y: "count", fill: "#ee5b36", fillOpacity: 0.38}),
      Plot.lineY(filteredDaily, {x: (d) => new Date(`${d.date}T00:00:00Z`), y: "count", stroke: "#ff8056", strokeWidth: 1.5, tip: true}),
      Plot.ruleY([0])
    ]
  }))}
</div>

<div class="map-card">
  <div class="card-heading">
    <div><span>Distribución espacial</span><h2>Actividad térmica del período</h2></div>
    <p>El tamaño representa cantidad de detecciones; el color, el FRP máximo observado.</p>
  </div>
  <div class="map-wrap">${resize((width) => fireMap(mapCells, argentina, {width, height: Math.max(480, Math.min(700, width * 0.66))}))}</div>
  <div class="legend"><span>FRP máximo</span><i></i><small>menor</small><div class="gradient"></div><small>mayor</small></div>
</div>

<div class="method-note">
  <strong>Cómo leer el mapa</strong>
  <p>Las detecciones fueron agrupadas en celdas de 0,1° para hacer posible una exploración fluida de toda la serie. La presencia repetida de señales no equivale a hectáreas quemadas ni permite identificar por sí sola un incendio individual.</p>
</div>

```js
function formatDate(value) {
  return new Intl.DateTimeFormat("es-AR", {day: "2-digit", month: "short", year: "numeric", timeZone: "UTC"})
    .format(new Date(`${value}T00:00:00Z`));
}

function formatCompact(value) {
  return new Intl.NumberFormat("es-AR", {notation: "compact", maximumFractionDigits: 1}).format(value);
}
```
