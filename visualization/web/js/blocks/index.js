// Renders a page (a list of blocks from the JSON) into a container.
// The JSON says what to show; each block type has one renderer here.
import { el, message } from "../dom.js";
import { renderCards, renderDivider, renderHeader, renderKpis, renderTable, renderText } from "./basic.js";
import { renderChart } from "./chart.js";

const RENDERERS = {
  header: renderHeader,
  text: renderText,
  divider: renderDivider,
  kpis: renderKpis,
  cards: renderCards,
  table: renderTable,
  chart: renderChart,
  row: renderRow,
  stack: renderStack,
};

function renderBlock(block, context) {
  const slot = context.slots[block.type];
  if (slot) return slot(block);
  const renderer = RENDERERS[block.type];
  return renderer ? renderer(block, context) : message(`Bloco desconhecido: ${block.type}`, "error");
}

/** Columns side by side; the ratio [3, 2] becomes "3fr 2fr" (one column on narrow screens, via CSS). */
function renderRow(block, context) {
  return el("div", { class: "row", style: { "--cols": block.ratio.map((part) => `${part}fr`).join(" ") } },
    block.items.map((item) => renderBlock(item, context)));
}

function renderStack(block, context) {
  return el("div", { class: "stack" }, block.items.map((item) => renderBlock(item, context)));
}

/**
 * A drawing area that can be re-rendered: destroys the previous charts before drawing again.
 * slots: block type -> function(block) returning an element (e.g. the "variant-toggle" switch).
 */
export function createArea(container) {
  let charts = [];
  return {
    render(blocks, slots = {}) {
      charts.forEach((chart) => chart.destroy());
      const context = { charts: [], afterAttach: [], slots };
      container.replaceChildren(el("div", { class: "blocks" }, blocks.map((block) => renderBlock(block, context))));
      context.afterAttach.forEach((create) => create());
      charts = context.charts;
    },
    show(element) {
      charts.forEach((chart) => chart.destroy());
      charts = [];
      container.replaceChildren(element);
    },
  };
}
