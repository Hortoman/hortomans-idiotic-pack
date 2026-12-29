export class ActionFormData {
  constructor() { this.buttons = []; this.icons = []; this.t = ""; this.b = ""; }
  title(t) { this.t = t; return this; }
  body(b) { this.b = b; return this; }
  button(b, icon) { this.buttons.push(b); this.icons.push(icon ?? null); return this; }
  show() {
    (globalThis.__shown ||= []).push({ title: this.t, body: this.b, buttons: this.buttons, icons: this.icons });
    const a = (globalThis.__answers ||= []).shift();
    return Promise.resolve(a ? a(this) : { canceled: true, cancelationReason: "UserClosed" });
  }
}
export class ModalFormData {
  constructor() { this.c = []; this.t = ""; }
  title(t) { this.t = t; return this; }
  header(h) { this.c.push(["header", h]); return this; }
  label(l) { this.c.push(["label", l]); return this; }
  divider() { this.c.push(["divider"]); return this; }
  toggle(l, v) { this.c.push(["toggle", l, v]); return this; }
  dropdown(l, o, v) { this.c.push(["dd", l, o, v]); return this; }
  slider(l, min, max, v) { this.c.push(["sl", l, min, max, v]); return this; }
  textField(l, ph, v) { this.c.push(["text", l, ph, v]); return this; }
  submitButton() { return this; }
  show() {
    (globalThis.__modals ||= []).push({ title: this.t, controls: this.c });
    const a = (globalThis.__modalAnswers ||= []).shift();
    return Promise.resolve(a ? a(this) : { canceled: true, cancelationReason: "UserClosed" });
  }
}
