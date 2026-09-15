export function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

export function formatDateTime(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

export function daysUntil(iso) {
  const ms = new Date(iso).setHours(0, 0, 0, 0) - new Date().setHours(0, 0, 0, 0);
  return Math.round(ms / 86400000);
}

export function levelSlug(level) {
  return String(level || "low").toLowerCase();
}

export function badgeHtml(level, label) {
  const slug = levelSlug(level);
  return `<span class="badge badge-${slug}"><span class="dot"></span>${escapeHtml(label ?? level ?? "—")}</span>`;
}

export const STATUS_META = {
  uploaded: { tone: "neutral", label: "Uploaded" },
  analyzing: { tone: "accent", label: "Analyzing…" },
  analyzed: { tone: "good", label: "Analyzed" },
  under_review: { tone: "warning", label: "Needs review" },
  approved: { tone: "good", label: "Approved" },
  rejected: { tone: "critical", label: "Rejected" },
};

export function statusBadgeHtml(status) {
  const { tone, label } = STATUS_META[status] || { tone: "neutral", label: status };
  return badgeHtml(tone, label);
}
