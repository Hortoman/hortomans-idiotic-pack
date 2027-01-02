// How far off the map looks. The stored number is the place in this list: 1 to 4 mean what they always did, 5 is the far one.
// stride: blocks that one picture point stands for.
export const ZOOMS = Object.freeze([
  Object.freeze({ stride: 1, name: "Close" }),
  Object.freeze({ stride: 2, name: "Near" }),
  Object.freeze({ stride: 3, name: "Middle" }),
  Object.freeze({ stride: 4, name: "Wide" }),
  Object.freeze({ stride: 8, name: "Far" }),
]);
export const zoomLevel = (cfg) => Math.max(1, Math.min(ZOOMS.length, Math.round(Number(cfg?.mapZoom) || 1)));
export const zoomOf = (cfg) => ZOOMS[zoomLevel(cfg) - 1];
export const strideOf = (cfg) => zoomOf(cfg).stride;
export const nextZoom = (cfg) => (zoomLevel(cfg) % ZOOMS.length) + 1;
