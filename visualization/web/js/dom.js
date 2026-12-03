// Small DOM helpers. Text from the data always goes in as text (textContent), never as HTML.

/**
 * el("a", { class: "x", text: "label", attrs: { href }, on: { click }, style: { ... } }, ...children)
 * Children can be elements, strings or null/false (skipped).
 */
export function el(tag, options = {}, ...children) {
  const node = document.createElement(tag);
  const { class: className, text, attrs, on, style, dataset } = options;
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = text;
  if (attrs) {
    Object.entries(attrs).forEach(([name, value]) => {
      if (value === false || value === null || value === undefined) return;
      node.setAttribute(name, value === true ? "" : String(value));
    });
  }
  if (style) {
    Object.entries(style).forEach(([property, value]) => {
      // custom properties (--name) only work through setProperty
      if (property.startsWith("--")) node.style.setProperty(property, value);
      else node.style[property] = value;
    });
  }
  if (dataset) Object.assign(node.dataset, dataset);
  if (on) Object.entries(on).forEach(([event, handler]) => node.addEventListener(event, handler));
  children.flat().forEach((child) => {
    if (child === null || child === undefined || child === false) return;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  });
  return node;
}

/** An external link that does not give the new page access to this one. */
export function externalLink(href, text, className) {
  return el("a", { class: className, text, attrs: { href, target: "_blank", rel: "noopener noreferrer" } });
}

/** "?" marker with a native tooltip, readable by screen readers. */
export function helpMarker(help) {
  if (!help) return null;
  return el("span", { class: "help", text: "?", attrs: { title: help, "aria-label": help, role: "img" } });
}

export function message(text, kind = "notice") {
  return el("p", { class: kind, text, attrs: { role: kind === "error" ? "alert" : null } });
}
