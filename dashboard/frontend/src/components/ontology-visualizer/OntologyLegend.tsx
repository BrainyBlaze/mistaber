const LEGEND_ITEMS = [
  { label: "Physical", shape: "circle" as const, color: "#aaccff" },
  { label: "Normative", shape: "circle" as const, color: "#c4e0a5" },
  { label: "Classification", shape: "circle" as const, color: "#ffc" },
  { label: "Predicate", shape: "diamond" as const, color: "#69c" },
  { label: "World", shape: "hexagon" as const, color: "#b8a9e8" },
  { label: "Enum", shape: "circle" as const, color: "#fc9" },
];

const EDGE_LEGEND = [
  { label: "Subsort", style: "solid", color: "#888" },
  { label: "Predicate", style: "solid", color: "#69c" },
  { label: "Accessible", style: "solid", color: "#b8a9e8" },
  { label: "Enum", style: "dotted", color: "#fc9" },
  { label: "Order", style: "dashed", color: "#888" },
  { label: "Constraint", style: "dashed", color: "#e55" },
];

export function OntologyLegend() {
  return (
    <div className="flex flex-col gap-1 px-2 py-1.5 bg-muted/80 backdrop-blur-sm rounded border text-[10px] text-muted-foreground">
      {LEGEND_ITEMS.map(({ label, shape, color }) => (
        <div key={label} className="flex items-center gap-1.5">
          {shape === "diamond" ? (
            <div
              className="size-2.5 rotate-45 rounded-[1px] shrink-0"
              style={{ backgroundColor: color }}
            />
          ) : shape === "hexagon" ? (
            <svg className="size-3 shrink-0" viewBox="-6 -6 12 12">
              <polygon
                points={Array.from({ length: 6 }, (_, i) => {
                  const a = (Math.PI / 3) * i - Math.PI / 6;
                  return `${5 * Math.cos(a)},${5 * Math.sin(a)}`;
                }).join(" ")}
                fill={color}
              />
            </svg>
          ) : (
            <div
              className="size-2.5 rounded-full shrink-0"
              style={{ backgroundColor: color }}
            />
          )}
          <span>{label}</span>
        </div>
      ))}
      <div className="h-px w-full bg-border" />
      {EDGE_LEGEND.map(({ label, style, color }) => (
        <div key={label} className="flex items-center gap-1.5">
          <div
            className="w-3 h-0 shrink-0"
            style={{
              borderTop: `2px ${style} ${color}`,
            }}
          />
          <span>{label}</span>
        </div>
      ))}
    </div>
  );
}
