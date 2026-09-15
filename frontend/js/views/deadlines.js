import { api } from "../api.js";
import { ICONS } from "../icons.js";
import { toast } from "../toast.js";
import { deadlineItemHtml } from "../components-lists.js";
import { emptyStateHtml } from "../components-misc.js";
import { view, ensureContracts, handleViewError } from "../view-helpers.js";

export async function renderDeadlines() {
  view().innerHTML = `<div class="spinner"></div>`;
  try {
    const contracts = await ensureContracts();
    const perContract = await Promise.all(
      contracts.map((c) =>
        api(`/contracts/${c.id}/deadlines`)
          .then((rows) => rows.map((d) => ({ ...d, contract_number: c.contract_number })))
          .catch(() => [])
      )
    );
    const all = perContract.flat().sort((a, b) => new Date(a.deadline_date) - new Date(b.deadline_date));

    view().innerHTML = `
      <div class="page-head">
        <div><h1>Deadlines</h1><p>Every renewal, expiry, and notice date across the portfolio.</p></div>
        <button class="btn btn-primary" id="run-check">${ICONS.calendar} Run deadline check</button>
      </div>
      <div class="card">
        ${all.length ? `<div class="deadline-list">${all.map((d) => deadlineItemHtml(d, { showContract: true })).join("")}</div>` : emptyStateHtml("No deadlines extracted yet — analyze a contract first.")}
      </div>`;

    document.getElementById("run-check").addEventListener("click", async (e) => {
      e.target.disabled = true;
      try {
        const alerts = await api("/deadlines/check", { method: "POST" });
        toast(alerts.length ? `${alerts.length} deadline alert${alerts.length === 1 ? "" : "s"} sent` : "No deadlines due — nothing to notify", "success");
      } catch (err) {
        toast(err.message, "error");
      } finally {
        e.target.disabled = false;
      }
    });
  } catch (err) {
    handleViewError(err);
  }
}
