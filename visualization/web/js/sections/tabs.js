// Analysis tabs (WAI-ARIA tabs pattern: arrow keys, Home/End). A tab's JSON is fetched only when
// the tab is opened, and drawn again only when the extraction or an option changes.
import { loadJson } from "../api.js";
import { el, message } from "../dom.js";
import { createArea } from "../blocks/index.js";
import { createToggle } from "../components/toggle.js";
import { getState, setState } from "../state.js";

export function createTabs(container, tabs) {
  let folder = null; // "<date>/<variant>/"
  const drawn = new Map(); // tab id -> file drawn

  const buttons = tabs.map((tab) => el("button", {
    class: "tab",
    text: tab.label,
    attrs: { type: "button", role: "tab", id: `tab-${tab.id}`, "aria-controls": `panel-${tab.id}` },
    on: { click: () => setState({ tab: tab.id }), keydown: (event) => onKey(event, tab.id) },
  }));
  const panels = tabs.map((tab) => el("div", {
    attrs: { role: "tabpanel", id: `panel-${tab.id}`, "aria-labelledby": `tab-${tab.id}`, tabindex: 0 },
  }));
  const areas = panels.map((panel) => createArea(panel));

  container.replaceChildren(el("div", { class: "tablist", attrs: { role: "tablist" } }, buttons), ...panels);

  function onKey(event, id) {
    const current = tabs.findIndex((tab) => tab.id === id);
    const moves = { ArrowRight: current + 1, ArrowLeft: current - 1, Home: 0, End: tabs.length - 1 };
    if (!(event.key in moves)) return;
    event.preventDefault();
    const next = (moves[event.key] + tabs.length) % tabs.length;
    setState({ tab: tabs[next].id });
    buttons[next].focus();
  }

  /** The file of a tab for the current options (the "Top × todos" switch picks another file). */
  function fileOf(tab, state) {
    return tab.toggle && state.noHighVolume ? tab.toggle.file : tab.file;
  }

  async function drawActive() {
    const state = getState();
    const index = tabs.findIndex((tab) => tab.id === state.tab);
    buttons.forEach((button, i) => {
      button.setAttribute("aria-selected", String(i === index));
      button.tabIndex = i === index ? 0 : -1;
      panels[i].hidden = i !== index;
    });
    const tab = tabs[index];
    const path = folder + fileOf(tab, state);
    if (!folder || drawn.get(tab.id) === path) return;
    drawn.set(tab.id, path);

    const area = areas[index];
    area.show(el("p", { class: "loading", text: "Carregando…" }));
    try {
      const page = await loadJson(path);
      if (drawn.get(tab.id) !== path) return; // the user moved on while loading
      const slots = tab.toggle ? {
        "variant-toggle": () => createToggle({
          label: tab.toggle.label,
          help: tab.toggle.help,
          checked: state.noHighVolume,
          onChange: (checked) => setState({ noHighVolume: checked }),
        }),
      } : {};
      area.render(page.blocks, slots);
    } catch (error) {
      drawn.delete(tab.id);
      area.show(message(`Não foi possível carregar esta aba (${error.message}).`, "error"));
    }
  }

  return {
    /** New extraction/variant: every tab is stale; draw the open one. */
    setFolder(newFolder) {
      folder = newFolder;
      drawActive();
    },
    refresh: drawActive,
  };
}
