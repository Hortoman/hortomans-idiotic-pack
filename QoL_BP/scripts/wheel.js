// Reusable wheel: a title bar on top that says where you are, six places round, a grid of four in the middle and the hub in the very middle
// (one step out: Back, or Close in the first wheel). server_form.json draws it under the §q§w title; QoL_BP/make_wheel.py writes that part.
// Used for both Quick HUD Wheel and Tamed Animal / Mount Command Wheel.
// Zero world.* access at import time so load_test.mjs passes.
import { system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { showForm } from "./forms.js";
import { warnOnce } from "./util.js";

const RING = 6;
export const MAX_SLOTS = 10;
// server_form.json builds these texts with string subtraction, and a result that started with a digit ("2.5D") drew blank on Android.
const notNumeric = (t) => (/^\d/.test(t) ? `§f${t}` : t);
// Where the entries without a place of their own go, by how many they are: always the same on the left as on the right.
const EVEN = [[], [0], [5, 1], [0, 2, 4], [5, 1, 4, 2], [0, 1, 2, 4, 5], [0, 1, 2, 3, 4, 5]];

// Slots are positions clockwise from the top: 0=N 1=NE 2=SE 3=S 4=SW 5=NW, then the grid, row by row: 6 7 / 8 9, lit while the text says §aON,
// matching the §w0..§w9 filters in server_form.json. The hub is §wh.
function placeSlots(title, slots) {
  const placed = new Array(MAX_SLOTS).fill(undefined);
  const floating = [];
  const problems = [];
  for (const s of slots) {
    if (!s) continue;
    if (s.slot === undefined) { floating.push(s); continue; }
    if (Number.isInteger(s.slot) && s.slot >= 0 && s.slot < MAX_SLOTS && !placed[s.slot]) { placed[s.slot] = s; continue; }
    problems.push(`${s.label} cannot use slot ${s.slot}`);
    floating.push(s);
  }
  const alone = !placed.slice(0, RING).some(Boolean);
  floating.forEach((s, i) => {
    const even = alone ? EVEN[floating.length]?.[i] : undefined;
    const free = even ?? placed.findIndex((x, k) => !x && k < RING);
    if (free < 0) problems.push(`no room for ${s.label}`);
    else placed[free] = s;
  });
  if (problems.length) warnOnce(`wheel-slots:${title}`, problems.join("; ").replace(/§./g, "").replace(/\n/g, " "));
  return placed.map((s, slot) => (s ? { ...s, slot } : undefined)).filter(Boolean);
}

export function openRadialWheel(player, { title, path = [], center = "", slots = [], onOpen, onClose, onBack, onStay }) {
  const hasBack = typeof onBack === "function";
  const hub = hasBack ? { slot: "h", label: "Back", icon: "textures/ui/menu/hub_back", isBack: true } : { slot: "h", label: "Close", icon: "textures/ui/menu/hub_close" };
  const rendered = [...placeSlots(title, slots), hub];
  const form = new ActionFormData().title(`§q§w§r${path.map((t) => `§7${t} > `).join("")}${path.length ? "§f" : ""}${notNumeric(String(title ?? "Quick Wheel").slice(0, 22))}`);
  if (center && typeof form.body === "function") form.body(center);
  for (const s of rendered) {
    const label = `§w${s.slot}§r${notNumeric(String(s.label ?? ""))}`;
    if (s.icon) form.button(label, s.icon);
    else form.button(label);
  }
  onOpen?.();
  showForm(player, form, (res) => {
    if (res.canceled) { onClose?.(); return; }
    const pick = rendered[res.selection];
    if (pick?.isBack && typeof onBack === "function") {
      system.runTimeout(() => onBack(), 1);
      return;
    }
    if (pick && typeof pick.run === "function") {
      let r;
      try { r = pick.run(player, onStay); } catch (e) { warnOnce("wheel-run", e); }
      if (r === "async") return;
      if (r === "stay" && typeof onStay === "function") {
        system.runTimeout(() => onStay(), 1);
        return;
      }
      if (r === "back" && typeof onBack === "function") {
        system.runTimeout(() => onBack(), 1);
        return;
      }
    }
    onClose?.();
  }, (e) => {
    onClose?.();
    warnOnce("wheel-ui", e);
  });
}

// Nested radial wheel stack: any slot may define subWheel(player) => { title, center, slots }.
// run(player, again): again shows the same wheel once more, for a page that comes back to it.
// The way back is the hub's work: a wheel never lists it, and has ten places for things to do.
export function openWheelStack(player, rootSpec, { onOpen, onClose } = {}) {
  const showSpec = (specFn, parents) => {   // parents: [{ specFn, title }], the way back and the path in the title bar
    let spec;
    try { spec = typeof specFn === "function" ? specFn(player) : specFn; } catch (e) { warnOnce("wheel-spec", e); }
    if (!spec) { onClose?.(); return; }
    const slots = (spec.slots ?? []).map((s) => {
      if (typeof s?.subWheel !== "function") return s;
      return {
        ...s,
        run: () => {
          system.runTimeout(() => showSpec(s.subWheel, [...parents, { specFn, title: spec.title }]), 1);
          return "async";
        },
      };
    });
    const onBack = parents.length
      ? () => showSpec(parents[parents.length - 1].specFn, parents.slice(0, -1))
      : undefined;
    openRadialWheel(player, {
      title: spec.title,
      path: parents.map((x) => x.title),
      center: spec.center ?? "",
      slots,
      onOpen: parents.length === 0 ? onOpen : undefined,
      onClose,
      onBack,
      onStay: () => showSpec(specFn, parents),
    });
  };
  showSpec(rootSpec, []);
}

function hpSummary(mount) {
  try {
    const h = mount.getComponent("minecraft:health");
    if (!h) return "";
    return `${Math.ceil(h.currentValue)}/${Math.ceil(h.effectiveMax)} HP`;
  } catch { return ""; }
}

function stageLabel(mount) {
  try {
    const st = mount.getProperty("qol:stage");
    if (st === undefined) return "";
    return st < 2 ? "Young" : "Adult";
  } catch { return ""; }
}

const say = (p, t) => { try { p.sendMessage(t); } catch {} };

export function openMountWheel(player, mount, { MOUNTS, spotFor, setWaypoint, onOpen, onClose, onBack, path }) {
  const def = MOUNTS?.[mount?.typeId];
  if (!def || !mount) { onClose?.(); return; }
  let waiting = false;
  try { waiting = !!mount.getProperty("qol:waiting"); } catch {}
  const hp = hpSummary(mount);
  const stg = stageLabel(mount);
  const rawName = (() => {
    try { return (mount.hasTag("qol_bar") ? mount.getDynamicProperty("qol:orig") : mount.nameTag) || def.name; }
    catch { return def.name; }
  })();
  const center = [
    waiting ? "§eWaiting" : "§aFollowing",
    [hp, stg].filter(Boolean).map((x) => `§7${x}`).join(" · "),
  ].filter(Boolean).join(" §7· ");

  const icon = (name) => `textures/ui/menu/${name}`;
  // The four orders are the grid, so they never move; the ability, when the animal has one, stands alone on top.
  const slots = [
    {
      slot: 6,
      label: waiting ? "Waiting\n§7Tap: follow" : "Following\n§7Tap: stay",
      icon: icon(waiting ? "toggle_off" : "toggle_on"),
      run: (p) => {
        try {
          mount.setProperty("qol:waiting", !waiting);
          mount.triggerEvent(waiting ? "qol:follow" : "qol:wait");
          say(p, waiting ? `§a${rawName} follows you.` : `§7${rawName} waits here.`);
        } catch (e) { warnOnce("mount-wheel-wait", e); }
      },
    },
    {
      slot: 7,
      label: "Call\n§7To you",
      icon: icon("waypoint"),
      run: (p) => {
        try {
          const spot = typeof spotFor === "function" ? spotFor(p, mount.typeId) : undefined;
          if (!spot) { say(p, "§7No free spot near you."); return; }
          mount.teleport(spot, { dimension: p.dimension });
          say(p, `§a${rawName} came to you.`);
        } catch (e) { warnOnce("mount-wheel-call", e); }
      },
    },
    ...(typeof def.ability === "function" ? [{
      slot: 0,
      label: "Ability",
      icon: icon("cheats"),
      run: (p) => {
        try {
          def.ability(mount, p);
        } catch (e) { warnOnce("mount-wheel-ability", e); }
      },
    }] : []),
    {
      slot: 8,
      label: "Pin\n§7On the map",
      icon: icon("map"),
      run: (p) => {
        const loc = mount.location ?? { x: 0, y: 64, z: 0 };
        const saved = setWaypoint?.(p, { name: String(rawName).slice(0, 12), auto: true, dim: mount.dimension?.id, x: loc.x, y: loc.y, z: loc.z });
        say(p, saved ? `§aPinned ${rawName} at ${saved.x}, ${saved.y}, ${saved.z}.` : "§cCould not pin waypoint.");
      },
    },
    {
      slot: 9,
      label: "Guide\n§7Food, keys",
      icon: icon("diag"),
      run: (p) => {
        const diet = def.food ? [...def.food].map((x) => x.replace("minecraft:", "")).join(", ") : "unknown";
        say(p, `§f§l${rawName}§r §7(${[hp, stg, waiting ? "Waiting" : "Following"].filter(Boolean).join(" · ")})\n§7Diet: ${diet}\n§7${def.hint ?? ""}`);
      },
    },
  ];

  openRadialWheel(player, { title: rawName, path, center, slots, onOpen, onClose, onBack });
}
