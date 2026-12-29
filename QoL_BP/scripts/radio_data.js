// The two stations (T34). The audio is NOT in this repository (commercial recordings, public repo): it is in a private music pack he
// keeps, which defines these sound ids. Without that pack the songs are silent. alfaro fm has none yet.
// A song is { id: "<sound name in sound_definitions.json, category music>", seconds: <length> }.
export const STATIONS = [
  { id: "horto", name: "horto fm", songs: [
    { id: "music.qol.raining_blood", seconds: 223 }, { id: "music.qol.blood_and_thunder", seconds: 229 },
    { id: "music.qol.repulsive", seconds: 239 }, { id: "music.qol.through_silver", seconds: 733 },
  ] },
  { id: "alfaro", name: "alfaro fm", songs: [] },
];
// the theme of the whole tower of Babel (Neurosis, "Through Silver in Blood"); a radio wins over it
export const BABEL_THEME = "music.qol.through_silver";
export const BABEL_REACH = 80;
