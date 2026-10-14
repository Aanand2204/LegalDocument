const SVG_NS = "http://www.w3.org/2000/svg";

// Creates an individual SVG edge path with appropriate stroke, dash, and marker.
function createEdgeElement(edge) {
  const g = document.createElementNS(SVG_NS, "g");
  g.setAttribute("class", "graph-edge-group");
  g.setAttribute("id", `edge-g-${edge.id}`);
  g.dataset.id = edge.id;

  const path = document.createElementNS(SVG_NS, "path");
  path.setAttribute("class", `graph-edge edge-${edge.type}`);
  path.setAttribute("id", `edge-${edge.id}`);

  let stroke = "#38bdf8";
  let marker = "url(#arrow-default)";
  let strokeDash = "none";
  let strokeWidth = "1.6";

  if (edge.type === "benefit") {
    stroke = "#10b981";
    marker = "url(#arrow-benefit)";
  } else if (edge.type === "risk") {
    stroke = edge.severity === "CRITICAL" ? "#ef4444" : "#f59e0b";
    marker = "url(#arrow-risk)";
    strokeWidth = "2.0";
  } else if (edge.type === "mutual") {
    stroke = "#a78bfa";
    marker = "url(#arrow-mutual)";
  } else if (edge.type === "cross_clause") {
    stroke = "#818cf8";
    strokeDash = "4 4";
    marker = "";
  } else if (edge.type === "agent_flow") {
    stroke = "#2fd9c7";
    marker = "url(#arrow-agent)";
    strokeWidth = "2.4";
  }

  path.setAttribute("stroke", stroke);
  path.setAttribute("stroke-width", strokeWidth);
  path.setAttribute("stroke-opacity", "0.65");
  if (strokeDash !== "none") path.setAttribute("stroke-dasharray", strokeDash);
  if (marker) path.setAttribute("marker-end", marker);

  g.appendChild(path);
  return g;
}

// Clears and populates the edges SVG layer with all active edge paths.
export function renderEdges(edgesLayer, edges) {
  edgesLayer.innerHTML = "";
  edges.forEach((edge) => {
    const el = createEdgeElement(edge);
    edgesLayer.appendChild(el);
  });
}

// Recalculates quadratic curved trajectories for all visible edges.
export function updateEdgePositions(svg, edges) {
  edges.forEach((e) => {
    if (!e.visible) return;
    const path = svg.getElementById(`edge-${e.id}`);
    if (!path) return;

    const sx = e.sourceNode.x;
    const sy = e.sourceNode.y;
    const tx = e.targetNode.x;
    const ty = e.targetNode.y;

    const dx = tx - sx;
    const dy = ty - sy;
    const midX = (sx + tx) / 2;
    const midY = (sy + ty) / 2;
    const curvature = 0.12;
    const cx = midX - dy * curvature;
    const cy = midY + dx * curvature;

    path.setAttribute("d", `M ${sx} ${sy} Q ${cx} ${cy} ${tx} ${ty}`);
  });
}
