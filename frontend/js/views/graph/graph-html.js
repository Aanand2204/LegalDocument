import { escapeHtml } from "../../format.js";

// Renders the fallback view when AI analysis has not yet been run.
export function graphUnavailableHtml(contract) {
  return `
    <div class="crumb"><a href="#/contracts">Contracts</a> / <a href="#/contracts/${contract.id}">${escapeHtml(contract.contract_number)}</a> / Interaction Graph</div>
    <div class="page-head">
      <div>
        <h1>Interaction graph unavailable</h1>
        <p>AI analysis must be completed before the interaction graph can be generated.</p>
      </div>
    </div>
    <div class="card" style="padding: 36px; text-align: center;">
      <p style="color: var(--text-muted); margin-bottom: 20px;">Run AI analysis to extract parties, clauses, risks, deadlines, and their mutual legal dependencies.</p>
      <a class="btn btn-primary" href="#/contracts/${contract.id}">Return to contract & run analysis</a>
    </div>`;
}

// Renders the header and metrics ribbon for the active graph view.
export function graphPageHeadHtml(contract, stats) {
  return `
    <div class="crumb">
      <a href="#/contracts">Contracts</a> /
      <a href="#/contracts/${contract.id}">${escapeHtml(contract.contract_number)}</a> /
      Interaction Graph
    </div>
    <div class="graph-page-head">
      <div>
        <h1>
          <span>${escapeHtml(contract.filename)}</span>
          <span style="font-size: 13px; font-weight: 500; padding: 3px 9px; border-radius: 12px; background: var(--accent-soft); color: var(--accent);">Interaction Graph</span>
        </h1>
        <p>${escapeHtml(contract.contract_type || "Contract")} · Represented Client: <strong>${escapeHtml(contract.represented_party || "All Parties")}</strong> · ${stats.total_nodes} nodes & ${stats.total_edges} legal interactions</p>
      </div>
      <div class="graph-head-actions">
        <a class="btn btn-ghost btn-sm" href="#/contracts/${contract.id}">Back to contract</a>
        <a class="btn btn-ghost btn-sm" href="#/contracts/${contract.id}/audit">Audit trail</a>
      </div>
    </div>`;
}

// Renders summary metric cards for parties, clauses, risks, and deadlines.
export function graphMetricsRibbonHtml(stats) {
  const riskClass = stats.high_or_critical_risk_count > 0 ? "danger" : "good";
  return `
    <div class="graph-metrics-ribbon">
      <div class="graph-metric-pill">
        <div class="graph-metric-icon accent"><svg viewBox="0 0 24 24"><path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"/></svg></div>
        <div class="graph-metric-info"><span class="graph-metric-val">${stats.party_count} Parties</span><span class="graph-metric-lbl">Contracting Entities</span></div>
      </div>
      <div class="graph-metric-pill">
        <div class="graph-metric-icon purple"><svg viewBox="0 0 24 24"><path d="M14 2H6c-1.1 0-1.99.9-1.99 2L4 20c0 1.1.89 2 1.99 2H18c1.1 0 2-.9 2-2V8l-6-6zm2 16H8v-2h8v2zm0-4H8v-2h8v2zm-3-5V3.5L18.5 9H13z"/></svg></div>
        <div class="graph-metric-info"><span class="graph-metric-val">${stats.clause_count} Clauses</span><span class="graph-metric-lbl">${stats.cross_clause_interactions} Cross-Dependencies</span></div>
      </div>
      <div class="graph-metric-pill">
        <div class="graph-metric-icon ${riskClass}"><svg viewBox="0 0 24 24"><path d="M12 2 1 21h22L12 2zm0 6 6.5 11h-13L12 8zm-.9 3.5v3.6h1.8v-3.6h-1.8zm0 4.6v1.7h1.8v-1.7h-1.8z"/></svg></div>
        <div class="graph-metric-info"><span class="graph-metric-val">${stats.risk_count} Risks</span><span class="graph-metric-lbl">${stats.high_or_critical_risk_count} High / Critical</span></div>
      </div>
      <div class="graph-metric-pill">
        <div class="graph-metric-icon good"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm.75 5v5.4l4.2 2.5-.75 1.25L11 13V7h1.75z"/></svg></div>
        <div class="graph-metric-info"><span class="graph-metric-val">${stats.deadline_count} Milestones</span><span class="graph-metric-lbl">Key Deadlines</span></div>
      </div>
    </div>`;
}

// Renders the toolbar, SVG viewport container, inspector drawer, and bottom legend.
export function graphContainerHtml() {
  return `
    <div class="graph-container" id="graph-container">
      <div class="graph-control-toolbar">
        <div class="graph-toolbar-group">
          <div class="graph-mode-toggle" id="graph-mode-toggle">
            <button class="graph-mode-btn active" data-mode="obligations">
              <svg viewBox="0 0 24 24"><path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"/></svg>
              Entity & Obligations
            </button>
            <button class="graph-mode-btn" data-mode="pipeline">
              <svg viewBox="0 0 24 24"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/></svg>
              AI Agent Pipeline
            </button>
          </div>
        </div>
        <div class="graph-toolbar-group" id="graph-filter-group">
          <div class="graph-search-box">
            <svg viewBox="0 0 24 24"><path d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>
            <input type="search" id="graph-search-input" class="graph-search-input" placeholder="Search node, clause, risk…" />
          </div>
          <div class="graph-chip-filters">
            <button class="graph-chip active" data-type="all">All</button>
            <button class="graph-chip" data-type="party">Parties</button>
            <button class="graph-chip" data-type="clause">Clauses</button>
            <button class="graph-chip" data-type="risk">Risks</button>
            <button class="graph-chip" data-type="deadline">Deadlines</button>
            <button class="graph-chip" data-type="high-risk">High Risk Only</button>
          </div>
        </div>
        <div class="graph-toolbar-group">
          <button class="graph-tool-btn" id="btn-zoom-in" title="Zoom in"><svg viewBox="0 0 24 24"><path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/></svg></button>
          <button class="graph-tool-btn" id="btn-zoom-out" title="Zoom out"><svg viewBox="0 0 24 24"><path d="M19 13H5v-2h14v2z"/></svg></button>
          <button class="graph-tool-btn" id="btn-fit-view" title="Fit to view"><svg viewBox="0 0 24 24"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg></button>
          <button class="graph-tool-btn" id="btn-toggle-physics" title="Pause / resume physics"><svg id="icon-pause" viewBox="0 0 24 24"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg></button>
          <button class="graph-tool-btn" id="btn-reset-layout" title="Reset layout"><svg viewBox="0 0 24 24"><path d="M17.65 6.35A7.958 7.958 0 0 0 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0 1 12 18c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/></svg></button>
        </div>
      </div>
      <svg class="graph-svg" id="graph-svg"></svg>
      <div class="graph-inspector" id="graph-inspector" style="display: none;">
        <div class="graph-inspector-header">
          <div>
            <h3 class="graph-inspector-title" id="inspector-title">Node Title</h3>
            <p class="graph-inspector-subtitle" id="inspector-subtitle">Subtitle</p>
          </div>
          <button class="graph-inspector-close" id="inspector-close" title="Close panel"><svg viewBox="0 0 24 24"><path d="M19 6.41 17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></button>
        </div>
        <div class="graph-inspector-body" id="inspector-body"></div>
      </div>
      <div class="graph-legend" id="graph-legend">
        <div class="graph-legend-item"><span class="graph-legend-dot" style="background: var(--accent); box-shadow: 0 0 8px var(--accent);"></span><span>Client (Represented)</span></div>
        <div class="graph-legend-item"><span class="graph-legend-dot" style="background: #a78bfa;"></span><span>Counterparty</span></div>
        <div class="graph-legend-item"><span class="graph-legend-dot" style="background: #38bdf8;"></span><span>Clause</span></div>
        <div class="graph-legend-item"><span class="graph-legend-dot" style="background: var(--status-critical); box-shadow: 0 0 8px var(--status-critical);"></span><span>High / Critical Risk</span></div>
        <div class="graph-legend-item"><span class="graph-legend-dot" style="background: #fab219;"></span><span>Medium Risk</span></div>
        <div class="graph-legend-item"><span class="graph-legend-dot" style="background: #10b981;"></span><span>Deadline / Protection</span></div>
        <div class="graph-legend-item" style="margin-left: 10px; border-left: 1px solid var(--border); padding-left: 10px;"><span class="graph-legend-line" style="background: #38bdf8;"></span><span>Obligation / Link</span></div>
        <div class="graph-legend-item"><span class="graph-legend-line" style="background: #818cf8; border-top: 1px dashed #818cf8;"></span><span>Cross-Clause Dependency</span></div>
      </div>
    </div>`;
}
