import { api } from "../api.js";
import { escapeHtml, formatDate } from "../format.js";
import { view, handleViewError } from "../view-helpers.js";
import { openChoiceModal } from "../modal.js";
import {
  riskOverviewSectionHtml,
  riskFindingsSectionHtml,
  clausesSectionHtml,
  complianceSectionHtml,
  deadlinesSectionHtml,
  reviewSectionHtml,
} from "./contract-detail-sections.js";
import { wireDetailActions } from "./contract-detail-actions.js";

// Remembered only for this browser session/page load, not persisted server-side
// until the lawyer actually runs analysis.
const representedPartyByContract = new Map();

export async function renderContractDetail(id) {
  view().innerHTML = `<div class="spinner"></div>`;
  try {
    let contract = await api(`/contracts/${id}`);
    const analyzed = contract.status !== "uploaded";

    if (!analyzed && !(contract.parties || []).length) {
      const detected = await api(`/contracts/${id}/detect-parties`, { method: "POST" }).catch(() => null);
      if (detected) contract = { ...contract, ...detected };
    }

    const [risks, clauses, deadlines] = await Promise.all([
      api(`/contracts/${id}/risks`),
      api(`/contracts/${id}/clauses`),
      api(`/contracts/${id}/deadlines`),
    ]);
    const compliance = analyzed ? await api(`/contracts/${id}/compliance`).catch(() => null) : null;

    const topScore = risks.length ? Math.max(...risks.map((r) => r.risk_score)) : 0;
    const topLevel = risks.length ? risks.reduce((a, b) => (b.risk_score > a.risk_score ? b : a)).risk_level : "LOW";
    const pendingReview = risks.some((r) => r.requires_human_review && !r.human_decision);
    const clauseById = new Map(clauses.map((c) => [c.id, c]));

    const keyDates = [
      contract.effective_date ? `Effective ${formatDate(contract.effective_date)}` : null,
      contract.expiry_date ? `Expires ${formatDate(contract.expiry_date)}` : null,
    ]
      .filter(Boolean)
      .join(" · ");

    const parties = contract.parties || [];
    const representedParty = representedPartyByContract.get(id) || contract.represented_party || null;

    const perspectiveLine = !analyzed && parties.length
      ? `<p data-represented-party>${
          representedParty
            ? `Reviewing on behalf of: <strong>${escapeHtml(representedParty)}</strong> · <a href="#" data-action="change-party">Change</a>`
            : "Select which party you represent to enable analysis."
        }</p>`
      : analyzed && contract.represented_party
        ? `<p>Reviewed on behalf of: <strong>${escapeHtml(contract.represented_party)}</strong></p>`
        : "";

    view().innerHTML = `
      <div class="crumb"><a href="#/contracts">Contracts</a> / ${escapeHtml(contract.contract_number)}</div>
      <div class="page-head">
        <div>
          <h1>${escapeHtml(contract.filename)} ${pendingReview ? '<span class="pulse-dot" title="Needs review"></span>' : ""}</h1>
          <p>${escapeHtml(contract.contract_type || "Unclassified")} · ${parties.join(" & ") || "Parties unknown"}${keyDates ? ` · ${keyDates}` : ""}</p>
          ${perspectiveLine}
        </div>
        <div style="display:flex; gap:8px; align-items:center;">
          <a class="btn btn-ghost" href="#/contracts/${id}/audit">Audit trail</a>
          ${
            analyzed
              ? `<a class="btn btn-ghost" href="#/contracts/${id}/interaction-graph" id="btn-interaction-graph" title="View interactive interaction graph">Interaction graph</a>`
              : `<button class="btn btn-ghost" id="btn-interaction-graph" disabled title="Complete AI analysis to enable interaction graph" style="opacity: 0.5; cursor: not-allowed;">Interaction graph</button>`
          }
          ${!analyzed ? `<button class="btn btn-primary" data-action="analyze" ${representedParty ? "" : "disabled"}>Run AI analysis</button>` : ""}
        </div>
      </div>

      <div class="grid-2">
        <div>
          ${riskOverviewSectionHtml({ analyzed, topScore, topLevel, status: contract.status })}
          ${riskFindingsSectionHtml(risks, clauseById)}
          ${clausesSectionHtml(clauses)}
        </div>
        <div>
          ${complianceSectionHtml(compliance)}
          ${deadlinesSectionHtml(deadlines)}
          ${reviewSectionHtml(contract)}
        </div>
      </div>`;

    wireDetailActions(id, representedParty);

    const changeLink = view().querySelector('[data-action="change-party"]');
    if (changeLink) {
      changeLink.addEventListener("click", async (e) => {
        e.preventDefault();
        const chosen = await promptForParty(id, parties);
        if (chosen) renderContractDetail(id);
      });
    }

    if (!analyzed && parties.length && !representedParty) {
      const chosen = await promptForParty(id, parties);
      if (chosen) renderContractDetail(id);
    }
  } catch (err) {
    handleViewError(err);
  }
}

async function promptForParty(id, parties) {
  const chosen = await openChoiceModal({
    title: "Who do you represent?",
    description: "Risk analysis will focus on the clauses and terms that could disadvantage this party.",
    options: parties,
  });
  if (chosen) representedPartyByContract.set(id, chosen);
  return chosen;
}
