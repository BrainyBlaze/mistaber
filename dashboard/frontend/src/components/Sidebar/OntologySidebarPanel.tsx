import { useCallback } from "react";
import { useDashboardStore } from "@/stores/dashboardStore";
import { useOntologyGraph, useSessions } from "@/hooks/useGraphQL";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Search, Network, GitBranch, Hash, Link2, Globe } from "lucide-react";

const DOMAIN_OPTIONS = [
  {
    id: "physical",
    label: "Physical",
    color: "#aaccff",
    shape: "circle" as const,
  },
  {
    id: "normative",
    label: "Normative",
    color: "#c4e0a5",
    shape: "circle" as const,
  },
  {
    id: "classification",
    label: "Classification",
    color: "#ffc",
    shape: "circle" as const,
  },
];

const NODE_TYPE_OPTIONS = [
  {
    id: "predicate",
    label: "Predicate",
    color: "#69c",
    shape: "diamond" as const,
  },
  { id: "world", label: "World", color: "#b8a9e8", shape: "hexagon" as const },
  { id: "enum", label: "Enum", color: "#fc9", shape: "circle" as const },
];

export function OntologySidebarPanel() {
  const activeSessionId = useDashboardStore((s) => s.activeSessionId);
  const { data: sessions } = useSessions();
  const worktreePath =
    sessions?.find((s) => s.id === activeSessionId)?.worktreePath ?? null;
  const { data: graph } = useOntologyGraph(worktreePath);
  const ontologySelection = useDashboardStore((s) => s.ontologySelection);
  const domainFilter = useDashboardStore((s) => s.ontologyDomainFilter);
  const setDomainFilter = useDashboardStore((s) => s.setOntologyDomainFilter);
  const searchQuery = useDashboardStore((s) => s.ontologySearchQuery);
  const setSearchQuery = useDashboardStore((s) => s.setOntologySearchQuery);

  const toggleDomain = useCallback(
    (domain: string) => {
      const next = new Set(domainFilter);
      if (next.has(domain)) {
        next.delete(domain);
      } else {
        next.add(domain);
      }
      setDomainFilter(next);
    },
    [domainFilter, setDomainFilter],
  );

  return (
    <ScrollArea className="h-full">
      <div className="p-3 space-y-4">
        {/* ── Filters ─────────────────────────────── */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
            Filters
          </h3>
          <div className="relative mb-2">
            <Search className="absolute left-2 top-1/2 -translate-y-1/2 size-3.5 text-muted-foreground" />
            <Input
              placeholder="Search nodes..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-7 h-8 text-xs"
            />
          </div>
          <div className="space-y-1.5">
            {DOMAIN_OPTIONS.map(({ id, label, color }) => (
              <label
                key={id}
                className="flex items-center gap-2 text-xs cursor-pointer hover:bg-accent px-1.5 py-1 rounded-sm"
              >
                <input
                  type="checkbox"
                  checked={domainFilter.has(id)}
                  onChange={() => toggleDomain(id)}
                  className="rounded border-muted-foreground/40"
                />
                <div
                  className="size-2.5 rounded-full"
                  style={{ backgroundColor: color }}
                />
                <span>{label}</span>
              </label>
            ))}
            <div className="h-px bg-border my-1" />
            {NODE_TYPE_OPTIONS.map(({ id, label, color, shape }) => (
              <label
                key={id}
                className="flex items-center gap-2 text-xs cursor-pointer hover:bg-accent px-1.5 py-1 rounded-sm"
              >
                <input
                  type="checkbox"
                  checked={domainFilter.has(id)}
                  onChange={() => toggleDomain(id)}
                  className="rounded border-muted-foreground/40"
                />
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
              </label>
            ))}
          </div>
        </div>

        <Separator />

        {/* ── Statistics ───────────────────────────── */}
        {graph?.statistics && (
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
              Statistics
            </h3>
            <div className="grid grid-cols-2 gap-1.5">
              {[
                {
                  icon: Network,
                  label: "Sorts",
                  value: graph.statistics.sortCount,
                },
                {
                  icon: GitBranch,
                  label: "Predicates",
                  value: graph.statistics.predicateCount,
                },
                {
                  icon: Hash,
                  label: "Enums",
                  value: graph.statistics.enumTypeCount,
                },
                {
                  icon: Globe,
                  label: "Worlds",
                  value: graph.statistics.worldCount,
                },
                {
                  icon: Link2,
                  label: "Edges",
                  value: graph.statistics.edgeCount,
                },
              ].map(({ icon: Icon, label, value }) => (
                <div
                  key={label}
                  className="flex items-center gap-1.5 text-xs text-muted-foreground"
                >
                  <Icon className="size-3" />
                  <span>
                    {value} {label}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        <Separator />

        {/* ── Selection Details ────────────────────── */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
            Details
          </h3>
          {!ontologySelection ? (
            <p className="text-xs text-muted-foreground">
              Click a node in the graph to see details
            </p>
          ) : ontologySelection.type === "sort" ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">
                  {ontologySelection.data.name}
                </span>
                <Badge variant="outline" className="text-[10px]">
                  {ontologySelection.data.domain}
                </Badge>
              </div>
              {ontologySelection.data.description && (
                <p className="text-xs text-muted-foreground">
                  {ontologySelection.data.description}
                </p>
              )}
              <div className="text-xs space-y-1">
                <div>
                  <span className="text-muted-foreground">CWA:</span>{" "}
                  {ontologySelection.data.cwa ? "yes" : "no"}
                </div>
                {ontologySelection.data.parent && (
                  <div>
                    <span className="text-muted-foreground">Parent:</span>{" "}
                    {ontologySelection.data.parent}
                  </div>
                )}
                {ontologySelection.data.iri && (
                  <div>
                    <span className="text-muted-foreground">IRI:</span>{" "}
                    <span className="font-mono break-all">
                      {ontologySelection.data.iri}
                    </span>
                  </div>
                )}
                {ontologySelection.data.sourceFile && (
                  <div>
                    <span className="text-muted-foreground">Source:</span>{" "}
                    <span className="font-mono text-[11px]">
                      {ontologySelection.data.sourceFile}
                    </span>
                  </div>
                )}
                {ontologySelection.data.encodingNote && (
                  <div className="mt-1.5 text-[11px] italic text-amber-500/80 border-l-2 border-amber-500/40 pl-2">
                    {ontologySelection.data.encodingNote}
                  </div>
                )}
              </div>
            </div>
          ) : ontologySelection.type === "predicate" ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">
                  {ontologySelection.data.name}/{ontologySelection.data.arity}
                </span>
                <Badge variant="outline" className="text-[10px]">
                  predicate
                </Badge>
              </div>
              {ontologySelection.data.description && (
                <p className="text-xs text-muted-foreground">
                  {ontologySelection.data.description}
                </p>
              )}
              <div className="text-xs space-y-1">
                <div>
                  <span className="text-muted-foreground">Signature:</span>
                </div>
                <div className="font-mono bg-muted rounded px-2 py-1 text-[11px]">
                  {ontologySelection.data.name}(
                  {ontologySelection.data.signature.join(", ")})
                </div>
                <div>
                  <span className="text-muted-foreground">CWA:</span>{" "}
                  {ontologySelection.data.cwa ? "yes" : "no"}
                </div>
                {ontologySelection.data.worldSensitive && (
                  <div className="text-amber-500">World-sensitive</div>
                )}
                {ontologySelection.data.hebrew && (
                  <div>
                    <span className="text-muted-foreground">Hebrew:</span>{" "}
                    <span className="font-mono">
                      {ontologySelection.data.hebrew}
                    </span>
                  </div>
                )}
                {ontologySelection.data.mandatory && (
                  <div>
                    <Badge variant="secondary" className="text-[10px]">
                      mandatory
                    </Badge>
                  </div>
                )}
                {ontologySelection.data.derived && (
                  <div>
                    <Badge variant="secondary" className="text-[10px]">
                      derived
                    </Badge>
                  </div>
                )}
                {ontologySelection.data.sourceFile && (
                  <div>
                    <span className="text-muted-foreground">Source:</span>{" "}
                    <span className="font-mono text-[11px]">
                      {ontologySelection.data.sourceFile}
                    </span>
                  </div>
                )}
                {ontologySelection.data.encodingNote && (
                  <div className="mt-1.5 text-[11px] italic text-amber-500/80 border-l-2 border-amber-500/40 pl-2">
                    {ontologySelection.data.encodingNote}
                  </div>
                )}
              </div>
            </div>
          ) : ontologySelection.type === "enum" ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">
                  {ontologySelection.data.name}
                </span>
                <Badge variant="outline" className="text-[10px]">
                  enum
                </Badge>
              </div>
              <div className="text-xs space-y-1">
                <div>
                  <span className="text-muted-foreground">
                    Values ({ontologySelection.data.values.length}):
                  </span>
                </div>
                <div className="flex flex-wrap gap-1">
                  {ontologySelection.data.values.map((v) => (
                    <Badge
                      key={v}
                      variant="secondary"
                      className="text-[10px] font-mono"
                    >
                      {v}
                    </Badge>
                  ))}
                </div>
              </div>
            </div>
          ) : ontologySelection.type === "edge" ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">
                  {ontologySelection.data.edgeType}
                </span>
                <Badge variant="outline" className="text-[10px]">
                  edge
                </Badge>
              </div>
              <div className="text-xs space-y-1">
                <div>
                  <span className="text-muted-foreground">Source:</span>{" "}
                  {ontologySelection.data.source}
                </div>
                <div>
                  <span className="text-muted-foreground">Target:</span>{" "}
                  {ontologySelection.data.target}
                </div>
                {ontologySelection.data.label && (
                  <div>
                    <span className="text-muted-foreground">Label:</span>{" "}
                    {ontologySelection.data.label}
                  </div>
                )}
              </div>
            </div>
          ) : ontologySelection.type === "world" ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">
                  {ontologySelection.data.name}
                </span>
                <Badge variant="outline" className="text-[10px]">
                  world
                </Badge>
              </div>
              <div className="text-xs space-y-1">
                {ontologySelection.data.era && (
                  <div>
                    <span className="text-muted-foreground">Era:</span>{" "}
                    {ontologySelection.data.era}
                  </div>
                )}
                {ontologySelection.data.endorsementMode && (
                  <div>
                    <span className="text-muted-foreground">Endorsement:</span>{" "}
                    {ontologySelection.data.endorsementMode}
                  </div>
                )}
                {ontologySelection.data.awareOf?.length > 0 && (
                  <div>
                    <span className="text-muted-foreground">Aware of:</span>
                    <div className="flex flex-wrap gap-1 mt-0.5">
                      {ontologySelection.data.awareOf.map((w: string) => (
                        <Badge
                          key={w}
                          variant="secondary"
                          className="text-[10px] font-mono"
                        >
                          {w}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}
                {ontologySelection.data.encodingNote && (
                  <div className="mt-1.5 text-[11px] italic text-amber-500/80 border-l-2 border-amber-500/40 pl-2">
                    {ontologySelection.data.encodingNote}
                  </div>
                )}
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </ScrollArea>
  );
}
