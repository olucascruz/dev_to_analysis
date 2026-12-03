// Draws short texts next to marks: point labels, values on bars, weights on dumbbells.
// A dataset opts in with `texts` (one string or null per mark) and `textStyle`:
//   { dx, dy, align: "left" | "center", color, dxFromRadius: true }  (dx added to the point radius)

export const textPlugin = {
  id: "markTexts",
  afterDatasetsDraw(chart) {
    const { ctx } = chart;
    chart.data.datasets.forEach((dataset, datasetIndex) => {
      if (!dataset.texts) return;
      const meta = chart.getDatasetMeta(datasetIndex);
      if (meta.hidden) return;
      const style = dataset.textStyle ?? {};
      ctx.save();
      ctx.font = `${style.weight ?? 400} ${style.size ?? 11}px ${chart.options.font?.family ?? "sans-serif"}`;
      ctx.fillStyle = style.color ?? "#666666";
      ctx.textAlign = style.align ?? "left";
      ctx.textBaseline = "middle";
      meta.data.forEach((element, index) => {
        const text = dataset.texts[index];
        if (!text) return;
        const radius = style.dxFromRadius ? (element.options?.radius ?? 0) : 0;
        const offset = (style.dx ?? 0) + radius;
        let x = element.x + offset;
        let y = element.y + (style.dy ?? 0);
        ctx.textAlign = style.align ?? "left";
        // a left-aligned text that would leave the canvas goes above the mark, centered and kept inside
        const width = ctx.measureText(text).width;
        if (ctx.textAlign === "left" && x + width > chart.width) {
          x = Math.min(Math.max(element.x, width / 2 + 2), chart.width - width / 2 - 2);
          y = element.y - offset - 4;
          ctx.textAlign = "center";
        }
        ctx.fillText(text, x, y);
      });
      ctx.restore();
    });
  },
};
