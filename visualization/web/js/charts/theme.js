// Chart.js defaults for the whole site, from the CSS tokens (css/tokens.css): recessive grid and
// axes, system font, tooltips that show the lines prepared by the Python export.
import { Chart, registerables } from "../vendor.js";
import { textPlugin } from "./text-plugin.js";

let ready = false;
let palette = null;

/** The colors of css/tokens.css, read once. */
export function colors() {
  if (!palette) {
    const css = getComputedStyle(document.documentElement);
    const read = (name) => css.getPropertyValue(name).trim();
    palette = {
      blue: read("--color-blue"),
      orange: read("--color-orange"),
      gray: read("--color-gray"),
      ink: read("--ink"),
      inkSecondary: read("--ink-secondary"),
      grid: read("--grid"),
      axis: read("--axis"),
      surface: read("--surface"),
      font: read("--font"),
    };
  }
  return palette;
}

/** Color with alpha, from a #rrggbb token. */
export function withAlpha(hex, alpha) {
  const value = parseInt(hex.slice(1), 16);
  return `rgba(${(value >> 16) & 255}, ${(value >> 8) & 255}, ${value & 255}, ${alpha})`;
}

/** Tooltip lines: dataset.tooltips[i] or point.tooltip, as [[label, value], ...]. */
function tooltipLines(item) {
  const lines = item.dataset.tooltips?.[item.dataIndex] ?? item.raw?.tooltip;
  return lines ? lines.map(([label, value]) => `${label}: ${value}`) : undefined;
}

export function setupChartTheme() {
  if (ready) return;
  ready = true;
  Chart.register(...registerables, textPlugin);
  const c = colors();
  const defaults = Chart.defaults;
  defaults.font.family = c.font;
  defaults.font.size = 12;
  defaults.color = c.inkSecondary;
  defaults.borderColor = c.grid;
  defaults.animation = false; // static data: draw at once (also respects reduced motion)
  defaults.maintainAspectRatio = false;
  defaults.responsive = true;
  defaults.plugins.legend.display = false; // legends are HTML, above the chart
  Object.assign(defaults.plugins.tooltip, {
    backgroundColor: c.surface,
    titleColor: c.ink,
    bodyColor: c.ink,
    borderColor: c.axis,
    borderWidth: 1,
    padding: 10,
    displayColors: false,
  });
  defaults.plugins.tooltip.callbacks.title = () => "";
  defaults.plugins.tooltip.callbacks.label = tooltipLines;
}

/** Common axis options: hairline grid, axis line in the axis color, title in secondary ink. */
export function axis(title, extra = {}) {
  const c = colors();
  return {
    title: { display: Boolean(title), text: title, color: c.inkSecondary },
    grid: { color: c.grid, drawTicks: false },
    border: { color: c.axis },
    ticks: { color: c.inkSecondary, padding: 6 },
    ...extra,
  };
}
