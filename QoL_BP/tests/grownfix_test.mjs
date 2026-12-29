// Animals from before 2.37.0 get their grown-up parts once, so they breed.
const { grownFix } = await import("./scripts/growth.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const animal = (typeId, stage) => ({ typeId, events: [], p: {}, getProperty: () => stage, getDynamicProperty(k) { return this.p[k]; }, setDynamicProperty(k, v) { this.p[k] = v; }, triggerEvent(n) { this.events.push(n); } });
const old = animal("qol:trilobite", 2);
ok(grownFix(old) && old.events[0] === "qol:adult", "a grown trilobite gets breeding");
ok(!grownFix(old) && old.events.length === 1, "only once");
ok(!grownFix(animal("qol:trilobite", 0)), "a young one is left alone");
ok(!grownFix(animal("qol:idiot", undefined)), "non-animals are left alone");
