// Volume × engagement (organizations, users): articles in the top (x) × median reactions (y);
// bubble area = total reactions. Labels only on the points the export marked (showLabel).
import { axis, colors, withAlpha } from "./theme.js";

export const height = () => 380;

export function legend(data) {
  return {
    title: data.size.title,
    items: data.size.legend.map((item) => ({ text: item.text, color: colors().blue, size: item.r * 2 })),
  };
}

export function config(data) {
  const c = colors();
  const points = data.points.map((point) => ({ x: point.x, y: point.y, r: point.r, tooltip: point.tooltip }));
  return {
    type: "bubble",
    data: {
      datasets: [{
        data: points,
        backgroundColor: withAlpha(c.blue, 0.75),
        borderColor: c.surface,
        borderWidth: 2,
        hoverBorderColor: c.ink,
        texts: data.points.map((point) => (point.showLabel ? point.label : null)),
        textStyle: { dx: 4, dxFromRadius: true, color: c.inkSecondary },
      }],
    },
    options: {
      layout: { padding: { top: 18, right: 8 } },
      scales: {
        x: axis(data.x.title, { min: data.x.min, max: data.x.max, ticks: { stepSize: data.x.step, color: c.inkSecondary, padding: 6 } }),
        y: axis(data.y.title, { beginAtZero: true }),
      },
    },
  };
}
