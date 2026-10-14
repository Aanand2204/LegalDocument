// Highlights connected edges and neighbor nodes on hover or selection.
export function highlightNeighbors(node, nodes, edges, svg) {
  svg.classList.add("has-focus");
  const connectedNodeIds = new Set([node.id]);
  const connectedEdgeIds = new Set();

  edges.forEach((e) => {
    if (e.source === node.id || e.target === node.id) {
      connectedEdgeIds.add(e.id);
      connectedNodeIds.add(e.source);
      connectedNodeIds.add(e.target);
    }
  });

  nodes.forEach((n) => {
    const el = svg.getElementById(`node-${n.id}`);
    if (el) el.classList.toggle("highlighted", connectedNodeIds.has(n.id));
  });

  edges.forEach((e) => {
    const el = svg.getElementById(`edge-${e.id}`);
    if (el) el.classList.toggle("highlighted", connectedEdgeIds.has(e.id));
  });
}

// Clears active node highlights or resets them to the currently selected node.
export function clearHighlights(svg, selectedNode, highlightFn) {
  if (!selectedNode) {
    svg.classList.remove("has-focus");
    svg.querySelectorAll(".highlighted").forEach((el) => el.classList.remove("highlighted"));
  } else {
    highlightFn(selectedNode);
  }
}

// Filters visible nodes and edges based on type chips and query string.
export function applyFilterAndSearch({ nodes, edges, activeFilter, activeSearch, svg, onReheat }) {
  const q = activeSearch.trim().toLowerCase();

  nodes.forEach((n) => {
    let matchesType = true;
    if (activeFilter === "all") matchesType = true;
    else if (activeFilter === "high-risk") matchesType = n.type === "risk" && (n.risk_level === "CRITICAL" || (n.risk_score || 0) >= 61);
    else matchesType = n.type === activeFilter;

    let matchesSearch = true;
    if (q) {
      const textToSearch = [
        n.label,
        n.sublabel,
        n.category,
        n.details ? n.details.text || "" : "",
        n.details ? n.details.reason || "" : "",
      ].join(" ").toLowerCase();
      matchesSearch = textToSearch.includes(q);
    }

    n.visible = matchesType && matchesSearch;
    const el = svg.getElementById(`node-${n.id}`);
    if (el) el.style.display = n.visible ? "" : "none";
  });

  edges.forEach((e) => {
    e.visible = e.sourceNode.visible && e.targetNode.visible;
    const el = svg.getElementById(`edge-${e.id}`);
    if (el) el.style.display = e.visible ? "" : "none";
  });

  if (onReheat) onReheat();
}
