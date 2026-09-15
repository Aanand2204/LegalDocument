import { escapeHtml, levelSlug } from "./format.js";

export function statTileHtml({ icon, tone = "", value, label }) {
  return `
    <div class="stat-tile">
      <div class="stat-icon ${tone}">${icon}</div>
      <div class="stat-body">
        <div class="stat-value">${value}</div>
        <div class="stat-label">${escapeHtml(label)}</div>
      </div>
    </div>`;
}

export function gaugeHtml(score, level) {
  return `
    <div class="gauge-wrap">
      <div class="gauge level-${levelSlug(level)}" style="--pct:${Math.max(0, Math.min(100, score))};">
        <div class="gauge-readout">
          <span class="n">${Math.round(score)}</span>
          <span class="u">/ 100</span>
        </div>
      </div>
      <div class="gauge-legend">
        <div class="row"><span class="swatch" style="background:var(--status-good)"></span>0–30 Low</div>
        <div class="row"><span class="swatch" style="background:var(--status-warning)"></span>31–60 Medium</div>
        <div class="row"><span class="swatch" style="background:var(--status-serious)"></span>61–80 High</div>
        <div class="row"><span class="swatch" style="background:var(--status-critical)"></span>81–100 Critical</div>
      </div>
    </div>`;
}
