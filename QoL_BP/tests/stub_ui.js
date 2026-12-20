export class ActionFormData { constructor() { this.buttons = []; } title(t) { this.t = t; return this; } body() { return this; } button(b) { this.buttons.push(b); return this; }
  show() { (globalThis.__shown ||= []).push({ title: this.t, buttons: this.buttons }); const a = (globalThis.__answers ||= []).shift(); return Promise.resolve(a ? a(this) : { canceled: true, cancelationReason: "UserClosed" }); } }
export class ModalFormData { constructor() { this.c = []; } title(t) { this.t = t; return this; } toggle(l, v) { this.c.push(["toggle", l, v]); return this; } dropdown(l, o, v) { this.c.push(["dd", l, o, v]); return this; } slider(l) { this.c.push(["sl", l]); return this; } submitButton() { return this; }
  show() { return Promise.resolve({ canceled: true }); } }
