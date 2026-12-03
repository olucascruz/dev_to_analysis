// "Explorar todos os artigos": loaded only when opened. The browser searches, filters and sorts
// the rows already prepared by the export (articles.json); nothing is computed here.
import { loadJson } from "../api.js";
import { el, message } from "../dom.js";
import { createTable } from "../components/table.js";

const pt = (a, b) => a.localeCompare(b, "pt-BR");

function tagPicker(tags, onChange) {
  const summary = el("summary", { class: "select", text: "Todas" });
  const boxes = tags.map((tag) => el("input", { attrs: { type: "checkbox", value: tag }, on: { change } }));
  function change() {
    const selected = boxes.filter((box) => box.checked).map((box) => box.value);
    summary.textContent = selected.length ? selected.join(", ") : "Todas";
    onChange(selected);
  }
  return el("details", { class: "dropdown" }, summary,
    el("div", { class: "dropdown-panel", attrs: { role: "group", "aria-label": "Tags" } },
      boxes.map((box, i) => el("label", {}, box, tags[i]))));
}

function render(body, page) {
  const { columns, rows } = page.table;
  const col = Object.fromEntries(columns.map((column, index) => [column.key, index]));
  const filter = { search: "", tags: [], publisher: "Todos", sort: page.filters.sort[0].key };

  const table = createTable(page.table, { sortable: false }); // order comes from "Ordenar por"
  const count = el("p", { class: "caption", attrs: { "aria-live": "polite" } });

  function apply() {
    const search = filter.search.trim().toLocaleLowerCase("pt-BR");
    const view = rows
      .filter((row) => !search || row[col.title].toLocaleLowerCase("pt-BR").includes(search))
      .filter((row) => filter.tags.every((tag) => row[col.tags].includes(tag)))
      .filter((row) => {
        if (filter.publisher === "Todos") return true;
        if (filter.publisher === page.filters.independent) return row[col.group] === page.filters.independent;
        return row[col.organization_name] === filter.publisher;
      })
      .sort((a, b) => (b[col[filter.sort]] ?? -Infinity) - (a[col[filter.sort]] ?? -Infinity));
    count.textContent = `${view.length} de ${rows.length} artigos`;
    table.setRows(view);
  }

  const field = (label, control) => el("label", { class: "field" }, label, control);
  const select = (options, key) => el("select", {
    class: "select",
    on: { change: (event) => { filter[key] = event.target.value; apply(); } },
  }, options.map(([value, text]) => el("option", { text, attrs: { value } })));

  body.replaceChildren(
    el("div", { class: "filters" },
      field("Buscar no título", el("input", {
        class: "input",
        attrs: { type: "search", placeholder: "ex.: agents, python, career" },
        on: { input: (event) => { filter.search = event.target.value; apply(); } },
      })),
      el("div", { class: "field" }, "Tags",
        tagPicker([...page.filters.tags].sort(pt), (tags) => { filter.tags = tags; apply(); })),
      field("Publicado por", select(page.filters.publishers.map((name) => [name, name]), "publisher")),
      field("Ordenar por", select(page.filters.sort.map((option) => [option.key, option.label]), "sort"))),
    count,
    table.element,
  );
  apply();
}

/** The expander; load(variantPath) is called when the variant changes or on first open. */
export function createArticles(details, title) {
  const summary = details.querySelector("summary");
  const body = details.querySelector(".expander-body");
  summary.textContent = title;
  let path = null;
  let rendered = null;

  async function draw() {
    if (!details.open || rendered === path) return;
    rendered = path;
    body.replaceChildren(el("p", { class: "loading", text: "Carregando artigos…" }));
    try {
      render(body, await loadJson(path));
    } catch (error) {
      rendered = null;
      body.replaceChildren(message(`Não foi possível carregar a lista de artigos (${error.message}).`, "error"));
    }
  }

  details.addEventListener("toggle", draw);
  return {
    setSource(newPath) {
      path = newPath;
      draw();
    },
  };
}
