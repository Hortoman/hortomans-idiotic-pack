// The tome-style list of the race and arena posts (T34): one button per animal with its picture. "choose" becomes "pick n" (up to four,
// the same animal as often as wanted); tapping a "pick n" takes it off and the later picks move up. Every tap is saved.
import { ActionFormData } from "@minecraft/server-ui";
import { askForm } from "./forms.js";

export const MOST = 4;
/** The buttons in order: for each animal its picks, then one more "choose". */
export function rows(list, picks) {
  return list.flatMap((m) => {
    const mine = picks.map((id, n) => ({ m, n })).filter((r) => picks[r.n] === m.id);
    return mine.length < MOST ? [...mine, { m, n: -1 }] : mine;
  });
}
export function tap(picks, row) {
  if (row.n >= 0) return picks.filter((_, i) => i !== row.n);
  return picks.length < MOST ? [...picks, row.m.id] : picks;
}
export const pickMenu = async (player, title, list, picks, save, note = () => "") => {
  for (;;) {
    const shown = rows(list, picks), f = new ActionFormData().title(title)
      .body(`Picked ${picks.length} of ${MOST}${picks.length ? ": " + picks.map((id, i) => `${i + 1} ${list.find((m) => m.id === id)?.name}${note(i)}`).join(", ") : ""}`)
      .button("§lDone");
    for (const r of shown) f.button(`${r.m.name}\n${r.n < 0 ? "choose" : `§2pick ${r.n + 1}${note(r.n)}`}`, r.m.icon);
    const a = await askForm(player, f);
    if (a.canceled || a.selection === 0) return picks;
    picks = tap(picks, shown[a.selection - 1]); save(picks);
  }
};
