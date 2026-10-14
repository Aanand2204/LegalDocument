import { createPartyShape, createClauseShape } from "./graph-node-shapes.js";
import { createRiskShape, createDeadlineShape, createAgentShape } from "./graph-node-shapes-meta.js";

const SVG_NS = "http://www.w3.org/2000/svg";

// Creates an individual node group, invokes its shape builder, and attaches events.
function createNodeElement(node, wireNodeEvents) {
  const g = document.createElementNS(SVG_NS, "g");
  g.setAttribute("class", `graph-node node-${node.type}`);
  g.setAttribute("id", `node-${node.id}`);
  g.dataset.id = node.id;
  g.setAttribute("filter", "url(#shadow)");

  if (node.type === "party") {
    createPartyShape(node, g);
  } else if (node.type === "clause") {
    createClauseShape(node, g);
  } else if (node.type === "risk") {
    createRiskShape(node, g);
  } else if (node.type === "deadline") {
    createDeadlineShape(node, g);
  } else if (node.type === "agent") {
    createAgentShape(node, g);
  }

  if (wireNodeEvents) {
    wireNodeEvents(g, node);
  }
  return g;
}

// Clears and populates the nodes SVG layer with all active node elements.
export function renderNodes(nodesLayer, nodes, wireNodeEvents) {
  nodesLayer.innerHTML = "";
  nodes.forEach((node) => {
    const el = createNodeElement(node, wireNodeEvents);
    nodesLayer.appendChild(el);
  });
}

// Translates rendered SVG nodes to their calculated coordinates.
export function updateNodePositions(svg, nodes) {
  nodes.forEach((n) => {
    if (!n.visible) return;
    const g = svg.getElementById(`node-${n.id}`);
    if (g) {
      g.setAttribute("transform", `translate(${n.x}, ${n.y})`);
    }
  });
}
