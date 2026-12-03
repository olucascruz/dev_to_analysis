// Chart registry: the "chart" field of a block -> its module. Each module exports
// height(data), legend(data) (or null) and config(data) (a Chart.js configuration).
import * as bars from "./bars.js";
import * as bubble from "./bubble.js";
import * as dumbbell from "./dumbbell.js";
import * as scatterLog from "./scatter-log.js";
import * as strip from "./strip.js";

export const CHARTS = {
  bars,
  bubble,
  dumbbell,
  "scatter-log": scatterLog,
  strip,
};
