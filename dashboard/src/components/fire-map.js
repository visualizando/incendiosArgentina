import {
  create,
  geoMercator,
  geoPath,
  interpolateYlOrRd,
  max,
  scaleSqrt,
  scaleSequentialLog
} from "npm:d3";

export function aggregateCells(records, firstDay, lastDay) {
  const cells = new Map();
  for (const [day, latitude, longitude, count, frpSum, frpMax] of records) {
    if (day < firstDay || day > lastDay) continue;
    const key = `${latitude},${longitude}`;
    const current = cells.get(key);
    if (current) {
      current.count += count;
      current.frpSum += frpSum;
      current.frpMax = Math.max(current.frpMax, frpMax);
    } else {
      cells.set(key, {latitude, longitude, count, frpSum, frpMax});
    }
  }
  return Array.from(cells.values());
}

export function fireMap(data, land, {width = 900, height = 580} = {}) {
  const pixelRatio = Math.min(devicePixelRatio || 1, 2);
  const canvas = create("canvas").node();
  canvas.width = Math.round(width * pixelRatio);
  canvas.height = Math.round(height * pixelRatio);
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", `Mapa de Argentina con ${data.length.toLocaleString("es-AR")} celdas con detecciones térmicas`);

  const context = canvas.getContext("2d");
  context.scale(pixelRatio, pixelRatio);
  const projection = geoMercator().fitExtent([[22, 18], [width - 22, height - 18]], land);
  const path = geoPath(projection, context);

  context.fillStyle = "#101719";
  context.beginPath();
  path(land);
  context.fill();
  context.strokeStyle = "#536064";
  context.lineWidth = 0.55;
  context.stroke();

  if (!data.length) return canvas;

  const maxCount = max(data, (d) => d.count);
  const maxFrp = Math.max(2, max(data, (d) => d.frpMax));
  const radius = scaleSqrt().domain([1, maxCount]).range([1.1, 5.5]).clamp(true);
  const color = scaleSequentialLog(interpolateYlOrRd).domain([1, Math.min(maxFrp, 350)]).clamp(true);

  context.globalCompositeOperation = "lighter";
  context.globalAlpha = 0.78;
  for (const item of data.slice().sort((a, b) => a.frpMax - b.frpMax)) {
    const point = projection([item.longitude, item.latitude]);
    if (!point) continue;
    context.beginPath();
    context.arc(point[0], point[1], radius(item.count), 0, 2 * Math.PI);
    context.fillStyle = color(Math.max(1, item.frpMax));
    context.fill();
  }
  context.globalAlpha = 1;
  context.globalCompositeOperation = "source-over";
  return canvas;
}
