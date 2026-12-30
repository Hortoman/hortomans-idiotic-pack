// Reusable wheel: a title bar on top that says where you are, six places round and a grid of four keys in the middle, backed by server_form.json §q§w layout.
// Used for both Quick HUD Wheel and Tamed Animal / Mount Command Wheel.
// Zero world.* access at import time so load_test.mjs passes.
import { system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { showForm } from "./forms.js";
import { warnOnce } from "./util.js";

const RING = 6;
export const MAX_SLOTS = 10;
const BACK_SLOT = 4;
// Closes the title of a wheel with the grid: server_form.json then writes the text (one line) under the title and not in the middle.
const GRID = "§r§8";
// server_form.json builds these texts with string subtraction, and a result that started with a digit ("2.5D") drew blank on Android.
const notNumeric = (t) => (/^\d/.test(t) ? `§f${t}` : t);

// Slots are positions clockwise from the top: 0=N 1=NE 2=SE 3=S 4=SW 5=NW, then the grid, row by row: 6 7 / 8 9 (icon and two short lines, lit while it says §aON),
// matching the §w0..§w9 filters in server_form.json.
// An entry with `slot` stays there; the rest fill free positions of the ring in order, and unused positions stay empty.
function placeSlots(title, slots, hasBack) {
  const placed = new Array(MAX_SLOTS).fill(undefined);
  if (hasBack) placed[BACK_SLOT] = { label: "Back", icon: "textures/ui/menu/back", isBack: true };
  const floating = [];
  const problems = [];
  for (const s of slots) {
    if (!s || (hasBack && s.isBack)) continue;
    if (s.slot === undefined) { floating.push(s); continue; }
    if (Number.isInteger(s.slot) && s.slot >= 0 && s.slot < MAX_SLOTS && !placed[s.slot]) { placed[s.slot] = s; continue; }
    problems.push(`${s.label} cannot use slot ${s.slot}`);
    floating.push(s);
  }
  for (const s of floating) {
    const free = placed.findIndex((x, i) => !x && i < RING);
    if (free < 0) problems.push(`no room for ${s.label}`);
    else placed[free] = s;
  }
  if (problems.length) warnOnce(`wheel-slots:${title}`, problems.join("; ").replace(/§./g, "").replace(/\n/g, " "));
  return placed.map((s, slot) => (s ? { ...s, slot } : undefined)).filter(Boolean);
}

export function openRadialWheel(player, { title, path = [], center = "", slots = [], onOpen, onClose, onBack, onStay }) {
  const hasBack = typeof onBack === "function";
  const rendered = placeSlots(title, slots, hasBack);
  const form = new ActionFormData().title(`§q§w§r${path.map((t) => `§7${t} > `).join("")}${path.length ? "§f" : ""}${notNumeric(String(title ?? "Quick Wheel").slice(0, 22))}${rendered.some((s) => s.slot >= RING) ? GRID : ""}`);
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
      try { r = pick.run(player); } catch (e) { warnOnce("wheel-run", e); }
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
// Nested wheels get an automatic Back at slot 4 (SW), so a sub-wheel defines at most 5 actions and never its own Back.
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

export function openMountWheel(player, mount, { MOUNTS, spotFor, setWaypoint, onOpen, onClose }) {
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
    [hp, stg].filter(Boolean).join(" · "),
  ].filter(Boolean).join("\n");

  const icon = (name) => `textures/ui/menu/${name}`;
  // Ability takes the S slot when the animal has one, so the other four never move.
  const slots = [
    {
      slot: 1,
      label: waiting ? "Waiting\n§7Tap: Follow" : "§a● Following§r\n§7Tap: Stay",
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
      slot: 2,
      label: "Call Here",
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
      slot: 3,
      label: "Ability",
      icon: icon("cheats"),
      run: (p) => {
        try {
          def.ability(mount, p);
        } catch (e) { warnOnce("mount-wheel-ability", e); }
      },
    }] : []),
    {
      slot: 4,
      label: "Pin Map",
      icon: icon("map"),
      run: (p) => {
        const loc = mount.location ?? { x: 0, y: 64, z: 0 };
        const saved = setWaypoint?.(p, { name: String(rawName).slice(0, 12), dim: mount.dimension?.id, x: loc.x, y: loc.y, z: loc.z });
        say(p, saved ? `§aPinned ${rawName} at ${saved.x}, ${saved.y}, ${saved.z}.` : "§cCould not pin waypoint.");
      },
    },
    {
      slot: 5,
      label: "Guide",
      icon: icon("diag"),
      run: (p) => {
        const diet = def.food ? [...def.food].map((x) => x.replace("minecraft:", "")).join(", ") : "unknown";
        say(p, `§f§l${rawName}§r §7(${[hp, stg, waiting ? "Waiting" : "Following"].filter(Boolean).join(" · ")})\n§7Diet: ${diet}\n§7${def.hint ?? ""}`);
      },
    },
  ];

  openRadialWheel(player, { title: rawName, center, slots, onOpen, onClose });
}
