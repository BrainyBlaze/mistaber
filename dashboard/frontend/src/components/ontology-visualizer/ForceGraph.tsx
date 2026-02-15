import { useRef, useEffect, useCallback } from "react";
import * as d3 from "d3";
import type {
  GraphNode,
  GraphLink,
  ForceGraphData,
  SelectedElement,
} from "./types";
import { EDGE_STYLES } from "./visualVocabulary";

interface ForceGraphProps {
  data: ForceGraphData;
  width: number;
  height: number;
  selectedId: string | null;
  onSelect: (element: SelectedElement) => void;
  domainFilter: Set<string>;
  searchQuery: string;
}

export function ForceGraph({
  data,
  width,
  height,
  selectedId,
  onSelect,
  domainFilter,
  searchQuery,
}: ForceGraphProps) {
  const svgRef = useRef<SVGSVGElement>(null);
  const simulationRef = useRef<d3.Simulation<GraphNode, GraphLink> | null>(
    null,
  );

  // Refs so D3 closures always read the latest values without triggering rebuilds
  const onSelectRef = useRef(onSelect);
  onSelectRef.current = onSelect;
  const selectedIdRef = useRef(selectedId);
  selectedIdRef.current = selectedId;

  // Filter nodes based on domain filter and search
  const filteredData = useCallback((): ForceGraphData => {
    const search = searchQuery.trim().toLowerCase();
    const filteredNodes = data.nodes.filter((n) => {
      // Domain filter: sorts check their domain
      if (n.nodeType === "sort" && n.domain && !domainFilter.has(n.domain))
        return false;
      // Node type filter: predicate, world, enum each have their own toggle
      if (n.nodeType === "predicate" && !domainFilter.has("predicate"))
        return false;
      if (n.nodeType === "world" && !domainFilter.has("world")) return false;
      if (n.nodeType === "enum" && !domainFilter.has("enum")) return false;
      // Search filter
      if (search && !n.label.toLowerCase().includes(search)) return false;
      return true;
    });

    const nodeIds = new Set(filteredNodes.map((n) => n.id));
    const filteredLinks = data.links.filter((l) => {
      const sourceId = typeof l.source === "string" ? l.source : l.source.id;
      const targetId = typeof l.target === "string" ? l.target : l.target.id;
      return nodeIds.has(sourceId) && nodeIds.has(targetId);
    });

    return { nodes: filteredNodes, links: filteredLinks };
  }, [data, domainFilter, searchQuery]);

  // Main effect: build simulation + SVG elements.
  // Does NOT depend on selectedId or onSelect — those use refs.
  useEffect(() => {
    if (!svgRef.current || width === 0 || height === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const { nodes, links } = filteredData();
    if (nodes.length === 0) return;

    // Track whether user has interacted (drag/pan) to prevent auto-fit after interactions
    let hasUserInteracted = false;
    let isPanning = false;

    // Container group for zoom/pan
    const g = svg.append("g");

    // Zoom behavior
    const zoom = d3
      .zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.05, 6])
      .on("start", () => {
        isPanning = true;
      })
      .on("zoom", (event) => {
        g.attr("transform", event.transform);
      })
      .on("end", () => {
        // Defer clearing isPanning so click handler can check it
        setTimeout(() => {
          isPanning = false;
        }, 0);
      });
    svg.call(zoom);

    // Arrow marker for directed edges
    svg
      .append("defs")
      .append("marker")
      .attr("id", "arrowhead")
      .attr("viewBox", "0 -5 10 10")
      .attr("refX", 15)
      .attr("refY", 0)
      .attr("markerWidth", 6)
      .attr("markerHeight", 6)
      .attr("orient", "auto")
      .append("path")
      .attr("d", "M0,-5L10,0L0,5")
      .attr("fill", "#888");

    // Scale forces relative to the smaller viewport dimension so the layout
    // stays compact even with many nodes in a small panel.
    const span = Math.min(width, height);
    const charge = -span * 0.12; // ~-26 for 219px height
    const linkDist = Math.max(15, span * 0.12); // ~26

    // Force simulation
    const simulation = d3
      .forceSimulation<GraphNode>(nodes)
      .force(
        "link",
        d3
          .forceLink<GraphNode, GraphLink>(links)
          .id((d) => d.id)
          .distance(linkDist),
      )
      .force("charge", d3.forceManyBody().strength(charge))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force(
        "collide",
        d3.forceCollide<GraphNode>().radius((d) => d.radius + 2),
      )
      // Pull stray nodes toward center so disconnected sub-graphs don't fly away
      .force("x", d3.forceX(width / 2).strength(0.05))
      .force("y", d3.forceY(height / 2).strength(0.05));

    simulationRef.current = simulation;

    // Draw edges
    const link = g
      .append("g")
      .selectAll("line")
      .data(links)
      .join("line")
      .attr("stroke", (d) => EDGE_STYLES[d.edgeType]?.stroke ?? "#888")
      .attr("stroke-width", (d) => EDGE_STYLES[d.edgeType]?.strokeWidth ?? 1)
      .attr("stroke-dasharray", (d) => EDGE_STYLES[d.edgeType]?.dasharray ?? "")
      .attr("stroke-opacity", (d) => EDGE_STYLES[d.edgeType]?.opacity ?? 0.5)
      .attr("marker-end", (d) =>
        d.edgeType === "predicate" || d.edgeType === "accessible"
          ? "url(#arrowhead)"
          : "",
      );

    // Draw nodes
    const node = g
      .append("g")
      .attr("class", "nodes")
      .selectAll<SVGGElement, GraphNode>("g")
      .data(nodes)
      .join("g")
      .attr("cursor", "pointer");

    // Node shapes
    node.each(function (d) {
      const el = d3.select(this);
      if (d.nodeType === "predicate") {
        // Rhombus (rotated square)
        const size = d.radius * 1.4;
        el.append("rect")
          .attr("width", size)
          .attr("height", size)
          .attr("x", -size / 2)
          .attr("y", -size / 2)
          .attr("transform", "rotate(45)")
          .attr("fill", d.color)
          .attr("stroke", "#fff")
          .attr("stroke-width", 1.5)
          .attr("rx", 2);
      } else if (d.nodeType === "world") {
        // Hexagon for worlds
        const r = d.radius;
        const hexPoints = Array.from({ length: 6 }, (_, i) => {
          const angle = (Math.PI / 3) * i - Math.PI / 6;
          return `${r * Math.cos(angle)},${r * Math.sin(angle)}`;
        }).join(" ");
        el.append("polygon")
          .attr("points", hexPoints)
          .attr("fill", d.color)
          .attr("stroke", "#fff")
          .attr("stroke-width", 1.5);
      } else {
        // Circle for sorts and enums
        el.append("circle")
          .attr("r", d.radius)
          .attr("fill", d.color)
          .attr("stroke", "#fff")
          .attr("stroke-width", 1.5);
      }
    });

    // Node labels
    node
      .append("text")
      .text((d) => d.label)
      .attr("text-anchor", "middle")
      .attr("dy", (d) => d.radius + 10)
      .attr("font-size", (d) => (d.nodeType === "enum" ? "9px" : "11px"))
      .attr("fill", "currentColor")
      .attr("class", "select-none pointer-events-none");

    // Tooltip element (positioned absolute via CSS)
    const tooltip = d3
      .select(svgRef.current!.parentElement!)
      .selectAll<HTMLDivElement, unknown>(".graph-tooltip")
      .data([null])
      .join("div")
      .attr("class", "graph-tooltip")
      .style("position", "absolute")
      .style("pointer-events", "none")
      .style("background", "hsl(var(--popover))")
      .style("color", "hsl(var(--popover-foreground))")
      .style("border", "1px solid hsl(var(--border))")
      .style("border-radius", "6px")
      .style("padding", "6px 10px")
      .style("font-size", "12px")
      .style("max-width", "240px")
      .style("z-index", "50")
      .style("opacity", "0")
      .style("transition", "opacity 0.15s");

    // Click handler — reads from ref so it always has the latest callback
    node.on("click", (event, d) => {
      event.stopPropagation();
      if (d.sortData) onSelectRef.current({ type: "sort", data: d.sortData });
      else if (d.predicateData)
        onSelectRef.current({ type: "predicate", data: d.predicateData });
      else if (d.enumData)
        onSelectRef.current({ type: "enum", data: d.enumData });
      else if (d.worldData)
        onSelectRef.current({ type: "world", data: d.worldData });
    });

    // Hover: highlight neighbors + show tooltip
    node.on("mouseenter", (event, d) => {
      // Show tooltip with encoding note if available
      const note =
        d.sortData?.encodingNote ??
        d.predicateData?.encodingNote ??
        d.worldData?.encodingNote;
      const hebrew = d.predicateData?.hebrew;
      if (note || hebrew) {
        tooltip.selectAll("*").remove();
        tooltip.text("");
        tooltip.append("strong").text(d.label);
        if (hebrew)
          tooltip
            .append("span")
            .style("opacity", "0.7")
            .text(` (${hebrew})`);
        if (note) {
          tooltip.append("br");
          tooltip
            .append("span")
            .style("opacity", "0.8")
            .style("font-style", "italic")
            .text(note);
        }
        tooltip
          .style("left", `${event.offsetX + 12}px`)
          .style("top", `${event.offsetY - 10}px`)
          .style("opacity", "1");
      }
      const connectedIds = new Set<string>();
      connectedIds.add(d.id);
      links.forEach((l) => {
        const sid =
          typeof l.source === "string" ? l.source : (l.source as GraphNode).id;
        const tid =
          typeof l.target === "string" ? l.target : (l.target as GraphNode).id;
        if (sid === d.id) connectedIds.add(tid);
        if (tid === d.id) connectedIds.add(sid);
      });
      node.style("opacity", (n) => (connectedIds.has(n.id) ? 1 : 0.15));
      link.style("stroke-opacity", (l) => {
        const sid =
          typeof l.source === "string" ? l.source : (l.source as GraphNode).id;
        const tid =
          typeof l.target === "string" ? l.target : (l.target as GraphNode).id;
        return sid === d.id || tid === d.id ? 0.8 : 0.05;
      });
    });

    node.on("mouseleave", () => {
      node.style("opacity", 1);
      link.style(
        "stroke-opacity",
        (d) => EDGE_STYLES[d.edgeType]?.opacity ?? 0.5,
      );
      tooltip.style("opacity", "0");
    });

    // Click background to deselect (but not during pan)
    svg.on("click", () => {
      if (!isPanning) onSelectRef.current(null);
    });

    // Drag behavior
    const drag = d3
      .drag<SVGGElement, GraphNode>()
      .on("start", (event, d) => {
        hasUserInteracted = true;
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
      })
      .on("drag", (event, d) => {
        d.fx = event.x;
        d.fy = event.y;
      })
      .on("end", (event, d) => {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
      });

    node.call(drag);

    // Tick
    simulation.on("tick", () => {
      link
        .attr("x1", (d) => (d.source as GraphNode).x ?? 0)
        .attr("y1", (d) => (d.source as GraphNode).y ?? 0)
        .attr("x2", (d) => (d.target as GraphNode).x ?? 0)
        .attr("y2", (d) => (d.target as GraphNode).y ?? 0);

      node.attr("transform", (d) => `translate(${d.x ?? 0},${d.y ?? 0})`);
    });

    // Fit to view after initial layout only (not after drag interactions)
    simulation.on("end", () => {
      if (hasUserInteracted) return;
      const bounds = (g.node() as SVGGElement)?.getBBox();
      if (bounds) {
        const padding = 40;
        const fullWidth = bounds.width + padding * 2;
        const fullHeight = bounds.height + padding * 2;
        const scale = Math.min(width / fullWidth, height / fullHeight, 1.5);
        const tx = (width - bounds.width * scale) / 2 - bounds.x * scale;
        const ty = (height - bounds.height * scale) / 2 - bounds.y * scale;
        svg
          .transition()
          .duration(500)
          .call(zoom.transform, d3.zoomIdentity.translate(tx, ty).scale(scale));
      }
    });

    return () => {
      simulation.stop();
      tooltip.remove();
    };
  }, [filteredData, width, height]);

  // Lightweight effect: update selection highlight without rebuilding the graph
  useEffect(() => {
    if (!svgRef.current) return;
    const svg = d3.select(svgRef.current);
    svg
      .selectAll<SVGGElement, GraphNode>(".nodes g")
      .select("circle, rect, polygon")
      .attr("stroke", (d) => (d.id === selectedId ? "#f59e0b" : "#fff"))
      .attr("stroke-width", (d) => (d.id === selectedId ? 3 : 1.5));
  }, [selectedId]);

  return (
    <svg ref={svgRef} width={width} height={height} className="bg-background" />
  );
}
