// A form asked for while the chat or another form is open comes back as UserBusy and is asked for again.
// The newest form of a player wins: an older one still waiting gives up, so menus never pile up behind the chat.
import { system } from "@minecraft/server";

const newest = new Map();
const opening = new Map();
const TRIES = 20, WAIT = 10, DOUBLE_TAP = 20;

export function formForget(id) { newest.delete(id); opening.delete(id); }

/** Shows a form. onResult gets the answer, onError a failure. A form overtaken by a newer one ends without a word: the newer one now owns the screen. */
export function showForm(player, form, onResult, onError) {
  const mine = (newest.get(player.id) ?? 0) + 1;
  newest.set(player.id, mine);
  const ask = (left) => form.show(player).then((res) => {
    if (res.canceled && res.cancelationReason === "UserBusy" && left > 0) {
      system.runTimeout(() => { if (newest.get(player.id) === mine) ask(left - 1); }, WAIT);
      return;
    }
    onResult(res);
  }).catch((e) => { onError?.(e); });
  ask(TRIES);
}

/** The same as a promise, for menus written with await. A form overtaken by a newer one never answers.
 *  `name`: for a menu opened by a tap. A second tap while the first menu is on its way is dropped; asked for again, it would come back when the first one is closed. */
export const askForm = (player, form, name) => new Promise((done, fail) => {
  const was = opening.get(player.id), now = system.currentTick;
  if (name && was?.name === name && now - was.at < DOUBLE_TAP) return;
  const mine = { name, at: now }, end = (f) => (x) => { if (opening.get(player.id) === mine) opening.delete(player.id); f(x); };
  opening.set(player.id, mine);
  showForm(player, form, end(done), end(fail));
});
