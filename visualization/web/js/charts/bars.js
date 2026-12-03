// Reading time: one blue bar per range, the value written on top.
import { axis, colors } from "./theme.js";

export const height = () => 300;

export const legend = () => null;

export function config(data) {
  const c = colors();
  return {
    type: "bar",
    data: {
      labels: data.bars.map((bar) => bar.label),
      datasets: [{
        data: data.bars.map((bar) => bar.value),
        tooltips: data.bars.map((bar) => bar.tooltip),
        backgroundColor: c.blue,
        borderRadius: { topLeft: 4, topRight: 4 },
        borderSkipped: "bottom",
        maxBarThickness: 48,
        texts: data.bars.map((bar) => bar.text),
        textStyle: { dy: -10, align: "center", color: c.ink },
      }],
    },
    options: {
      layout: { padding: { top: 22 } },
      scales: {
        x: axis(data.x.title, { grid: { display: false } }),
        y: axis(data.y.title, { beginAtZero: true, ticks: { maxTicksLimit: 6, color: c.inkSecondary, padding: 6 } }),
      },
    },
  };
}
