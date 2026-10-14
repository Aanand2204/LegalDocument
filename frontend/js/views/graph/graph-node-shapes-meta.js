const SVG_NS = "http://www.w3.org/2000/svg";

// Builds SVG risk badge circle and score indicators.
export function createRiskShape(node, g) {
  const isCrit = node.risk_level === "CRITICAL" || node.risk_score >= 80;
  const circle = document.createElementNS(SVG_NS, "circle");
  circle.setAttribute("r", node.radius);
  circle.setAttribute("fill", isCrit ? "#2d1214" : "#2b1c09");
  circle.setAttribute("stroke", isCrit ? "var(--status-critical)" : "var(--status-warning)");
  circle.setAttribute("stroke-width", "2");
  g.appendChild(circle);

  const score = document.createElementNS(SVG_NS, "text");
  score.setAttribute("text-anchor", "middle");
  score.setAttribute("dy", "-2");
  score.setAttribute("fill", isCrit ? "#ff8c87" : "#fcd068");
  score.setAttribute("font-size", "11px");
  score.setAttribute("font-weight", "bold");
  score.textContent = `${node.risk_score || "!"}`;
  g.appendChild(score);

  const lbl = document.createElementNS(SVG_NS, "text");
  lbl.setAttribute("text-anchor", "middle");
  lbl.setAttribute("dy", "10");
  lbl.setAttribute("fill", "#fff");
  lbl.setAttribute("font-size", "8.5px");
  lbl.textContent = "RISK";
  g.appendChild(lbl);
}

// Builds SVG milestone and deadline badge.
export function createDeadlineShape(node, g) {
  const rect = document.createElementNS(SVG_NS, "rect");
  rect.setAttribute("x", -45);
  rect.setAttribute("y", -17);
  rect.setAttribute("width", 90);
  rect.setAttribute("height", 34);
  rect.setAttribute("rx", "6");
  rect.setAttribute("fill", "#09241b");
  rect.setAttribute("stroke", "#10b981");
  rect.setAttribute("stroke-width", "1.4");
  g.appendChild(rect);

  const text = document.createElementNS(SVG_NS, "text");
  text.setAttribute("text-anchor", "middle");
  text.setAttribute("dy", "3");
  text.setAttribute("fill", "#a7f3d0");
  text.setAttribute("font-size", "9.5px");
  text.setAttribute("font-weight", "600");
  text.textContent = node.label.length > 13 ? `${node.label.slice(0, 11)}…` : node.label;
  g.appendChild(text);
}

// Builds SVG pipeline agent stage card.
export function createAgentShape(node, g) {
  const rect = document.createElementNS(SVG_NS, "rect");
  rect.setAttribute("x", -65);
  rect.setAttribute("y", -25);
  rect.setAttribute("width", 130);
  rect.setAttribute("height", 50);
  rect.setAttribute("rx", "12");
  rect.setAttribute("fill", "#111827");
  rect.setAttribute("stroke", "var(--accent)");
  rect.setAttribute("stroke-width", "1.8");
  g.appendChild(rect);

  const title = document.createElementNS(SVG_NS, "text");
  title.setAttribute("text-anchor", "middle");
  title.setAttribute("dy", "-4");
  title.setAttribute("fill", "#fff");
  title.setAttribute("font-size", "11px");
  title.setAttribute("font-weight", "650");
  title.textContent = node.label.length > 16 ? `${node.label.slice(0, 14)}…` : node.label;
  g.appendChild(title);

  const sub = document.createElementNS(SVG_NS, "text");
  sub.setAttribute("text-anchor", "middle");
  sub.setAttribute("dy", "12");
  sub.setAttribute("fill", "var(--accent)");
  sub.setAttribute("font-size", "9px");
  sub.textContent = node.sublabel || "Completed";
  g.appendChild(sub);
}
