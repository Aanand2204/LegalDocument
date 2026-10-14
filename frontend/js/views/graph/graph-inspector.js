import { renderRiskInspector, renderPartyInspector } from "./graph-inspector-party-risk.js";
import {
  renderClauseInspector,
  renderDeadlineInspector,
  renderAgentInspector,
} from "./graph-inspector-templates.js";

// Manages the graph inspector drawer opening, content population, and node jump events.
export function setupInspector({ inspectorEl, titleEl, subtitleEl, bodyEl, closeBtn, getNodeMap, onSelectNode, onDeselectNode }) {
  function openInspector(node, allNodes, edges) {
    inspectorEl.style.display = "flex";
    titleEl.textContent = node.label;
    subtitleEl.textContent = node.sublabel || node.type.toUpperCase();

    let html = "";
    if (node.type === "clause") {
      html = renderClauseInspector(node, allNodes);
    } else if (node.type === "risk") {
      html = renderRiskInspector(node);
    } else if (node.type === "party") {
      html = renderPartyInspector(node, edges);
    } else if (node.type === "deadline") {
      html = renderDeadlineInspector(node);
    } else if (node.type === "agent") {
      html = renderAgentInspector(node);
    }

    bodyEl.innerHTML = html;

    bodyEl.querySelectorAll("[data-jump-node]").forEach((item) => {
      item.addEventListener("click", () => {
        const targetId = item.dataset.jumpNode;
        const targetNode = getNodeMap().get(targetId);
        if (targetNode && onSelectNode) {
          onSelectNode(targetNode);
        }
      });
    });
  }

  function closeInspector() {
    inspectorEl.style.display = "none";
  }

  closeBtn.addEventListener("click", () => {
    if (onDeselectNode) onDeselectNode();
  });

  return { openInspector, closeInspector };
}
