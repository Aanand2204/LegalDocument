import { escapeHtml } from "../../format.js";

// Renders inspector drawer details for contract clauses and connected items.
export function renderClauseInspector(node, allNodes) {
  const details = node.details || {};
  const clauseId = details.clause_id;
  const relatedRisks = clauseId ? allNodes.filter((n) => n.type === "risk" && n.details?.clause_id === clauseId) : [];
  const relatedDeadlines = clauseId ? allNodes.filter((n) => n.type === "deadline" && n.details?.clause_id === clauseId) : [];

  return `
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Clause Metadata</span>
      <div class="graph-inspector-pill-group">
        <span class="graph-inspector-pill">Category: <strong>${escapeHtml(details.category || "General")}</strong></span>
        ${details.relevance ? `<span class="graph-inspector-pill" style="color: ${details.relevance === "high" ? "var(--accent)" : "inherit"};">Relevance: <strong>${details.relevance.toUpperCase()}</strong></span>` : ""}
        ${details.confidence ? `<span class="graph-inspector-pill">Confidence: <strong>${Math.round(details.confidence * 100)}%</strong></span>` : ""}
        ${node.page_number ? `<span class="graph-inspector-pill">Page: <strong>${node.page_number}</strong></span>` : ""}
      </div>
    </div>
    ${details.impact_note ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Impact on Represented Party</span>
        <p style="margin: 0; font-size: 12.5px; color: var(--text-primary); line-height: 1.4;">${escapeHtml(details.impact_note)}</p>
      </div>` : ""}
    ${details.benefited_party ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Benefited / Protected Party</span>
        <p style="margin: 0; font-size: 12.5px; color: #a7f3d0;">${escapeHtml(details.benefited_party)}</p>
      </div>` : ""}
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Extracted Contract Text</span>
      <div class="graph-inspector-text-block">${escapeHtml(details.text || "No text available.")}</div>
    </div>
    ${relatedRisks.length ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Associated Risks (${relatedRisks.length})</span>
        <ul class="graph-inspector-connections">
          ${relatedRisks.map((r) => `
            <li class="graph-inspector-conn-item" data-jump-node="${r.id}">
              <span>${escapeHtml(r.label)}</span>
              <span class="graph-risk-badge ${r.risk_level.toLowerCase()}">${r.risk_score}</span>
            </li>`).join("")}
        </ul>
      </div>` : ""}
    ${relatedDeadlines.length ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Associated Milestones (${relatedDeadlines.length})</span>
        <ul class="graph-inspector-connections">
          ${relatedDeadlines.map((d) => `
            <li class="graph-inspector-conn-item" data-jump-node="${d.id}">
              <span>${escapeHtml(d.label)}</span>
              <span style="color: #10b981; font-size: 11px;">${escapeHtml(d.details?.deadline_date || d.details?.due_date || "Milestone")}</span>
            </li>`).join("")}
        </ul>
      </div>` : ""}`;
}

// Renders inspector drawer details for key milestones and deadlines.
export function renderDeadlineInspector(node) {
  const details = node.details || {};
  const dateVal = details.deadline_date || details.due_date;
  return `
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Milestone Details</span>
      <p style="margin: 0; font-size: 13px; color: var(--text-primary);">${escapeHtml(details.deadline_type || details.description || details.title || node.label)}</p>
    </div>
    <div class="graph-inspector-section">
      <div class="graph-inspector-pill-group">
        <span class="graph-inspector-pill">Category: <strong>${escapeHtml(node.category || details.category || "Notice & Milestone")}</strong></span>
        <span class="graph-inspector-pill">Status: <strong>${escapeHtml(node.status || details.status || "Pending")}</strong></span>
        ${dateVal ? `<span class="graph-inspector-pill" style="color: #10b981;">Date: <strong>${escapeHtml(dateVal)}</strong></span>` : ""}
        ${details.notice_period_days ? `<span class="graph-inspector-pill">Notice: <strong>${details.notice_period_days} days</strong></span>` : ""}
      </div>
    </div>`;
}

// Renders inspector drawer details for pipeline agent stages and provenance.
export function renderAgentInspector(node) {
  const details = node.details || {};
  return `
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Pipeline Role</span>
      <p style="margin: 0; font-size: 12.5px; line-height: 1.45; color: var(--text-primary);">${escapeHtml(details.description)}</p>
    </div>
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Governance Provenance</span>
      <div class="graph-inspector-pill-group">
        <span class="graph-inspector-pill">Model: <strong>${escapeHtml(details.model || "gemini-3.8-flash")}</strong></span>
        <span class="graph-inspector-pill">Version: <strong>${escapeHtml(details.model_version || "latest")}</strong></span>
        <span class="graph-inspector-pill" style="color: var(--accent);">Status: <strong>${escapeHtml(details.status)}</strong></span>
      </div>
    </div>
    ${details.input_hash ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Cryptographic Hash Verification</span>
        <p style="margin: 0; font-family: var(--font-mono); font-size: 11px; color: var(--text-muted); word-break: break-all;">Input SHA256: ${details.input_hash}</p>
        ${details.output_hash ? `<p style="margin: 4px 0 0; font-family: var(--font-mono); font-size: 11px; color: var(--text-muted); word-break: break-all;">Output SHA256: ${details.output_hash}</p>` : ""}
      </div>` : ""}`;
}
