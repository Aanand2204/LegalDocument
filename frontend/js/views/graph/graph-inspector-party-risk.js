import { escapeHtml } from "../../format.js";

// Renders inspector drawer details for risk findings.
export function renderRiskInspector(node) {
  const details = node.details || {};
  const levelClass = (node.risk_level || "low").toLowerCase();

  return `
    <div class="graph-inspector-section">
      <div style="display: flex; align-items: center; justify-content: space-between;">
        <span class="graph-risk-badge ${levelClass}">${node.risk_level || "ASSESSED"} RISK</span>
        <span style="font-size: 20px; font-weight: 700; color: #fff;">${node.risk_score}<span style="font-size: 12px; color: var(--text-muted);">/100</span></span>
      </div>
    </div>
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Finding Reason</span>
      <p style="margin: 0; font-size: 12.5px; line-height: 1.45; color: var(--text-primary);">${escapeHtml(details.reason || "No detailed reasoning provided.")}</p>
    </div>
    ${details.recommendation ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">AI Recommendation</span>
        <p style="margin: 0; font-size: 12.5px; line-height: 1.45; color: #93c5fd;">${escapeHtml(details.recommendation)}</p>
      </div>` : ""}
    ${details.suggested_change ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Suggested Alternative Provision</span>
        <div class="graph-inspector-text-block">${escapeHtml(details.suggested_change)}</div>
      </div>` : ""}
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Review Status</span>
      <div class="graph-inspector-pill-group">
        <span class="graph-inspector-pill">${escapeHtml(node.status || "Assessed")}</span>
        ${details.human_decision ? `<span class="graph-inspector-pill" style="color: var(--accent);">Human Decision: ${escapeHtml(details.human_decision)}</span>` : ""}
      </div>
    </div>`;
}

// Renders inspector drawer details for contracting parties and their obligations.
export function renderPartyInspector(node, edges) {
  const details = node.details || {};
  const isClient = details.is_represented;
  const obligations = edges.filter((e) => e.source === node.id && e.type === "obligation");
  const benefits = edges.filter((e) => e.target === node.id && e.type === "benefit");

  return `
    <div class="graph-inspector-section">
      <div style="padding: 10px 14px; border-radius: 8px; background: ${isClient ? "var(--accent-soft)" : "rgba(167, 139, 250, 0.15)"}; border: 1px solid ${isClient ? "rgba(47, 217, 199, 0.3)" : "rgba(167, 139, 250, 0.3)"};">
        <strong style="color: ${isClient ? "var(--accent)" : "#c4b5fd"}; font-size: 13px;">${isClient ? "Represented Client" : "Contract Counterparty"}</strong>
        <p style="margin: 4px 0 0; font-size: 12px; color: var(--text-secondary);">${isClient ? "LegalGuard analysis evaluates all provisions to protect this party." : "External party bound by mutual or reciprocal terms."}</p>
      </div>
    </div>
    <div class="graph-inspector-section">
      <span class="graph-inspector-section-label">Contractual Balance</span>
      <div class="graph-inspector-pill-group">
        <span class="graph-inspector-pill">Bears <strong>${obligations.length} Obligations</strong></span>
        <span class="graph-inspector-pill">Holds <strong>${benefits.length} Protections</strong></span>
      </div>
    </div>
    ${obligations.length ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Key Obligations & Liabilities (${obligations.length})</span>
        <ul class="graph-inspector-connections">
          ${obligations.map((ob) => `
            <li class="graph-inspector-conn-item" data-jump-node="${ob.target}">
              <span>${escapeHtml(ob.targetNode ? ob.targetNode.label : ob.target)}</span>
              <span style="font-size: 11px; color: #38bdf8;">${escapeHtml(ob.label || "Obligation")}</span>
            </li>`).join("")}
        </ul>
      </div>` : ""}
    ${benefits.length ? `
      <div class="graph-inspector-section">
        <span class="graph-inspector-section-label">Rights & Benefits Granted (${benefits.length})</span>
        <ul class="graph-inspector-connections">
          ${benefits.map((bn) => `
            <li class="graph-inspector-conn-item" data-jump-node="${bn.source}">
              <span>${escapeHtml(bn.sourceNode ? bn.sourceNode.label : bn.source)}</span>
              <span style="font-size: 11px; color: #10b981;">${escapeHtml(bn.label || "Benefit")}</span>
            </li>`).join("")}
        </ul>
      </div>` : ""}`;
}
