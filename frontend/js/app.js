import { state } from "./state.js";
import { api } from "./api.js";
import { route, logout } from "./router.js";

function initLogout() {
  document.getElementById("logout-btn").addEventListener("click", logout);
}

async function checkAuth() {
  try {
    state.user = await api("/auth/me");
  } catch {
    state.user = null;
  }
}

async function pingHealth() {
  try {
    await api("/health");
  } catch {
    /* setConnState already flipped by api() */
  }
}

window.addEventListener("hashchange", route);
window.addEventListener("DOMContentLoaded", async () => {
  initLogout();
  await checkAuth();
  route();
  pingHealth();
  setInterval(pingHealth, 30000);
});
