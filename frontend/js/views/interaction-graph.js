import { api } from "../api.js";
import { view, handleViewError } from "../view-helpers.js";
import { graphUnavailableHtml, graphPageHeadHtml, graphMetricsRibbonHtml, graphContainerHtml } from "./graph/graph-html.js";
import { createObligationsData, createPipelineData } from "./graph/graph-data.js";
import { setupSvgDefs } from "./graph/graph-svg-defs.js";
import { renderNodes, updateNodePositions } from "./graph/graph-render-nodes.js";
import { renderEdges, updateEdgePositions } from "./graph/graph-render-edges.js";
import { createSimulation } from "./graph/graph-physics.js";
import { setupPanZoom } from "./graph/graph-pan-zoom.js";
import { highlightNeighbors, clearHighlights, applyFilterAndSearch } from "./graph/graph-highlight.js";
import { setupInspector } from "./graph/graph-inspector.js";
import { bindToolbarEvents } from "./graph/graph-toolbar-events.js";

// Renders the main interaction graph view or displays an analysis required fallback.
export async function renderInteractionGraph(id) {
  view().innerHTML = `<div class="spinner"></div>`;
  try {
    const contract = await api(`/contracts/${id}`);
    if (contract.status === "uploaded") {
      view().innerHTML = graphUnavailableHtml(contract);
      return;
    }
    const graphData = await api(`/contracts/${id}/interaction-graph`);
    view().className = "view view-graph-layout";
    view().innerHTML = graphPageHeadHtml(contract, graphData.stats) + graphMetricsRibbonHtml(graphData.stats) + graphContainerHtml();
    initInteractiveGraph(contract, graphData);
  } catch (err) {
    handleViewError(err);
  }
}

// Initializes SVG canvas, layout simulation, pan-zoom, filters, and inspector drawer.
function initInteractiveGraph(contract, graphData) {
  const container = document.getElementById("graph-container");
  const svg = document.getElementById("graph-svg");
  let currentMode = "obligations";
  let activeFilter = "all";
  let activeSearch = "";
  let selectedNode = null;
  let draggedNode = null;
  let hasMoved = false;

  let width = container.clientWidth || 960;
  let height = container.clientHeight || 640;
  let nodes = [];
  let edges = [];
  let nodeMap = new Map();

  function updatePositions() {
    updateEdgePositions(svg, edges);
    updateNodePositions(svg, nodes);
  }

  const sim = createSimulation(() => nodes, () => edges, () => ({ width, height }), updatePositions);
  const inspector = setupInspector({
    inspectorEl: document.getElementById("graph-inspector"),
    titleEl: document.getElementById("inspector-title"),
    subtitleEl: document.getElementById("inspector-subtitle"),
    bodyEl: document.getElementById("inspector-body"),
    closeBtn: document.getElementById("inspector-close"),
    getNodeMap: () => nodeMap,
    onSelectNode: (n) => selectNode(n),
    onDeselectNode: () => deselectNode(),
  });

  function selectNode(node) {
    selectedNode = node;
    svg.querySelectorAll(".selected").forEach((el) => el.classList.remove("selected"));
    svg.getElementById(`node-${node.id}`)?.classList.add("selected");
    highlightNeighbors(node, nodes, edges, svg);
    inspector.openInspector(node, nodes, edges);
  }

  function deselectNode() {
    selectedNode = null;
    svg.querySelectorAll(".selected").forEach((el) => el.classList.remove("selected"));
    inspector.closeInspector();
    clearHighlights(svg, selectedNode, (n) => highlightNeighbors(n, nodes, edges, svg));
  }

  function wireNodeEvents(element, node) {
    element.addEventListener("mouseenter", () => {
      if (!draggedNode) highlightNeighbors(node, nodes, edges, svg);
    });
    element.addEventListener("mouseleave", () => {
      if (!draggedNode) clearHighlights(svg, selectedNode, (n) => highlightNeighbors(n, nodes, edges, svg));
    });
    element.addEventListener("mousedown", (e) => {
      e.stopPropagation();
      draggedNode = node;
      hasMoved = false;
      sim.setDraggedNode(node);
      sim.wake(0.35);
    });
    element.addEventListener("click", (e) => {
      e.stopPropagation();
      if (!hasMoved) selectNode(node);
    });
  }

  function loadData(mode = currentMode) {
    const data = mode === "pipeline" ? createPipelineData(graphData, width, height) : createObligationsData(graphData, width, height);
    nodes = data.nodes;
    edges = data.edges;
    nodeMap = data.nodeMap;
    renderEdges(svg.getElementById("edges-layer"), edges);
    renderNodes(svg.getElementById("nodes-layer"), nodes, wireNodeEvents);
    sim.wake(1.0);
  }

  const panZoom = setupPanZoom({
    svg, container, getNodes: () => nodes, getDimensions: () => ({ width, height }),
    onDeselect: () => deselectNode(),
    onDragNode: (e, panX, panY, zoom) => {
      if (!draggedNode) return false;
      hasMoved = true;
      const rect = svg.getBoundingClientRect();
      draggedNode.x = (e.clientX - rect.left - panX) / zoom;
      draggedNode.y = (e.clientY - rect.top - panY) / zoom;
      draggedNode.vx = 0;
      draggedNode.vy = 0;
      updatePositions();
      return true;
    },
    onEndDragNode: () => {
      draggedNode = null;
      sim.setDraggedNode(null);
    },
  });

  bindToolbarEvents({
    sim, panZoom, loadData, deselectNode,
    applyActiveFilters: (search, filter) => {
      if (search !== null) activeSearch = search;
      if (filter !== null) activeFilter = filter;
      applyFilterAndSearch({ nodes, edges, activeFilter, activeSearch, svg, onReheat: () => sim.wake(0.25) });
    },
    onModeChange: (m) => { currentMode = m; },
  });

  new ResizeObserver(() => { width = container.clientWidth; height = container.clientHeight; }).observe(container);
  setupSvgDefs(svg);
  loadData(currentMode);
  panZoom.fitView();
  sim.start();
}
