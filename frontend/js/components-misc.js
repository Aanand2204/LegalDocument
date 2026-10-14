import { escapeHtml, formatDate, statusBadgeHtml } from "./format.js";
import { ICONS } from "./icons.js";

export function contractsTableHtml(contracts) {
  return `
    <table class="table">
      <thead><tr><th>Contract</th><th>Type</th><th>Status</th><th>Uploaded</th></tr></thead>
      <tbody>
        ${contracts
          .map(
            (c) => `
          <tr data-id="${c.id}">
            <td><div class="cell-primary">${escapeHtml(c.filename)}</div><div class="mono">${c.contract_number}</div></td>
            <td class="cell-muted">${escapeHtml(c.contract_type || "Unclassified")}</td>
            <td>${statusBadgeHtml(c.status)}</td>
            <td class="cell-muted">${formatDate(c.created_at)}</td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>`;
}

export function emptyStateHtml(message) {
  return `<div class="empty-state">${ICONS.empty}<div>${escapeHtml(message)}</div></div>`;
}

export function errorStateHtml(err) {
  return `<div class="card"><div class="empty-state">${ICONS.alert}<div>${escapeHtml(err.message || String(err))}</div></div></div>`;
}

export function authBrandHtml() {
  return `
    <a class="auth-brand" href="#/home" title="Go to LegalGuard AI homepage">
      <span class="brand-mark" aria-hidden="true"></span>
      <span class="brand-name">LegalGuard<em>AI</em></span>
    </a>`;
}
