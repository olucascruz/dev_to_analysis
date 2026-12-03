// Page state (extraction, options, open tab), kept in the URL so a link reproduces the view:
//   ?data=2026-12-02&equipe-dev=1&aba=usuarios&sem-alto-volume=1

const PARAMS = {
  date: "data",
  devTeam: "equipe-dev",
  tab: "aba",
  noHighVolume: "sem-alto-volume",
};
const FLAGS = new Set(["devTeam", "noHighVolume"]);

const listeners = new Set();
const values = { date: null, devTeam: false, tab: null, noHighVolume: false };

/** Reads the URL, keeping only values that exist in the site index. */
export function initState(index) {
  const url = new URLSearchParams(window.location.search);
  const dates = index.extractions.map((e) => e.date);
  const tabs = index.tabs.map((t) => t.id);
  values.date = dates.includes(url.get(PARAMS.date)) ? url.get(PARAMS.date) : index.latest;
  values.tab = tabs.includes(url.get(PARAMS.tab)) ? url.get(PARAMS.tab) : tabs[0];
  values.devTeam = url.get(PARAMS.devTeam) === "1";
  values.noHighVolume = url.get(PARAMS.noHighVolume) === "1";
}

export function getState() {
  return { ...values };
}

/** Changes some values, updates the URL and tells the listeners which keys changed. */
export function setState(changes) {
  const changed = Object.keys(changes).filter((key) => values[key] !== changes[key]);
  if (!changed.length) return;
  changed.forEach((key) => { values[key] = changes[key]; });
  writeUrl();
  listeners.forEach((listener) => listener(new Set(changed), getState()));
}

/** listener(changedKeys: Set, state) */
export function subscribe(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

function writeUrl() {
  const url = new URLSearchParams();
  Object.entries(PARAMS).forEach(([key, param]) => {
    if (FLAGS.has(key)) {
      if (values[key]) url.set(param, "1");
    } else if (values[key]) {
      url.set(param, values[key]);
    }
  });
  const query = url.toString();
  history.replaceState(null, "", query ? `?${query}` : window.location.pathname);
}
