import { escapeHtml, STATUS_META } from "../format.js";

export function filterBarHtml(allContracts, filters) {
  const types = [...new Set(allContracts.map((c) => c.contract_type).filter(Boolean))].sort();
  const hasActiveFilter = filters.status || filters.type || filters.from || filters.to;
  return `
    <div class="filter-bar">
      <select id="filter-status">
        <option value="">All statuses</option>
        ${Object.entries(STATUS_META)
          .map(([value, { label }]) => `<option value="${value}" ${filters.status === value ? "selected" : ""}>${escapeHtml(label)}</option>`)
          .join("")}
      </select>
      <select id="filter-type">
        <option value="">All types</option>
        ${types
          .map((t) => `<option value="${escapeHtml(t)}" ${filters.type === t ? "selected" : ""}>${escapeHtml(t)}</option>`)
          .join("")}
      </select>
      <label class="filter-date-field">From <input type="date" id="filter-from" value="${filters.from}" /></label>
      <label class="filter-date-field">To <input type="date" id="filter-to" value="${filters.to}" /></label>
      ${hasActiveFilter ? `<button class="btn btn-ghost btn-sm" id="filter-clear">Clear filters</button>` : ""}
    </div>`;
}

export function applyFilters(contracts, filters) {
  return contracts.filter((c) => {
    if (filters.status && c.status !== filters.status) return false;
    if (filters.type && c.contract_type !== filters.type) return false;
    const created = c.created_at ? new Date(c.created_at) : null;
    if (filters.from && (!created || created < new Date(filters.from))) return false;
    if (filters.to && (!created || created > new Date(`${filters.to}T23:59:59`))) return false;
    return true;
  });
}

export function wireFilters(filters, onFilterChange) {
  const bind = (id, field) => {
    const el = document.getElementById(id);
    el?.addEventListener("change", () => {
      filters[field] = el.value;
      onFilterChange();
    });
  };
  bind("filter-status", "status");
  bind("filter-type", "type");
  bind("filter-from", "from");
  bind("filter-to", "to");

  document.getElementById("filter-clear")?.addEventListener("click", () => {
    filters.status = "";
    filters.type = "";
    filters.from = "";
    filters.to = "";
    onFilterChange();
  });
}
