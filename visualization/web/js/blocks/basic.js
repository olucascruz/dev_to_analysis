// Simple blocks: section header, text (with bold segments), divider, numbers row, cards, notices.
import { el, externalLink, helpMarker } from "../dom.js";
import { createTable } from "../components/table.js";

export function renderHeader(block) {
  return el("div", { class: "section-header" },
    el("h2", { text: block.title }),
    block.subtitle ? el("p", { class: "caption", text: block.subtitle }) : null);
}

const TEXT_CLASSES = { body: "text-body", caption: "caption", strong: "text-strong", notice: "notice" };

/** segments: [[text, bold], ...] -> <p> with <strong> parts (no HTML parsing). */
export function renderText(block) {
  return el("p", { class: TEXT_CLASSES[block.style] ?? "text-body" },
    block.segments.map(([text, bold]) => (bold ? el("strong", { text }) : text)));
}

export function renderDivider() {
  return el("hr", { class: "divider" });
}

export function renderKpis(block) {
  return el("div", { class: "kpis" }, block.items.map((item) =>
    el("div", { class: "kpi" },
      el("div", { class: "kpi-label" }, item.label, helpMarker(item.help)),
      el("div", { class: "kpi-value", text: item.value }))));
}

export function renderCards(block) {
  return el("div", { class: "cards" }, block.items.map((card) =>
    el("article", { class: "card" },
      el("p", { class: "caption", text: card.label }),
      el("h3", { class: "card-title" }, card.url ? externalLink(card.url, card.title) : card.title),
      el("p", { text: card.author }),
      el("p", { class: "caption card-metric", text: card.metric }))));
}

export function renderTable(block) {
  return createTable(block).element;
}
