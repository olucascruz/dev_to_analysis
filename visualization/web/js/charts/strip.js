// Organization × independent: one dot per article (jitter fixed by the export) and the median
// of each group as a dark vertical tick. Rows are y = 0, 1, ... with the group names as labels.
import { axis, colors, withAlpha } from "./theme.js";

export const height = (data) => 70 + 60 * data.groups.length;

export function legend(data) {
  const c = colors();
  return { items: data.groups.map((group) => ({ text: group.name, color: c[groupColor(group)] })) };
}

function groupColor(group) {
  return group.color === "org" ? "blue" : "orange";
}

export function config(data) {
  const c = colors();
  const names = data.groups.map((group) => group.name);
  const dots = data.groups.map((group, row) => ({
    data: group.points.map((point) => ({ x: point.x, y: row + point.jitter, tooltip: point.tooltip })),
    pointRadius: 4.5,
    pointHoverRadius: 6,
    backgroundColor: withAlpha(c[groupColor(group)], 0.6),
    borderColor: c.surface,
    borderWidth: 1.5,
  }));
  const medians = {
    data: data.groups.map((group, row) => ({ x: group.median.x, y: row, tooltip: group.median.tooltip })),
    pointStyle: "line",
    rotation: 90,
    pointRadius: 17,
    pointHoverRadius: 17,
    borderColor: c.ink,
    borderWidth: 2,
  };
  return {
    type: "scatter",
    data: { datasets: [...dots, medians] },
    options: {
      scales: {
        x: axis(data.x.title, { beginAtZero: true, ticks: { maxTicksLimit: 10, color: c.inkSecondary, padding: 6 } }),
        y: axis("", {
          min: -0.6,
          max: names.length - 0.4,
          reverse: true,
          grid: { display: false },
          afterBuildTicks: (scale) => { scale.ticks = names.map((_, value) => ({ value })); },
          ticks: { callback: (value) => names[value] ?? "", color: c.inkSecondary, padding: 6 },
        }),
      },
    },
  };
}
