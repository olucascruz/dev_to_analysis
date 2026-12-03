// Entry point: reads the site index, builds the page parts and wires them to the state.
//   header (title, extraction, DEV team option) · overview (numbers, highlights)
//   articles list (on demand) · analysis tabs
import { loadJson } from "./api.js";
import { createArea } from "./blocks/index.js";
import { setupChartTheme } from "./charts/theme.js";
import { message } from "./dom.js";
import { createArticles } from "./sections/articles.js";
import { createPageHeader } from "./sections/page-header.js";
import { createTabs } from "./sections/tabs.js";
import { getState, initState, subscribe } from "./state.js";

async function start() {
  setupChartTheme();
  const index = await loadJson("index.json");
  initState(index);
  document.title = index.title;

  const header = createPageHeader(document.getElementById("page-header"), index);
  const overview = createArea(document.getElementById("overview"));
  const articles = createArticles(document.getElementById("articles"), index.articles.title);
  const tabs = createTabs(document.getElementById("tabs"), index.tabs);

  async function showExtraction() {
    const state = getState();
    const variant = state.devTeam ? index.devTeam.variants.on : index.devTeam.variants.off;
    const folder = `${state.date}/${variant}/`;
    articles.setSource(`${folder}articles.json`);
    tabs.setFolder(folder);
    try {
      const [meta, page] = await Promise.all([loadJson(`${state.date}/meta.json`), loadJson(`${folder}overview.json`)]);
      header.update(meta, variant);
      overview.render(page.blocks);
    } catch (error) {
      overview.show(message(`Não foi possível carregar os dados desta extração (${error.message}).`, "error"));
    }
  }

  subscribe((changed) => {
    if (changed.has("date") || changed.has("devTeam")) showExtraction();
    else if (changed.has("tab") || changed.has("noHighVolume")) tabs.refresh();
  });
  await showExtraction();
}

start().catch((error) => {
  document.getElementById("conteudo").prepend(
    message(`Não foi possível carregar o painel (${error.message}). Tente recarregar a página.`, "error"));
  console.error(error);
});
