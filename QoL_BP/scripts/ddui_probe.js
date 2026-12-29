// Runtime capability probe for @minecraft/server-ui (detects 2.0.0 vs 2.1-2.5+ DDUI features).
// Pure inspection at call time; safe under 2.0.0 and Node mocks.
import * as UI from "@minecraft/server-ui";

export function probeUiCaps() {
  try {
    const cf = typeof UI.CustomForm === "function" ? UI.CustomForm.prototype : null;
    const af = typeof UI.ActionFormData === "function" ? UI.ActionFormData.prototype : null;
    const mf = typeof UI.ModalFormData === "function" ? UI.ModalFormData.prototype : null;
    return {
      customForm: !!cf,
      messageBox: typeof UI.MessageBox === "function",
      observable: typeof UI.ObservableString === "function" || typeof UI.ObservableBoolean === "function",
      image: typeof cf?.image === "function",
      multiButtonRow: typeof cf?.multiButtonRow === "function",
      modalTooltip: typeof mf?.toggle === "function" && typeof mf?.header === "function" && typeof mf?.divider === "function",
      actionHeader: typeof af?.header === "function" && typeof af?.divider === "function",
    };
  } catch {
    return {
      customForm: false,
      messageBox: false,
      observable: false,
      image: false,
      multiButtonRow: false,
      modalTooltip: false,
      actionHeader: false,
    };
  }
}
