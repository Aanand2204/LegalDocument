const SVG_NS = "http://www.w3.org/2000/svg";

// Builds SVG circle, pulsing ring, and role text for party nodes.
export function createPartyShape(node, g) {
  const isClient = node.role === "represented";
  const circle = document.createElementNS(SVG_NS, "circle");
  circle.setAttribute("r", node.radius);
  circle.setAttribute("fill", isClient ? "#0f2e29" : "#1f1b34");
  circle.setAttribute("stroke", isClient ? "var(--accent)" : "#a78bfa");
  circle.setAttribute("stroke-width", isClient ? "2.5" : "1.8");
  g.appendChild(circle);

  if (isClient) {
    const pulseRing = document.createElementNS(SVG_NS, "circle");
    pulseRing.setAttribute("r", node.radius + 6);
    pulseRing.setAttribute("fill", "none");
    pulseRing.setAttribute("stroke", "var(--accent)");
    pulseRing.setAttribute("stroke-width", "1");
    pulseRing.setAttribute("stroke-dasharray", "3 3");
    pulseRing.setAttribute("class", "graph-pulse-ring");
    g.appendChild(pulseRing);
  }

  const icon = document.createElementNS(SVG_NS, "text");
  icon.setAttribute("text-anchor", "middle");
  icon.setAttribute("dy", "-6");
  icon.setAttribute("fill", isClient ? "var(--accent)" : "#c4b5fd");
  icon.setAttribute("font-size", "14px");
  icon.setAttribute("font-weight", "bold");
  icon.textContent = isClient ? "CLIENT" : "PARTY";
  g.appendChild(icon);

  const text = document.createElementNS(SVG_NS, "text");
  text.setAttribute("text-anchor", "middle");
  text.setAttribute("dy", "12");
  text.setAttribute("fill", "#fff");
  text.setAttribute("font-size", "11px");
  text.setAttribute("font-weight", "600");
  text.textContent = node.label.length > 14 ? `${node.label.slice(0, 12)}…` : node.label;
  g.appendChild(text);
}

// Builds SVG rounded rectangle with category dot and labels for clauses.
export function createClauseShape(node, g) {
  const rect = document.createElementNS(SVG_NS, "rect");
  const w = 110;
  const h = 42;
  rect.setAttribute("x", -w / 2);
  rect.setAttribute("y", -h / 2);
  rect.setAttribute("width", w);
  rect.setAttribute("height", h);
  rect.setAttribute("rx", "10");
  rect.setAttribute("fill", "#141822");
  rect.setAttribute("stroke", node.relevance === "high" ? "#38bdf8" : "rgba(255, 255, 255, 0.16)");
  rect.setAttribute("stroke-width", node.relevance === "high" ? "2" : "1.2");
  g.appendChild(rect);

  const catDot = document.createElementNS(SVG_NS, "circle");
  catDot.setAttribute("cx", -w / 2 + 12);
  catDot.setAttribute("cy", 0);
  catDot.setAttribute("r", "4");
  catDot.setAttribute("fill", node.relevance === "high" ? "#38bdf8" : "#94a3b8");
  g.appendChild(catDot);

  const text = document.createElementNS(SVG_NS, "text");
  text.setAttribute("text-anchor", "start");
  text.setAttribute("x", -w / 2 + 22);
  text.setAttribute("dy", "-2");
  text.setAttribute("fill", "#f8fafc");
  text.setAttribute("font-size", "10.5px");
  text.setAttribute("font-weight", "600");
  text.textContent = node.label.length > 12 ? `${node.label.slice(0, 11)}…` : node.label;
  g.appendChild(text);

  const sub = document.createElementNS(SVG_NS, "text");
  sub.setAttribute("text-anchor", "start");
  sub.setAttribute("x", -w / 2 + 22);
  sub.setAttribute("dy", "12");
  sub.setAttribute("fill", "var(--text-muted)");
  sub.setAttribute("font-size", "9px");
  sub.textContent = node.sublabel || "Clause";
  g.appendChild(sub);
}
