// On/off switch: a native checkbox with role="switch" (keyboard and screen readers for free).
import { el, helpMarker } from "../dom.js";

export function createToggle({ label, help, checked = false, onChange }) {
  const input = el("input", {
    attrs: { type: "checkbox", role: "switch", checked },
    on: { change: (event) => onChange(event.target.checked) },
  });
  input.checked = checked;
  return el("label", { class: "switch" }, input, el("span", { text: label }), helpMarker(help));
}
