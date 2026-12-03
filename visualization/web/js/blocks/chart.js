// Chart block: HTML legend + a canvas sized by the chart module. The Chart instance is
// registered in the render context so it is destroyed before the area is drawn again.
import { CHARTS } from "../charts/index.js";
import { Chart } from "../vendor.js";
import { el, message } from "../dom.js";

function legendElement(legend) {
  if (!legend) return null;
  return el("div", { class: "chart-legend" },
    legend.title ? el("span", { class: "legend-title", text: legend.title }) : null,
    legend.items.map((item) => el("span", { class: "legend-item" },
      el("span", { class: "legend-swatch", attrs: { "aria-hidden": "true" },
                   style: { background: item.color, width: `${item.size ?? 9}px`, height: `${item.size ?? 9}px` } }),
      item.text)));
}

export function renderChart(block, context) {
  const kind = CHARTS[block.chart];
  if (!kind) return message(`Tipo de gráfico desconhecido: ${block.chart}`, "error");

  const canvas = el("canvas", { attrs: { role: "img", "aria-label": block.ariaLabel } });
  const box = el("div", { class: "chart-box", style: { height: `${kind.height(block.data)}px` } }, canvas);
  const figure = el("figure", { class: "chart" }, legendElement(kind.legend(block.data)), box);

  // Chart.js needs the canvas in the page to measure it: create it once the block is attached.
  context.afterAttach.push(() => context.charts.push(new Chart(canvas, kind.config(block.data))));
  return figure;
}
