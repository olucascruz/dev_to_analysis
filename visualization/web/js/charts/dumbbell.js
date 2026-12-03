// Top × every post: per category, a gray dot (% of every post) and a blue dot (% of the top)
// joined by a thin line, with the weight in the top ("23,0×") on the right.
import { axis, colors } from "./theme.js";

const ROW_HEIGHT = 30;

export const height = (data) => 50 + ROW_HEIGHT * data.rows.length;

export function legend(data) {
  const c = colors();
  return { items: [{ text: data.series.all, color: c.gray }, { text: data.series.top, color: c.blue }] };
}

export function config(data) {
  const c = colors();
  const categories = data.rows.map((row) => row.category);
  const dot = (key, color) => ({
    type: "scatter",
    data: data.rows.map((row) => ({ x: row[key], y: row.category, tooltip: row.tooltip })),
    pointRadius: 5.5,
    pointHoverRadius: 7,
    backgroundColor: color,
    borderColor: c.surface,
    borderWidth: 1.5,
  });
  return {
    type: "bar",
    data: {
      labels: categories,
      datasets: [
        {
          // the line between the two dots: a floating bar from one share to the other
          data: data.rows.map((row) => [Math.min(row.all, row.top), Math.max(row.all, row.top)]),
          tooltips: data.rows.map((row) => row.tooltip),
          backgroundColor: c.axis,
          barThickness: 2,
          texts: data.rows.map((row) => row.weight),
          // text after the end of the bar: the farther of the two dots
          textStyle: { dx: 12, color: c.inkSecondary },
        },
        dot("all", c.gray),
        dot("top", c.blue),
      ],
    },
    options: {
      indexAxis: "y",
      layout: { padding: { right: 8 } },
      scales: {
        // includeBounds: no tick label at the padded max (it would read "114,7")
        x: axis(data.x.title, { min: 0, max: data.x.max, ticks: { includeBounds: false, color: colors().inkSecondary, padding: 6 } }),
        y: axis("", { type: "category", labels: categories, grid: { display: false }, offset: true }),
      },
    },
  };
}
