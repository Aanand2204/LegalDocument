import { badgeHtml } from "../format.js";
import { ICONS } from "../icons.js";
import { gaugeHtml } from "../components-cards.js";
import { authBrandHtml } from "../components-misc.js";

export function homeNavHtml(loggedIn) {
  return `
    <header class="home-nav">
      ${authBrandHtml()}
      <div class="home-nav-actions">
        ${
          loggedIn
            ? `<button class="btn btn-ghost" id="home-logout" type="button">Log out</button>
               <a class="btn btn-primary" href="#/">Go to Dashboard</a>`
            : `<a class="btn btn-ghost" href="#/login">Sign in</a>
               <a class="btn btn-primary" href="#/register">Get started</a>`
        }
      </div>
    </header>`;
}

export function homeHeroHtml(loggedIn) {
  return `
    <section class="home-hero">
      <div>
        <span class="home-eyebrow">AI governance for contracts</span>
        <h1>AI reads every clause.<br />A <em>human</em> makes every call.</h1>
        <p class="lede">
          LegalGuard AI extracts clauses, scores risk 0–100, tracks renewal
          and notice deadlines, and checks policy compliance automatically
          — but no contract is ever approved or rejected without a
          lawyer's sign-off. Every AI step is logged to a permanent audit
          trail.
        </p>
        <div class="home-hero-actions">
          ${
            loggedIn
              ? `<a class="btn btn-primary" href="#/">Go to Dashboard</a>`
              : `<a class="btn btn-primary" href="#/register">Get started — it's free</a>
                 <a class="btn btn-ghost" href="#/login">Sign in</a>`
          }
        </div>
      </div>
      <div class="home-hero-visual">
        <div class="card-head"><h2>Sample risk finding</h2>${badgeHtml("CRITICAL")}</div>
        ${gaugeHtml(90, "CRITICAL")}
      </div>
    </section>`;
}

export function homeFeaturesHtml() {
  return `
    <section class="home-features">
      ${[
        { icon: ICONS.contracts, title: "Clause extraction", text: "Every contract is parsed into typed clauses — liability, termination, confidentiality, governing law — with the source paragraph kept alongside each one." },
        { icon: ICONS.alert, title: "Risk scoring", text: "Each clause is scored 0–100 and leveled LOW to CRITICAL, with a plain-language reason and an AI recommendation — never just a number." },
        { icon: ICONS.calendar, title: "Deadline tracking", text: "Renewal, expiry, and notice-period dates are extracted automatically and flagged 90/30/7 days out, before they're missed." },
        { icon: ICONS.check, title: "Human-in-the-loop", text: "The AI can only recommend. Every approval, rejection, or override is a human decision, permanently recorded in the audit trail." },
      ]
        .map(
          (f) => `
        <div class="home-feature">
          <div class="stat-icon">${f.icon}</div>
          <h3>${f.title}</h3>
          <p>${f.text}</p>
        </div>`
        )
        .join("")}
    </section>`;
}
