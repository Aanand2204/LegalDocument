// Attaches event listeners for graph toolbar search, filter chips, mode switch, and zoom actions.
export function bindToolbarEvents({ sim, panZoom, loadData, deselectNode, applyActiveFilters, onModeChange }) {
  document.getElementById("graph-search-input")?.addEventListener("input", (e) => {
    applyActiveFilters(e.target.value, null);
  });

  document.querySelectorAll(".graph-chip").forEach((chip) => chip.addEventListener("click", () => {
    document.querySelectorAll(".graph-chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    applyActiveFilters(null, chip.dataset.type);
  }));

  document.querySelectorAll(".graph-mode-btn").forEach((btn) => btn.addEventListener("click", () => {
    const mode = btn.dataset.mode;
    document.querySelectorAll(".graph-mode-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    deselectNode();
    const isPipe = mode === "pipeline";
    const filterGrp = document.getElementById("graph-filter-group");
    const legendEl = document.getElementById("graph-legend");
    if (filterGrp) filterGrp.style.display = isPipe ? "none" : "flex";
    if (legendEl) legendEl.style.display = isPipe ? "none" : "flex";
    onModeChange(mode);
    loadData(mode);
    setTimeout(() => panZoom.fitView(), 150);
  }));

  document.getElementById("btn-zoom-in")?.addEventListener("click", () => panZoom.zoomIn());
  document.getElementById("btn-zoom-out")?.addEventListener("click", () => panZoom.zoomOut());
  document.getElementById("btn-fit-view")?.addEventListener("click", () => panZoom.fitView());
  document.getElementById("btn-reset-layout")?.addEventListener("click", () => {
    loadData();
    setTimeout(() => panZoom.fitView(), 100);
  });
  document.getElementById("btn-toggle-physics")?.addEventListener("click", (e) => {
    sim.setActive(!sim.isActive());
    e.currentTarget.style.color = sim.isActive() ? "var(--text-secondary)" : "var(--status-critical)";
    if (sim.isActive()) sim.wake(0.4);
  });
}
