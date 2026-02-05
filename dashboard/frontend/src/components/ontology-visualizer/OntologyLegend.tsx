const LEGEND_ITEMS = [
  { label: 'Physical sort', shape: 'circle' as const, color: '#aaccff' },
  { label: 'Normative sort', shape: 'circle' as const, color: '#c4e0a5' },
  { label: 'Classification sort', shape: 'circle' as const, color: '#ffc' },
  { label: 'Predicate', shape: 'diamond' as const, color: '#69c' },
  { label: 'Enum type', shape: 'circle' as const, color: '#fc9' },
]

const EDGE_LEGEND = [
  { label: 'Subsort', style: 'solid', color: '#888' },
  { label: 'Predicate', style: 'solid', color: '#69c' },
  { label: 'Enum', style: 'dotted', color: '#fc9' },
  { label: 'Ordering', style: 'dashed', color: '#888' },
  { label: 'Constraint', style: 'dashed', color: '#e55' },
]

export function OntologyLegend() {
  return (
    <div className="flex items-center gap-4 px-3 py-1.5 bg-muted/50 rounded-md border text-xs text-muted-foreground">
      {LEGEND_ITEMS.map(({ label, shape, color }) => (
        <div key={label} className="flex items-center gap-1.5">
          {shape === 'diamond' ? (
            <div
              className="size-3 rotate-45 rounded-[1px]"
              style={{ backgroundColor: color }}
            />
          ) : (
            <div
              className="size-3 rounded-full"
              style={{ backgroundColor: color }}
            />
          )}
          <span>{label}</span>
        </div>
      ))}
      <div className="w-px h-4 bg-border" />
      {EDGE_LEGEND.map(({ label, style, color }) => (
        <div key={label} className="flex items-center gap-1.5">
          <div
            className="w-4 h-0"
            style={{
              borderTop: `2px ${style} ${color}`,
            }}
          />
          <span>{label}</span>
        </div>
      ))}
    </div>
  )
}
