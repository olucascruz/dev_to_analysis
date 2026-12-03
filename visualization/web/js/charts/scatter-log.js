// Tags: articles with the tag (x, logarithmic) × median reactions (y), labels on a few points.
import { axis, colors, withAlpha } from "./theme.js";

export const height = () => 380;

export const legend = () => null;

export function config(data) {
  const c = colors();
  return {
    type: "scatter",
    data: {
      datasets: [{
        data: data.points.map((point) => ({ x: point.x, y: point.y, tooltip: point.tooltip })),
        pointRadius: data.radius,
        pointHoverRadius: data.radius + 2,
        backgroundColor: withAlpha(c.blue, 0.8),
        borderColor: c.surface,
        borderWidth: 2,
        texts: data.points.map((point) => (point.showLabel ? point.label : null)),
        textStyle: { dx: 4, dxFromRadius: true, color: c.inkSecondary },
      }],
    },
    options: {
      layout: { padding: { top: 12, right: 8 } },
      scales: {
        x: axis(data.x.title, {
          type: "logarithmic",
          min: data.x.min,
          max: data.x.max,
          // Only the round values chosen by the export (2, 3, 5, 10, 20...), as on the Altair chart
          afterBuildTicks: (scale) => {
            scale.ticks = data.x.ticks.filter((value) => value <= data.x.max).map((value) => ({ value }));
          },
          ticks: { callback: (value) => String(value), color: c.inkSecondary, padding: 6 },
        }),
        y: axis(data.y.title, { beginAtZero: true }),
      },
    },
  };
}
