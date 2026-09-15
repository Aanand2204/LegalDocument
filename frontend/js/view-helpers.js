import { state } from "./state.js";
import { api } from "./api.js";
import { errorStateHtml } from "./components-misc.js";

export const view = () => document.getElementById("view");

export async function ensureContracts(force = false) {
  if (!force && state.contracts.length && Date.now() - state.contractsLoadedAt < 15000) return state.contracts;
  state.contracts = await api("/contracts");
  state.contractsLoadedAt = Date.now();
  return state.contracts;
}

export function handleViewError(err) {
  if (err.status === 401) {
    state.user = null;
    location.hash = "#/login";
    return;
  }
  view().innerHTML = errorStateHtml(err);
}

export function wireContractRows() {
  view()
    .querySelectorAll("tbody tr[data-id]")
    .forEach((row) => row.addEventListener("click", () => (location.hash = `#/contracts/${row.dataset.id}`)));
}
