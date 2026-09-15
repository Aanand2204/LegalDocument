import { gaugeHtml } from "../components-cards.js";
import { checkItemHtml, deadlineItemHtml, reviewDecisionHtml } from "../components-lists.js";
import { clauseItemHtml, riskCardHtml } from "../components-evidence.js";
import { emptyStateHtml } from "../components-misc.js";
import { statusBadgeHtml } from "../format.js";
import { ICONS } from "../icons.js";

export function riskOverviewSectionHtml({ analyzed, topScore, topLevel, status }) {
  return `
    <div class="card">
      <div class="card-head"><h2>Risk overview</h2>${statusBadgeHtml(status)}</div>
      ${
        analyzed
          ? gaugeHtml(topScore, topLevel)
          : `<div class="empty-state">${ICONS.clock}<div>Not analyzed yet — run AI analysis to surface risks, deadlines, and compliance.</div></div>`
      }
    </div>`;
}

export function riskFindingsSectionHtml(risks, clauseById) {
  return `
    <div class="card">
      <div class="card-head"><h2>Risk findings</h2><span class="hint">${risks.length} finding${risks.length === 1 ? "" : "s"}</span></div>
      ${
        risks.length
          ? `<div class="risk-list">${risks.map((r) => riskCardHtml(r, clauseById.get(r.clause_id))).join("")}</div>`
          : emptyStateHtml("No risks recorded yet.")
      }
    </div>`;
}

export function clausesSectionHtml(clauses) {
  return `
    <div class="card">
      <div class="card-head"><h2>Clauses</h2><span class="hint">${clauses.length} extracted</span></div>
      ${
        clauses.length
          ? `<div class="clause-list">${clauses.map(clauseItemHtml).join("")}</div>`
          : emptyStateHtml("No clauses extracted yet.")
      }
    </div>`;
}

export function complianceSectionHtml(compliance) {
  return `
    <div class="card">
      <div class="card-head"><h2>Compliance</h2>${compliance ? `<span class="check-score">${compliance.score}%</span>` : ""}</div>
      ${
        compliance
          ? `<div class="check-list">${compliance.results.map(checkItemHtml).join("")}</div>`
          : emptyStateHtml("Run AI analysis to check compliance.")
      }
    </div>`;
}

export function deadlinesSectionHtml(deadlines) {
  return `
    <div class="card">
      <div class="card-head"><h2>Deadlines</h2></div>
      ${deadlines.length ? `<div class="deadline-list">${deadlines.map((d) => deadlineItemHtml(d)).join("")}</div>` : emptyStateHtml("No deadlines extracted yet.")}
    </div>`;
}

export function reviewSectionHtml(contract) {
  return `
    <div class="card">
      <div class="card-head"><h2>Review decision</h2></div>
      <p style="font-size:13px;color:var(--text-secondary);margin:0 0 14px;">
        The AI recommends; this contract is only approved or rejected by a human review.
      </p>
      ${reviewDecisionHtml(contract)}
    </div>`;
}
