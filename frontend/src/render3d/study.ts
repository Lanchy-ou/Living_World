/** RQ-01. Read once, just like QX. No preset or implicit adapter selection. */
const params = new URLSearchParams((globalThis as { location?: Location }).location?.search);
const on = (name: string) => params.has("rq-" + name);

export const study = {
  ground: on("ground"), press: on("press"), scatter: on("scatter"), forest: on("forest"),
  light: on("light"), clay: on("clay"), water: on("water"), air: on("air"),
  focus: on("focus"), grade: on("grade"), smaa: on("smaa"), ao: on("ao"),
  finish: on("finish"), economy: on("economy"),
};
