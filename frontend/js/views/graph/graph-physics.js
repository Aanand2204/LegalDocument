// Manages force-directed physics layout simulation and tick loop.
export function createSimulation(getNodes, getEdges, getDimensions, onUpdatePositions) {
  let alpha = 1.0;
  let isActive = true;
  let animId = null;
  let draggedNode = null;

  function tick() {
    if (!isActive || alpha < 0.005) {
      if (isActive && alpha < 0.005) alpha = 0;
      return;
    }

    const nodes = getNodes().filter((n) => n.visible);
    const edges = getEdges().filter((e) => e.visible);
    const { width, height } = getDimensions();

    // 1. Repulsion between visible node pairs
    for (let i = 0; i < nodes.length; i++) {
      const n1 = nodes[i];
      for (let j = i + 1; j < nodes.length; j++) {
        const n2 = nodes[j];
        const dx = n2.x - n1.x;
        const dy = n2.y - n1.y;
        const distSq = dx * dx + dy * dy + 100;
        const dist = Math.sqrt(distSq);
        const repForce = (5200 * alpha) / distSq;
        const fx = (dx / dist) * repForce;
        const fy = (dy / dist) * repForce;
        n1.vx -= fx;
        n1.vy -= fy;
        n2.vx += fx;
        n2.vy += fy;
      }
    }

    // 2. Spring attraction along edges
    edges.forEach((e) => {
      const s = e.sourceNode;
      const t = e.targetNode;
      const dx = t.x - s.x;
      const dy = t.y - s.y;
      const dist = Math.sqrt(dx * dx + dy * dy) || 1;
      let targetLength = 160;
      if (e.type === "risk") targetLength = 110;
      else if (e.type === "cross_clause") targetLength = 220;
      else if (e.type === "agent_flow") targetLength = 150;

      const displacement = dist - targetLength;
      const springForce = displacement * 0.035 * alpha;
      const fx = (dx / dist) * springForce;
      const fy = (dy / dist) * springForce;
      s.vx += fx;
      s.vy += fy;
      t.vx -= fx;
      t.vy -= fy;
    });

    // 3. Centering force & velocity damping
    const cx = width / 2;
    const cy = height / 2;
    nodes.forEach((n) => {
      n.vx += (cx - n.x) * 0.012 * alpha;
      n.vy += (cy - n.y) * 0.012 * alpha;
      n.vx *= 0.82;
      n.vy *= 0.82;
      if (n !== draggedNode) {
        n.x += n.vx;
        n.y += n.vy;
      }
    });

    onUpdatePositions();
    alpha *= 0.985;
  }

  function loop() {
    tick();
    animId = requestAnimationFrame(loop);
  }

  return {
    start: () => {
      if (!animId) loop();
    },
    stop: () => {
      if (animId) cancelAnimationFrame(animId);
      animId = null;
    },
    wake: (val = 0.35) => {
      alpha = val;
    },
    setDraggedNode: (node) => {
      draggedNode = node;
    },
    setActive: (flag) => {
      isActive = flag;
    },
    isActive: () => isActive,
  };
}
