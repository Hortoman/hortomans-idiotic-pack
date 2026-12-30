// A form asked for while the chat or another form is open comes back as UserBusy and is asked for again.
// The newest form of a player wins: an older one still waiting gives up, so menus never pile up behind the chat.
import { system } from "@minecraft/server";

const newest = new Map();
const TRIES = 20, WAIT = 10;

export function formForget(id) { newest.delete(id); }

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

/** The same as a promise, for menus written with await. A form overtaken by a newer one never answers. */
export const askForm = (player, form) => new Promise((done, fail) => showForm(player, form, done, fail));
