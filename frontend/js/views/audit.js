import { api } from "../api.js";
import { escapeHtml } from "../format.js";
import { timelineItemHtml } from "../components-lists.js";
import { emptyStateHtml } from "../components-misc.js";
import { view, handleViewError } from "../view-helpers.js";

export async function renderAudit(id) {
  view().innerHTML = `<div class="spinner"></div>`;
  try {
    const [contract, audit] = await Promise.all([api(`/contracts/${id}`), api(`/audit/${id}`)]);
    const entries = [
      ...audit.governance_events.map((e) => ({
        kind: e.event_type === "governance_decision" ? "governance" : "agent",
        timestamp: e.timestamp,
        title: e.event_type === "governance_decision" ? "Governance decision recorded" : `${(e.agent_name || "").replaceAll("_", " ")} ran`,
        detail: e.model_name ? `${e.model_name} ${e.model_version}` : null,
      })),
      ...audit.audit_logs.map((a) => ({
        kind: "user",
        timestamp: a.timestamp,
        title: `${a.action.replaceAll("_", " ")} — ${a.user}`,
        detail: a.details && a.details !== "null" ? a.details : null,
      })),
    ].sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));

    view().innerHTML = `
      <div class="crumb"><a href="#/contracts">Contracts</a> / <a href="#/contracts/${id}">${escapeHtml(contract.contract_number)}</a> / Audit</div>
      <div class="page-head"><div><h1>Audit trail</h1><p>Every agent run and human decision, in order.</p></div></div>
      <div class="card">
        ${entries.length ? `<div class="timeline">${entries.map(timelineItemHtml).join("")}</div>` : emptyStateHtml("No audit events yet.")}
      </div>`;
  } catch (err) {
    handleViewError(err);
  }
}
