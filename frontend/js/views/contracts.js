import { api } from "../api.js";
import { ICONS } from "../icons.js";
import { toast } from "../toast.js";
import { openModal } from "../modal.js";
import { escapeHtml, STATUS_META } from "../format.js";
import { contractsTableHtml, emptyStateHtml } from "../components-misc.js";
import { view, ensureContracts, handleViewError, wireContractRows } from "../view-helpers.js";

let allContracts = [];
let filters = { status: "", type: "", from: "", to: "" };

export async function renderContracts() {
  view().innerHTML = `<div class="spinner"></div>`;
  try {
    allContracts = await ensureContracts(true);
    filters = { status: "", type: "", from: "", to: "" };
    refresh();
  } catch (err) {
    handleViewError(err);
  }
}

function refresh() {
  const filtered = applyFilters(allContracts);
  view().innerHTML = `
    <div class="page-head">
      <div><h1>Contracts</h1><p>${allContracts.length} contract${allContracts.length === 1 ? "" : "s"} on file.</p></div>
      ${allContracts.length ? `<button class="btn btn-danger" data-action="clear-all">Clear all contracts</button>` : ""}
    </div>
    <div class="card">
      <div class="card-head"><h2>Upload a new contract</h2></div>
      <label class="dropzone" id="dropzone">
        <div class="dropzone-icon">${ICONS.upload}</div>
        <div><strong>Drop a PDF or DOCX here</strong>, or click to browse</div>
        <input type="file" id="file-input" accept=".pdf,.docx" />
      </label>
    </div>
    <div class="card">
      <div class="card-head"><h2>All contracts</h2><span class="hint">${filtered.length} shown</span></div>
      ${allContracts.length ? filterBarHtml() : ""}
      ${
        filtered.length
          ? contractsTableHtml(filtered)
          : emptyStateHtml(allContracts.length ? "No contracts match the current filters." : "No contracts uploaded yet.")
      }
    </div>`;

  wireContractRows();
  wireDropzone();
  wireClearButton();
  wireFilters();
}

function filterBarHtml() {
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

function applyFilters(contracts) {
  return contracts.filter((c) => {
    if (filters.status && c.status !== filters.status) return false;
    if (filters.type && c.contract_type !== filters.type) return false;
    const created = c.created_at ? new Date(c.created_at) : null;
    if (filters.from && (!created || created < new Date(filters.from))) return false;
    if (filters.to && (!created || created > new Date(`${filters.to}T23:59:59`))) return false;
    return true;
  });
}

function wireFilters() {
  const bind = (id, field) => {
    const el = document.getElementById(id);
    el?.addEventListener("change", () => {
      filters[field] = el.value;
      refresh();
    });
  };
  bind("filter-status", "status");
  bind("filter-type", "type");
  bind("filter-from", "from");
  bind("filter-to", "to");

  document.getElementById("filter-clear")?.addEventListener("click", () => {
    filters = { status: "", type: "", from: "", to: "" };
    refresh();
  });
}

function wireClearButton() {
  const btn = document.querySelector('[data-action="clear-all"]');
  if (!btn) return;
  btn.addEventListener("click", async () => {
    const outcome = await openModal({
      title: "Clear all contracts?",
      description: `This permanently deletes all ${allContracts.length} contract${allContracts.length === 1 ? "" : "s"} — documents, clauses, risks, deadlines, and reviews. This cannot be undone.`,
      confirmLabel: "Delete everything",
      danger: true,
    });
    if (!outcome) return;
    try {
      const result = await api("/contracts", { method: "DELETE" });
      toast(`Cleared ${result.deleted} contract${result.deleted === 1 ? "" : "s"}`, "success");
      allContracts = await ensureContracts(true);
      filters = { status: "", type: "", from: "", to: "" };
      refresh();
    } catch (err) {
      toast(err.message, "error");
    }
  });
}

function wireDropzone() {
  const zone = document.getElementById("dropzone");
  const input = document.getElementById("file-input");
  if (!zone || !input) return;

  zone.addEventListener("click", (e) => {
    if (e.target !== input) input.click();
  });
  input.addEventListener("change", () => {
    if (input.files[0]) uploadFile(input.files[0]);
  });
  ["dragenter", "dragover"].forEach((evt) =>
    zone.addEventListener(evt, (e) => {
      e.preventDefault();
      zone.classList.add("drag");
    })
  );
  ["dragleave", "drop"].forEach((evt) =>
    zone.addEventListener(evt, (e) => {
      e.preventDefault();
      zone.classList.remove("drag");
    })
  );
  zone.addEventListener("drop", (e) => {
    const file = e.dataTransfer.files[0];
    if (file) uploadFile(file);
  });
}

async function uploadFile(file) {
  const form = new FormData();
  form.append("file", file);
  try {
    const contract = await api("/contracts/upload", { method: "POST", body: form, isForm: true });
    toast(`Uploaded ${contract.filename}`, "success");
    await ensureContracts(true);
    location.hash = `#/contracts/${contract.id}`;
  } catch (err) {
    toast(err.message, "error");
  }
}
