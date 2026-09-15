import { api } from "../api.js";
import { ICONS } from "../icons.js";
import { statTileHtml } from "../components-cards.js";
import { contractsTableHtml, emptyStateHtml } from "../components-misc.js";
import { view, ensureContracts, handleViewError, wireContractRows } from "../view-helpers.js";

export async function renderDashboard() {
  view().innerHTML = `<div class="spinner"></div>`;
  try {
    const [stats, contracts] = await Promise.all([api("/dashboard/statistics"), ensureContracts(true)]);
    const recent = contracts.slice(0, 6);

    view().innerHTML = `
      <div class="page-head">
        <div><h1>Dashboard</h1><p>Portfolio overview across every uploaded contract.</p></div>
        <a href="#/contracts" class="btn btn-primary">${ICONS.upload} Upload contract</a>
      </div>
      <div class="stat-grid">
        ${statTileHtml({ icon: ICONS.contracts, value: stats.total_contracts, label: "Contracts tracked" })}
        ${statTileHtml({ icon: ICONS.alert, tone: "crit", value: stats.high_risk_count, label: "High / critical risks" })}
        ${statTileHtml({ icon: ICONS.clock, tone: "warn", value: stats.pending_review_count, label: "Pending lawyer review" })}
        ${statTileHtml({ icon: ICONS.calendar, tone: "good", value: stats.upcoming_deadline_count, label: "Upcoming deadlines" })}
      </div>
      <div class="card">
        <div class="card-head"><h2>Recent contracts</h2><a class="hint" href="#/contracts">View all →</a></div>
        ${recent.length ? contractsTableHtml(recent) : emptyStateHtml("No contracts uploaded yet.")}
      </div>`;
    wireContractRows();
  } catch (err) {
    handleViewError(err);
  }
}
