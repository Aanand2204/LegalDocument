// Computes initial positions and maps for entity and obligations view.
export function createObligationsData(graphData, width, height) {
  const nodes = graphData.nodes.map((n, i) => {
    const isClient = n.type === "party" && n.role === "represented";
    const isCounter = n.type === "party" && n.role !== "represented";
    let x = width / 2;
    let y = height / 2;

    if (isClient) {
      x = width * 0.28;
      y = height * 0.45;
    } else if (isCounter) {
      x = width * 0.72;
      y = height * 0.45;
    } else if (n.type === "clause") {
      const angle = (i / Math.max(graphData.nodes.length, 1)) * 2 * Math.PI;
      x = width / 2 + Math.cos(angle) * (Math.min(width, height) * 0.32);
      y = height / 2 + Math.sin(angle) * (Math.min(width, height) * 0.32);
    } else if (n.type === "risk") {
      x = width / 2 + (Math.random() - 0.5) * 350;
      y = height * 0.75 + (Math.random() - 0.5) * 80;
    } else {
      x = width / 2 + (Math.random() - 0.5) * 350;
      y = height * 0.18 + (Math.random() - 0.5) * 80;
    }

    const radius = n.type === "party" ? 38 : n.type === "clause" ? 28 : n.type === "risk" ? 24 : 20;
    return { ...n, x, y, vx: 0, vy: 0, radius, visible: true };
  });

  const nodeMap = new Map(nodes.map((n) => [n.id, n]));
  const edges = graphData.edges
    .map((e) => {
      const sourceNode = nodeMap.get(e.source);
      const targetNode = nodeMap.get(e.target);
      if (!sourceNode || !targetNode) return null;
      return { ...e, sourceNode, targetNode, visible: true };
    })
    .filter(Boolean);

  const edgeMap = new Map(edges.map((e) => [e.id, e]));
  return { nodes, edges, nodeMap, edgeMap };
}

// Computes linear pipeline positions and maps for AI agent workflow view.
export function createPipelineData(graphData, width, height) {
  const pipelineNodes = graphData.agent_workflow?.nodes || [];
  const spacing = width / (pipelineNodes.length + 1);

  const nodes = pipelineNodes.map((p, i) => ({
    id: p.id,
    type: "agent",
    label: p.title,
    sublabel: p.model ? `${p.model} (${p.model_version || "latest"})` : "Engine",
    status: p.status,
    details: p,
    x: spacing * (i + 1),
    y: height / 2,
    vx: 0,
    vy: 0,
    radius: 34,
    visible: true,
  }));

  const nodeMap = new Map(nodes.map((n) => [n.id, n]));
  const edges = (graphData.agent_workflow?.edges || [])
    .map((e) => {
      const sourceNode = nodeMap.get(e.source);
      const targetNode = nodeMap.get(e.target);
      if (!sourceNode || !targetNode) return null;
      return {
        id: e.id,
        source: e.source,
        target: e.target,
        type: "agent_flow",
        label: e.label || "Flow",
        sourceNode,
        targetNode,
        visible: true,
      };
    })
    .filter(Boolean);

  const edgeMap = new Map(edges.map((e) => [e.id, e]));
  return { nodes, edges, nodeMap, edgeMap };
}
