// Looks at the ground from the server console: scriptevent rwp:biomes <x> <z> <step> · rwp:scan <x> <z> <size>
import { world, system, BlockVolume } from "@minecraft/server";
const say = (t) => console.warn("RWP " + t), over = () => world.getDimension("overworld");
const area = async (id, x0, z0, x1, z1) => { const d = over(); await world.tickingAreaManager?.createTickingArea?.(id, { dimension: d, from: { x: x0, y: 0, z: z0 }, to: { x: x1, y: 0, z: z1 } }); return d; };
system.afterEvents.scriptEventReceive.subscribe(async (e) => {
  try {
    const [a, b, c] = e.message.split(" ").map(Number);
    if (e.id === "rwp:scan") {
      const d = over(), t0 = Date.now(); let n = 0;
      if (world.tickingAreaManager) await area("rwp", a, b, a + c - 1, b + c - 1); else d.runCommand(`tickingarea add ${a} 0 ${b} ${a + c - 1} 0 ${b + c - 1} rwp`);
      while (n++ < 600 && ![[a, b], [a + c - 1, b], [a, b + c - 1], [a + c - 1, b + c - 1], [a + c / 2, b + c / 2]].every(([x, z]) => { try { return d.getBlock({ x, y: 64, z }) !== undefined; } catch { return false; } })) await system.waitTicks(5);
      say(`loaded ${c}x${c} in ${Date.now() - t0} ms`); const pal = [];
      system.runJob((function* () {
        for (let x = a; x < a + c; x++) for (let z = b; z < b + c; z++) {
          const top = { y: 150 }; let s = "", run = 0, last = -1;
          for (let y = top.y; y >= 50; y--) { const t = d.getBlock({ x, y, z }).typeId.replace("minecraft:", ""); let i = pal.indexOf(t); if (i < 0) { pal.push(t); i = pal.length - 1; } if (i === last) run++; else { if (last >= 0) s += last + (run > 1 ? "*" + run : "") + ","; last = i; run = 1; } yield; }
          say(`c ${x - a} ${z - b} ${top.y} ${s}${last}*${run}`);
        }
        say("palette " + pal.join(" ")); say("done");
        if (world.tickingAreaManager) world.tickingAreaManager.removeTickingArea("rwp"); else d.runCommand("tickingarea remove rwp");
      })());
    }
  } catch (err) { say("BROKE " + err); }
});
system.run(() => say("ready"));
