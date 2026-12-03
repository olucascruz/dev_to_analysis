// Page header: title, caption of the extraction, extraction selector and the DEV team option.
import { el } from "../dom.js";
import { createToggle } from "../components/toggle.js";
import { getState, setState } from "../state.js";

export function createPageHeader(container, index) {
  const caption = el("p", { class: "caption" });
  const state = getState();

  const select = el("select", {
    class: "select",
    attrs: { id: "extraction" },
    on: { change: (event) => setState({ date: event.target.value }) },
  }, index.extractions.map((entry) =>
    el("option", { text: entry.label, attrs: { value: entry.date, selected: entry.date === state.date } })));

  const toggle = createToggle({
    label: index.devTeam.label,
    help: index.devTeam.help,
    checked: state.devTeam,
    onChange: (checked) => setState({ devTeam: checked }),
  });

  container.replaceChildren(
    el("div", {}, el("h1", { text: index.title }), caption),
    el("div", { class: "controls" },
      el("label", { class: "field", attrs: { for: "extraction" } }, "Extração"), select, toggle),
  );
  container.removeAttribute("aria-busy");

  return {
    /** meta: <date>/meta.json; the caption differs with and without the DEV team. */
    update(meta, variant) {
      caption.textContent = meta.caption[variant];
    },
  };
}
