import { badgeHtml, daysUntil, escapeHtml, formatDateTime } from "./format.js";
import { ICONS } from "./icons.js";

export function checkItemHtml(item) {
  return `
    <div class="check-item">
      <span class="check-icon ${item.satisfied ? "pass" : "fail"}">${item.satisfied ? ICONS.check : ICONS.cross}</span>
      <span>${escapeHtml(item.requirement)}</span>
    </div>`;
}

export function reviewDecisionHtml(contract) {
  const review = contract.latest_review;
  const decided = contract.status === "approved" || contract.status === "rejected";

  if (decided && review) {
    return `
      <div class="risk-decision">${contract.status === "approved" ? ICONS.check : ICONS.cross}
        ${contract.status === "approved" ? "Approved" : "Rejected"} by ${escapeHtml(review.lawyer_id)} on ${formatDateTime(review.reviewed_at)}
        ${review.comments ? ` — “${escapeHtml(review.comments)}”` : ""}</div>`;
  }

  return `
    ${
      review && review.decision === "request_changes"
        ? `<p class="hint" style="margin:0 0 10px;">Changes requested by ${escapeHtml(review.lawyer_id)} on ${formatDateTime(review.reviewed_at)}${review.comments ? ` — “${escapeHtml(review.comments)}”` : ""}</p>`
        : ""
    }
    <div style="display:flex; gap:8px; flex-wrap:wrap;">
      <button class="btn btn-good" data-action="review" data-decision="approved">Approve</button>
      <button class="btn btn-danger" data-action="review" data-decision="rejected">Reject</button>
      <button class="btn btn-ghost" data-action="review" data-decision="request_changes">Request changes</button>
    </div>`;
}

export function deadlineItemHtml(d, { showContract = false } = {}) {
  const dt = new Date(d.deadline_date);
  const remaining = daysUntil(d.deadline_date);
  const urgency = remaining < 0 ? "critical" : remaining <= 7 ? "critical" : remaining <= 30 ? "warning" : remaining <= 90 ? "good" : "neutral";
  return `
    <div class="deadline-item">
      <div class="deadline-date">
        ${dt.toLocaleDateString(undefined, { day: "2-digit" })}
        <span>${dt.toLocaleDateString(undefined, { month: "short" })}</span>
      </div>
      <div class="deadline-body">
        <div class="deadline-type">${escapeHtml(d.deadline_type.replaceAll("_", " "))}</div>
        <div class="deadline-meta">
          ${showContract ? `${escapeHtml(d.contract_number ?? "")} · ` : ""}
          ${remaining < 0 ? "Passed" : `${remaining} day${remaining === 1 ? "" : "s"} remaining`}
          ${d.notice_period_days ? ` · ${d.notice_period_days}-day notice` : ""}
        </div>
      </div>
      ${badgeHtml(urgency === "neutral" ? "LOW" : urgency.toUpperCase(), remaining < 0 ? "Passed" : urgency === "critical" ? "Urgent" : urgency === "warning" ? "Soon" : "Upcoming")}
    </div>`;
}

export function timelineItemHtml(entry) {
  const isGovernance = entry.kind === "governance";
  return `
    <div class="timeline-item ${isGovernance ? "governance" : ""}">
      <div class="timeline-time">${formatDateTime(entry.timestamp)}</div>
      <div class="timeline-title">${escapeHtml(entry.title)}</div>
      ${entry.detail ? `<div class="timeline-detail">${escapeHtml(entry.detail)}</div>` : ""}
    </div>`;
}
