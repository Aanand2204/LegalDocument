import { state } from "./state.js";
import { api } from "./api.js";
import { errorStateHtml } from "./components-misc.js";
import { view } from "./view-helpers.js";
import { renderDashboard } from "./views/dashboard.js";
import { renderContracts } from "./views/contracts.js";
import { renderContractDetail } from "./views/contract-detail.js";
import { renderDeadlines } from "./views/deadlines.js";
import { renderAudit } from "./views/audit.js";
import { renderInteractionGraph } from "./views/interaction-graph.js";
import { renderHome } from "./views/home.js";
import { renderLogin, renderRegister, renderForgotPassword } from "./views/auth.js";
import { renderProfile } from "./views/profile.js";

const NO_SESSION_REQUIRED = new Set(["/home", "/login", "/register", "/forgot-password"]);
const BOUNCE_IF_LOGGED_IN = new Set(["/login", "/register", "/forgot-password"]);

const ROUTES = [
  { pattern: /^\/home$/, render: renderHome, topLevel: null },
  { pattern: /^\/login$/, render: renderLogin, topLevel: null },
  { pattern: /^\/register$/, render: renderRegister, topLevel: null },
  { pattern: /^\/forgot-password$/, render: renderForgotPassword, topLevel: null },
  { pattern: /^\/$/, render: renderDashboard, topLevel: "/" },
  { pattern: /^\/contracts$/, render: renderContracts, topLevel: "/contracts" },
  { pattern: /^\/contracts\/(\d+)\/audit$/, render: (m) => renderAudit(m[1]), topLevel: "/contracts" },
  { pattern: /^\/contracts\/(\d+)\/(?:interaction-graph|graph)$/, render: (m) => renderInteractionGraph(m[1]), topLevel: "/contracts" },
  { pattern: /^\/contracts\/(\d+)$/, render: (m) => renderContractDetail(m[1]), topLevel: "/contracts" },

  { pattern: /^\/deadlines$/, render: renderDeadlines, topLevel: "/deadlines" },
  { pattern: /^\/profile$/, render: renderProfile, topLevel: null },
];

function currentPath() {
  return location.hash.replace(/^#/, "") || "/";
}

export function route() {
  const path = currentPath();

  if (!state.user && !NO_SESSION_REQUIRED.has(path)) {
    location.hash = "#/home";
    return;
  }
  if (state.user && BOUNCE_IF_LOGGED_IN.has(path)) {
    location.hash = "#/";
    return;
  }

  document.body.classList.toggle("no-shell", NO_SESSION_REQUIRED.has(path));
  document.body.classList.toggle("auth-form-page", BOUNCE_IF_LOGGED_IN.has(path));
  renderUserChip();

  const match = ROUTES.find((r) => r.pattern.test(path));
  document.querySelectorAll(".nav-link").forEach((a) => a.classList.toggle("active", a.dataset.route === (match ? match.topLevel : "/")));
  if (!match) {
    view().innerHTML = errorStateHtml(new Error("Page not found"));
    return;
  }
  match.render(path.match(match.pattern));
}

function renderUserChip() {
  if (!state.user) return;
  const displayName =
    state.user.account_type === "organization" ? state.user.organization_name : state.user.full_name;
  document.getElementById("user-avatar").textContent = displayName.slice(0, 1);
  const emailEl = document.getElementById("user-email");
  emailEl.textContent = displayName;
  emailEl.title = state.user.email;
}

export async function logout() {
  try {
    await api("/auth/logout", { method: "POST" });
  } catch {
    /* cookie may already be invalid */
  }
  state.user = null;
  location.hash = "#/home";
  route();
}
