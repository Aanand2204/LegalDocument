import { api } from "../api.js";
import { toast } from "../toast.js";
import { openModal } from "../modal.js";
import { view } from "../view-helpers.js";
import { renderContractDetail } from "./contract-detail.js";

export function wireDetailActions(id, representedParty) {
  const root = view();
  const analyzeBtn = root.querySelector('[data-action="analyze"]');
  if (analyzeBtn) {
    analyzeBtn.addEventListener("click", async () => {
      analyzeBtn.disabled = true;
      analyzeBtn.textContent = "Analyzing…";
      try {
        const result = await api(`/contracts/${id}/analyze`, {
          method: "POST",
          body: { represented_party: representedParty || null },
        });
        toast(
          result.requires_human_review ? "Analysis complete — lawyer review required" : "Analysis complete — no review required",
          result.requires_human_review ? "info" : "success"
        );
        renderContractDetail(id);
      } catch (err) {
        toast(err.message, "error");
        analyzeBtn.disabled = false;
        analyzeBtn.textContent = "Run AI analysis";
      }
    });
  }

  root.querySelectorAll('[data-action="approve-risk"], [data-action="reject-risk"]').forEach((btn) => {
    btn.addEventListener("click", async () => {
      const isReject = btn.dataset.action === "reject-risk";
      const outcome = await openModal({
        title: isReject ? "Override this risk finding" : "Confirm this risk finding",
        description: isReject
          ? "Record why this AI-flagged risk does not apply (e.g. covered by a master agreement)."
          : "Record that the AI's risk assessment stands as written.",
        confirmLabel: isReject ? "Override" : "Confirm",
        danger: isReject,
      });
      if (!outcome) return;
      try {
        await api(`/risks/${btn.dataset.id}/${isReject ? "reject" : "approve"}`, {
          method: "POST",
          body: { reason: outcome.reason || null },
        });
        toast("Decision recorded", "success");
        renderContractDetail(id);
      } catch (err) {
        toast(err.message, "error");
      }
    });
  });

  root.querySelectorAll('[data-action="review"]').forEach((btn) => {
    btn.addEventListener("click", async () => {
      const decision = btn.dataset.decision;
      const outcome = await openModal({
        title: decision === "approved" ? "Approve this contract" : decision === "rejected" ? "Reject this contract" : "Request changes",
        description: "This decision — and your reasoning — becomes part of the permanent audit trail.",
        confirmLabel: "Submit decision",
        danger: decision === "rejected",
      });
      if (!outcome) return;
      try {
        await api(`/contracts/${id}/review`, {
          method: "POST",
          body: { decision, comments: outcome.reason || null },
        });
        toast("Review recorded", "success");
        renderContractDetail(id);
      } catch (err) {
        toast(err.message, "error");
      }
    });
  });
}
