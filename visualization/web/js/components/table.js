// Table from {columns, rows}: columns carry label, kind (labels.column_format), width, help and,
// for progress bars, max. Sorting by clicking a header; setRows() lets the articles list filter.
import { el, externalLink, helpMarker } from "../dom.js";
import { formatNumber, isNumericKind } from "../format.js";

function cell(column, value) {
  if (column.kind === "link") {
    return el("td", { class: "col-small" }, value ? externalLink(value, "abrir ↗") : "–");
  }
  if (column.kind === "progress") {
    const share = column.max ? Math.max(0, Math.min(1, value / column.max)) : 0;
    return el("td", {},
      el("div", { class: "progress" },
        el("div", { class: "progress-track", attrs: { "aria-hidden": "true" } },
          el("div", { class: "progress-bar", style: { width: `${share * 100}%` } })),
        el("span", { class: "progress-value", text: formatNumber(value, "int") })));
  }
  if (isNumericKind(column.kind, value)) {
    return el("td", { class: "num", text: formatNumber(value, column.kind) });
  }
  const width = column.width ? `col-${column.width}` : "";
  return el("td", { class: width, text: value ?? "–" });
}

function compare(a, b) {
  if (a === b) return 0;
  if (a === null || a === undefined) return 1; // empty values last
  if (b === null || b === undefined) return -1;
  return typeof a === "number" && typeof b === "number" ? a - b : String(a).localeCompare(String(b), "pt-BR");
}

/**
 * createTable(spec) -> { element, setRows(rows) }
 * spec: { columns, rows, maxHeight }; hidden columns stay in the rows (for filters) but are not shown.
 */
export function createTable(spec, { sortable = true } = {}) {
  const visible = spec.columns.map((column, index) => ({ ...column, index })).filter((column) => !column.hidden);
  let rows = spec.rows;
  let sort = null; // { index, dir }

  const tbody = el("tbody");
  const headers = visible.map((column) => {
    // long labels ("Mediana de comentários") get a minimum width, so they wrap in two lines at most
    const labelClass = column.label.length > 10 ? "th-label th-long" : "th-label";
    const label = sortable
      ? el("button", { class: `sort-button ${labelClass}`, text: column.label, attrs: { type: "button" },
                       on: { click: () => sortBy(column.index) } })
      : el("span", { class: labelClass, text: column.label });
    const numeric = isNumericKind(column.kind, spec.rows[0]?.[column.index]);
    // label and "?" side by side: the marker never drops to a line of its own
    return el("th", { attrs: { scope: "col", title: column.help }, class: numeric ? "num" : "" },
      el("span", { class: "th-head" }, label, helpMarker(column.help)));
  });

  function sortBy(index) {
    const dir = sort?.index === index && sort.dir === "desc" ? "asc" : "desc";
    sort = { index, dir };
    headers.forEach((th, i) => {
      const button = th.querySelector("button");
      if (button) button.dataset.dir = visible[i].index === index ? dir : "";
      th.setAttribute("aria-sort", visible[i].index === index ? (dir === "desc" ? "descending" : "ascending") : "none");
    });
    paint();
  }

  function paint() {
    let view = rows;
    if (sort) {
      view = [...rows].sort((a, b) => compare(a[sort.index], b[sort.index]) * (sort.dir === "desc" ? -1 : 1));
    }
    tbody.replaceChildren(...view.map((row) => el("tr", {}, visible.map((column) => cell(column, row[column.index])))));
  }

  const wrap = el("div", { class: "table-wrap", style: spec.maxHeight ? { maxHeight: `${spec.maxHeight}px` } : {} },
    el("table", { class: "table" }, el("thead", {}, el("tr", {}, headers)), tbody));
  paint();

  return {
    element: wrap,
    setRows(newRows) {
      rows = newRows;
      paint();
      wrap.scrollTop = 0; // a new filter starts from the first row
    },
  };
}
