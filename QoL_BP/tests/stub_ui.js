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
export class MessageFormData {
  constructor() { this.t = ""; this.b = ""; this.b1 = ""; this.b2 = ""; }
  title(t) { this.t = t; return this; }
  body(b) { this.b = b; return this; }
  button1(b) { this.b1 = b; return this; }
  button2(b) { this.b2 = b; return this; }
  show() {
    (globalThis.__messages ||= []).push({ title: this.t, body: this.b, buttons: [this.b1, this.b2] });
    const a = (globalThis.__messageAnswers ||= []).shift();
    return Promise.resolve(a ? a(this) : { canceled: true, cancelationReason: "UserClosed" });
  }
}
