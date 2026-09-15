import { state } from "../state.js";
import { view } from "../view-helpers.js";
import { logout } from "../router.js";
import { homeNavHtml, homeHeroHtml, homeFeaturesHtml } from "./home-sections.js";
import { homeFlowHtml, homeCtaHtml } from "./home-flow-cta.js";

export function renderHome() {
  const loggedIn = Boolean(state.user);
  view().innerHTML = `
    <div class="home">
      ${homeNavHtml(loggedIn)}
      ${homeHeroHtml(loggedIn)}
      ${homeFeaturesHtml()}
      ${homeFlowHtml()}
      ${homeCtaHtml(loggedIn)}
    </div>`;

  document.getElementById("home-logout")?.addEventListener("click", logout);
}
