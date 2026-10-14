import { api } from "../api.js";
import { ICONS } from "../icons.js";
import { toast } from "../toast.js";
import { openModal } from "../modal.js";
import { contractsTableHtml, emptyStateHtml } from "../components-misc.js";
import { view, ensureContracts, handleViewError, wireContractRows } from "../view-helpers.js";
import { filterBarHtml, applyFilters, wireFilters } from "./contracts-filters.js";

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
  const filtered = applyFilters(allContracts, filters);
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
      ${allContracts.length ? filterBarHtml(allContracts, filters) : ""}
      ${
        filtered.length
          ? contractsTableHtml(filtered)
          : emptyStateHtml(allContracts.length ? "No contracts match the current filters." : "No contracts uploaded yet.")
      }
    </div>`;

  wireContractRows();
  wireDropzone();
  wireClearButton();
  wireFilters(filters, refresh);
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
