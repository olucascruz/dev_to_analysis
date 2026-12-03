// pt-BR display of table cells. The kind of each column comes from the JSON
// (visualization/src/labels.py column_format), so the rules are the same as in the Streamlit panel.

const numberFormats = new Map();

function numberFormat(decimals) {
  if (!numberFormats.has(decimals)) {
    numberFormats.set(decimals, new Intl.NumberFormat("pt-BR", {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    }));
  }
  return numberFormats.get(decimals);
}

const plain = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });

/** Formats a number for a column kind; returns the text to show. */
export function formatNumber(value, kind) {
  if (value === null || value === undefined || Number.isNaN(value)) return "–";
  switch (kind) {
    case "int": return numberFormat(0).format(value);
    case "decimal1": return numberFormat(1).format(value);
    case "decimal2": return numberFormat(2).format(value);
    case "percent1": return `${numberFormat(1).format(value)}%`;
    case "percent2": return `${numberFormat(2).format(value)}%`;
    case "times": return `${numberFormat(1).format(value)}×`;
    case "minutes": return `${numberFormat(0).format(value)} min`;
    default: return plain.format(value);
  }
}

export function isNumericKind(kind, value) {
  return typeof value === "number" && kind !== "text" && kind !== "link";
}
