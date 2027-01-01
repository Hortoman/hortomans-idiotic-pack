// The pedestal before each room of the museum and of the two houses beside it (zoo_land.js, zoo_bugs.js, zoo_gods.js): one tap on it, button or plaque, opens the page of that animal in the Creaturepedia (tome.js).
// The page carries what the button did before: See It Move plays the moves of the room's star (seeMove in zoo.js), Tame One brings a tame one to the museum's centre. An animal without a page gets a small plaque with the same two.
// And the other way round: from a page to the room of its animal, for everybody inside the zoo and for a creative player anywhere.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { ZOO_ID, plan, roomAt, seeMove, tameAt, zooEnter, isEntering } from "./zoo.js";
import { alias, inMuseum, openPage, pageOf, useRooms } from "./tome.js";
import { plain } from "./zoo_catalog.js";
import { roomOf } from "./zoo_guide.js";
import { openGuide, visit } from "./zoo_mural.js";
import { showForm } from "./forms.js";
import { warnOnce } from "./util.js";

const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const creative = (p) => { try { return String(p.getGameMode()).toLowerCase() === "creative"; } catch { return false; } };
/** What a tap on the pedestal of a room opens. */
export function openPedestal(p, e) {
  const star = e.members[0], a = pageOf(star.alive ?? star.id), rows = [
    ["See It Move", () => { if (!seeMove(p.dimension, e)) say(p, `§7${plain(e.title)}: it is moving already, or not awake yet.`); }],
    e.house === "gods" ? ["Zoo Map", () => openGuide(p)] : ["Tame One", () => tameAt(p, p.dimension, e.button)],                 // gods and monsters are figures, and stay figures; the page has two places to fill
  ];
  if (a) return openPage(p, a, { rows, onBack: () => {} }).catch((err) => warnOnce("pedestal-page", err));
  const f = new ActionFormData().title(plain(e.title)).body("§7No page in the Creaturepedia yet.");
  for (const [label] of rows) f.button(label);
  showForm(p, f.button("Back"), (r) => { if (!r.canceled) rows[r.selection]?.[1](); }, (err) => warnOnce("pedestal-form", err));
}
/** To a room, from wherever they are: outside the zoo they go in first, the usual way, and their way back is kept. */
export function goRoom(p, room) {
  if (inMuseum(p)) return visit(p, room);
  if (!zooEnter(p, "hall")) return;
  const wait = () => system.runTimeout(() => {
    if (!p.isValid) return;
    if (isEntering(p.id)) return wait();
    if (inMuseum(p)) visit(p, room);                                               // else the zoo could not be opened, and zooEnter has said why
  }, 20);
  wait();
}
const OUT = { 2: [0, -1], 3: [0, 1], 4: [-1, 0], 5: [1, 0] };
/** The plaque and the block it hangs on. */
const isPost = (e, l) => { const [x, z] = OUT[e.face]; return (l.y === e.sign.y && l.x === e.sign.x && l.z === e.sign.z) || ((l.y === e.sign.y || (l.y === e.button.y && !e.button.top)) && l.x === e.sign.x - x && l.z === e.sign.z - z); };
export function initPedestal() {
  useRooms({ of: (p, a) => (inMuseum(p) || creative(p) ? roomOf((id) => alias(id) === a.id) : undefined), go: goRoom });
  world.afterEvents.buttonPush.subscribe((ev) => {
    try {
      const p = ev.source, e = ev.dimension.id === ZOO_ID && p?.typeId === "minecraft:player" && roomAt(ev.block.location);
      if (e) openPedestal(p, e);
    } catch (err) { warnOnce("pedestal-button", err); }
  });
  world.beforeEvents.playerInteractWithBlock.subscribe((ev) => {
    try {
      if (ev.player.dimension.id !== ZOO_ID) return;
      const e = plan().rooms.find((x) => isPost(x, ev.block.location));
      if (!e) return;
      ev.cancel = true;
      if (ev.isFirstEvent === false) return;
      const p = ev.player; system.run(() => openPedestal(p, e));
    } catch (err) { warnOnce("pedestal-tap", err); }
  });
}
