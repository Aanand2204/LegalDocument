import { badgeHtml, escapeHtml, levelSlug } from "./format.js";
import { CHEVRON_ICON, ICONS } from "./icons.js";

function evidenceDropdownHtml({ summary, hint, body, note, relevance, benefitedParty }) {
  return `
    <details class="clause-item${relevance ? ` relevance-${relevance}` : ""}">
      <summary>
        <span class="clause-summary-row">
          <span class="risk-card-title">${escapeHtml(summary)}</span>
          ${
            benefitedParty
              ? `<span class="badge badge-benefit"><span class="benefit-label">Benefits:</span> <strong>${escapeHtml(benefitedParty)}</strong></span>`
              : ""
          }
          ${hint ? `<span class="hint">${escapeHtml(hint)}</span>` : ""}
          ${CHEVRON_ICON}
        </span>
        ${note ? `<span class="impact-note">${escapeHtml(note)}</span>` : ""}
      </summary>
      <p class="mono">${escapeHtml(body)}</p>
    </details>`;
}

export function clauseItemHtml(clause) {
  return evidenceDropdownHtml({
    summary: clause.clause_type,
    hint: clause.page_number ? `Page ${clause.page_number}` : "",
    body: clause.clause_text,
    note: clause.impact_note,
    relevance: clause.relevance,
    benefitedParty: clause.benefited_party,
  });
}

export function riskCardHtml(risk, sourceClause) {
  const decided = Boolean(risk.human_decision);
  return `
    <details class="risk-card level-${levelSlug(risk.risk_level)}">
      <summary>
        <span class="risk-card-summary-row">
          <span class="risk-card-title">${escapeHtml(risk.risk_type)}</span>
          ${badgeHtml(risk.risk_level)}
          ${decided ? (risk.human_decision === "CONFIRMED" ? ICONS.check : ICONS.cross) : ""}
          ${CHEVRON_ICON}
        </span>
        <span class="risk-card-preview">${escapeHtml(risk.reason)}</span>
      </summary>
      <div class="risk-card-body">
        <div class="label">Reason</div>
        <p>${escapeHtml(risk.reason)}</p>
        ${
          sourceClause
            ? evidenceDropdownHtml({
                summary: "Read the source clause",
                hint: sourceClause.page_number ? `Page ${sourceClause.page_number}` : "",
                body: sourceClause.clause_text,
              })
            : ""
        }
        <div class="label">AI recommendation</div>
        <p>${escapeHtml(risk.recommendation)}</p>
        ${
          risk.suggested_change
            ? `<div class="label">Suggested change</div>
               <p class="mono suggested-change">${escapeHtml(risk.suggested_change)}</p>
               <p class="suggested-change-note">Starting point only — review and edit before use; nothing is applied to the contract automatically.</p>`
            : ""
        }
        <div class="label">Confidence</div>
        <p class="mono">${Math.round(risk.confidence * 100)}%</p>
        ${
          decided
            ? `<div class="risk-decision">${risk.human_decision === "CONFIRMED" ? ICONS.check : ICONS.cross}
               ${risk.human_decision === "CONFIRMED" ? "Confirmed" : "Overridden"} by ${escapeHtml(risk.reviewed_by)}
               ${risk.human_reason ? ` — “${escapeHtml(risk.human_reason)}”` : ""}</div>`
            : `<div class="risk-card-actions">
                 <button class="btn btn-sm btn-good" data-action="approve-risk" data-id="${risk.id}">Confirm risk</button>
                 <button class="btn btn-sm btn-danger" data-action="reject-risk" data-id="${risk.id}">Override</button>
               </div>`
        }
      </div>
    </details>`;
}
