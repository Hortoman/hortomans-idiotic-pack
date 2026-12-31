// What the colours of the cave view mean, drawn with the map's own tiles so that the page can never disagree with the map.
import { SONAR } from "./map_atlas.js";
import { FLOOR, MARK, SMALL } from "./dungeon_tiles.js";
import { inDungeon, signUsed } from "./dungeon_map.js";
import { showActions } from "./zoo_diag.js";

const ORES = [["§b", "Diamond"], ["§d", "Debris"], ["§a", "Emerald"], ["§6", "Gold"], ["§p", "Iron, copper"], ["§c", "Redstone"], ["§f", "Other ore"]];
const row = (tiles, name, what) => `${tiles}§r  §f${name}§7${what ? `: ${what}` : ""}`;

const KEPT = { crown: "Queen", egg: "Nursery", leaf: "Garden", chest: "Store", bone: "Remains", drop: "Water", meat: "Food" };
// The signs of a dungeon (dungeon_draw.js). The same page: they mean the same light floor and dark rock.
export function dungeonText() {
  const s = SMALL, f = FLOOR, kept = Object.entries(KEPT).filter(([k]) => signUsed(k)).map(([k, name]) => `${f[k]}${s[k]}§r §f${name}`);
  return [
    "§6§lIn a dungeon§r §7the map shows one storey at a time, and only where you have been. Storey 1 is the highest.",
    "",
    row(s.up, "Goes up", "to the storey above"),
    row(s.down, "Goes down", "to the storey below"),
    row(s.up_out + s.down_out, "The same, on your way out", "green with a white edge"),
    row(s.out, "A way out you have found"),
    row(MARK.fog, "An opening you have not taken"),
    row(MARK.hole + MARK.block, "Broken through, blocked", "changed by somebody"),
    ...(signUsed("air") ? [row(s.air_up + s.air_down, "Draught", "carries you up, or down"), row(s.air_dead, "Draught that rests")] : []),
    ...(signUsed("shut") ? [row(s.shut, "Shut gate")] : []),
    "",
    kept.slice(0, 3).join("   "), kept.slice(3).join("   "),
    "",
    "§fFull map: §7all the storeys you know, side by side, each with its number. §fCrouch, §7with the side slice on in Cave View Settings: the place from the side. §fFor the cave view in here, §7choose Cave View instead of Auto.",
  ].join("\n");
}

export function legendText() {
  const s = SONAR, two = (t) => t + t;
  return [
    "§fA cut through the ground at your own height. §7Light is where you can walk, dark is rock.",
    "",
    row(two(s.open_level), "Floor", "you can walk here"),
    row(two(s.open_step), "Step", "the floor goes one or two blocks up or down"),
    row(two(s.void_drop), "Drop", "a hole deeper than three blocks"),
    row(s.wall_edge + s.wall_deep, "Rock", "the pale line is the wall of the cave"),
    row(two(s.unknown), "Not read yet"),
    row(s.water[0] + s.water[3], "Water", "darker is deeper"),
    row(two(s.lava), "Lava"),
    "",
    ...ORES.map(([color, name], i) => `${s.ore[i][0]}§r  ${color}${name}`),
    `§7Whole square: at your height. ${s.ore[0][1]}§r§7 upper half: above you. ${s.ore[0][2]}§r§7 lower half: below.`,
    "",
    `${s.poi_chest}§r  §fChest   ${s.poi_spawner}§r  §fSpawner   ${s.poi_portal}§r  §fPortal`,
    "",
    "§fThe line under the map §7names the best find near you: §b◆ Diamond 8m NE▲3 §7is 8 blocks away to the north-east, 3 blocks above you.",
    "",
    "§fAutomatic map: §7the cave view comes by itself when there is a roof of rock over you, and the surface map when there is not.",
  ].join("\n");
}

export function openCaveLegend(player, back) {
  const parts = [legendText(), dungeonText()]; if (inDungeon(player?.id)) parts.reverse();
  showActions(player, "cave-legend", "Cave View Legend", parts.join("\n\n"), [["§f§lBack", "back"]], back ?? (() => {}));
}
