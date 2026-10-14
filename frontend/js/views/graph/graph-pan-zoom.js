// Manages SVG viewport pan, drag, wheel zoom, and fit-to-view transforms.
export function setupPanZoom({ svg, container, getNodes, getDimensions, onDeselect, onDragNode, onEndDragNode }) {
  let panX = 0;
  let panY = 0;
  let zoom = 1;
  let isPanning = false;
  let startPanX = 0;
  let startPanY = 0;

  function updateTransform() {
    const vp = svg.getElementById("viewport");
    if (vp) vp.setAttribute("transform", `translate(${panX}, ${panY}) scale(${zoom})`);
  }

  function fitView() {
    const visibleNodes = getNodes().filter((n) => n.visible);
    if (!visibleNodes.length) return;
    const { width, height } = getDimensions();

    let minX = Infinity;
    let minY = Infinity;
    let maxX = -Infinity;
    let maxY = -Infinity;

    visibleNodes.forEach((n) => {
      minX = Math.min(minX, n.x - n.radius);
      maxX = Math.max(maxX, n.x + n.radius);
      minY = Math.min(minY, n.y - n.radius);
      maxY = Math.max(maxY, n.y + n.radius);
    });

    const graphWidth = maxX - minX || 1;
    const graphHeight = maxY - minY || 1;
    const padding = 70;
    const scaleX = (width - padding * 2) / graphWidth;
    const scaleY = (height - padding * 2) / graphHeight;
    const targetZoom = Math.min(Math.max(Math.min(scaleX, scaleY), 0.4), 1.4);

    panX = (width - graphWidth * targetZoom) / 2 - minX * targetZoom;
    panY = (height - graphHeight * targetZoom) / 2 - minY * targetZoom;
    zoom = targetZoom;
    updateTransform();
  }

  svg.addEventListener("mousedown", (e) => {
    if (e.target.closest(".graph-node")) return;
    isPanning = true;
    startPanX = e.clientX - panX;
    startPanY = e.clientY - panY;
    if (onDeselect) onDeselect();
  });

  window.addEventListener("mousemove", (e) => {
    if (onDragNode && onDragNode(e, panX, panY, zoom)) return;
    if (isPanning) {
      panX = e.clientX - startPanX;
      panY = e.clientY - startPanY;
      updateTransform();
    }
  });

  window.addEventListener("mouseup", () => {
    isPanning = false;
    if (onEndDragNode) onEndDragNode();
  });

  svg.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      const rect = svg.getBoundingClientRect();
      const mouseX = e.clientX - rect.left;
      const mouseY = e.clientY - rect.top;
      const zoomFactor = e.deltaY < 0 ? 1.12 : 0.89;
      const newZoom = Math.min(Math.max(zoom * zoomFactor, 0.25), 3.0);
      panX = mouseX - (mouseX - panX) * (newZoom / zoom);
      panY = mouseY - (mouseY - panY) * (newZoom / zoom);
      zoom = newZoom;
      updateTransform();
    },
    { passive: false }
  );

  return {
    fitView,
    updateTransform,
    zoomIn: () => {
      zoom = Math.min(zoom * 1.25, 3.0);
      updateTransform();
    },
    zoomOut: () => {
      zoom = Math.max(zoom * 0.8, 0.25);
      updateTransform();
    },
  };
}
