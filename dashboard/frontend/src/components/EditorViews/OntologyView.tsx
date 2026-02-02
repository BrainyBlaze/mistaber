import { useState, useMemo } from 'react'
import { usePredicates } from '@/hooks/useGraphQL'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  RefreshCw,
  Network,
  GitBranch,
  Search,
  Filter,
  Code,
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { GqlPredicate } from '@/lib/graphql-operations'

const DOMAIN_COLORS: Record<string, string> = {
  entity: 'bg-blue-500/20 border-blue-500/40 text-blue-400',
  property: 'bg-green-500/20 border-green-500/40 text-green-400',
  relation: 'bg-purple-500/20 border-purple-500/40 text-purple-400',
  action: 'bg-orange-500/20 border-orange-500/40 text-orange-400',
  state: 'bg-cyan-500/20 border-cyan-500/40 text-cyan-400',
  default: 'bg-muted border-border text-muted-foreground',
}

function getDomainColor(domain: string): string {
  return DOMAIN_COLORS[domain.toLowerCase()] || DOMAIN_COLORS.default
}

interface PredicateCardProps {
  predicate: GqlPredicate
  isSelected: boolean
  onClick: () => void
}

function PredicateCard({ predicate, isSelected, onClick }: PredicateCardProps) {
  return (
    <button
      onClick={onClick}
      className={cn(
        'w-full text-left p-3 rounded-lg border transition-colors',
        isSelected
          ? 'bg-primary/10 border-primary'
          : 'bg-card hover:bg-muted/50 border-border'
      )}
    >
      <div className="flex items-center justify-between mb-1">
        <code className="font-mono text-sm font-medium">
          {predicate.name}/{predicate.arity}
        </code>
        <Badge variant="outline" className={cn('text-xs', getDomainColor(predicate.domain))}>
          {predicate.domain}
        </Badge>
      </div>
      {predicate.description && (
        <p className="text-xs text-muted-foreground line-clamp-2">
          {predicate.description}
        </p>
      )}
    </button>
  )
}

export function OntologyView() {
  const [searchQuery, setSearchQuery] = useState('')
  const [domainFilter, setDomainFilter] = useState<string>('all')
  const [selectedPredicate, setSelectedPredicate] = useState<GqlPredicate | null>(null)

  const { data: predicates, isLoading, isError, refetch } = usePredicates(
    domainFilter !== 'all' ? domainFilter : undefined,
    searchQuery || undefined
  )

  // Extract unique domains for filter
  const domains = useMemo(() => {
    if (!predicates) return []
    const uniqueDomains = new Set(predicates.map(p => p.domain))
    return Array.from(uniqueDomains).sort()
  }, [predicates])

  // Group predicates by domain for the graph view placeholder
  const predicatesByDomain = useMemo(() => {
    if (!predicates) return {}
    return predicates.reduce<Record<string, GqlPredicate[]>>((acc, p) => {
      if (!acc[p.domain]) acc[p.domain] = []
      acc[p.domain].push(p)
      return acc
    }, {})
  }, [predicates])

  if (isLoading) {
    return (
      <div className="h-full p-6 space-y-4">
        <div className="flex items-center justify-between">
          <Skeleton className="h-8 w-48" />
          <Skeleton className="h-9 w-24" />
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <Skeleton className="h-64" />
          <Skeleton className="h-64" />
        </div>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center space-y-4">
          <p className="text-destructive">Failed to load ontology</p>
          <Button variant="outline" onClick={() => refetch()}>
            <RefreshCw className="size-4 mr-2" />
            Retry
          </Button>
        </div>
      </div>
    )
  }

  const predicateList = predicates ?? []

  return (
    <div className="h-full flex flex-col">
      <div className="p-4 border-b flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Ontology Browser</h2>
          <p className="text-sm text-muted-foreground">
            Explore predicates and their signatures
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={() => refetch()}>
          <RefreshCw className="size-4 mr-2" />
          Refresh
        </Button>
      </div>

      <div className="flex-1 flex overflow-hidden">
        {/* Left: Predicate list */}
        <div className="w-80 border-r flex flex-col">
          {/* Search and filter */}
          <div className="p-3 border-b space-y-2">
            <div className="relative">
              <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 size-4 text-muted-foreground" />
              <Input
                placeholder="Search predicates..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-8 h-9"
              />
            </div>
            <div className="flex items-center gap-2">
              <Filter className="size-4 text-muted-foreground" />
              <Select value={domainFilter} onValueChange={setDomainFilter}>
                <SelectTrigger className="h-8 flex-1">
                  <SelectValue placeholder="All domains" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All domains</SelectItem>
                  {domains.map((domain) => (
                    <SelectItem key={domain} value={domain}>
                      {domain}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          {/* Predicate list */}
          <ScrollArea className="flex-1">
            <div className="p-2 space-y-1">
              {predicateList.length === 0 ? (
                <p className="text-center text-muted-foreground py-8 text-sm">
                  No predicates found
                </p>
              ) : (
                predicateList.map((predicate) => (
                  <PredicateCard
                    key={`${predicate.name}/${predicate.arity}`}
                    predicate={predicate}
                    isSelected={selectedPredicate?.name === predicate.name}
                    onClick={() => setSelectedPredicate(predicate)}
                  />
                ))
              )}
            </div>
          </ScrollArea>

          {/* Stats footer */}
          <div className="p-3 border-t bg-muted/30 text-xs text-muted-foreground">
            <div className="flex items-center justify-between">
              <span className="flex items-center gap-1">
                <GitBranch className="size-3" />
                {predicateList.length} predicates
              </span>
              <span className="flex items-center gap-1">
                <Network className="size-3" />
                {domains.length} domains
              </span>
            </div>
          </div>
        </div>

        {/* Right: Detail/Graph view */}
        <div className="flex-1 p-4">
          <Tabs defaultValue="detail" className="h-full flex flex-col">
            <TabsList className="w-fit">
              <TabsTrigger value="detail">Detail</TabsTrigger>
              <TabsTrigger value="graph">Graph</TabsTrigger>
            </TabsList>

            <TabsContent value="detail" className="flex-1 mt-4">
              {selectedPredicate ? (
                <Card className="h-full">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <div>
                        <CardTitle className="font-mono">
                          {selectedPredicate.name}/{selectedPredicate.arity}
                        </CardTitle>
                        <CardDescription>{selectedPredicate.description}</CardDescription>
                      </div>
                      <Badge className={getDomainColor(selectedPredicate.domain)}>
                        {selectedPredicate.domain}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <h4 className="text-sm font-medium mb-2">Signature</h4>
                      <div className="bg-muted rounded-lg p-3 font-mono text-sm">
                        <Code className="inline size-4 mr-2 text-muted-foreground" />
                        {selectedPredicate.name}({selectedPredicate.signature})
                      </div>
                    </div>
                    <div>
                      <h4 className="text-sm font-medium mb-2">Arguments</h4>
                      <div className="space-y-2">
                        {selectedPredicate.signature.split(', ').map((sort, idx) => (
                          <div key={idx} className="flex items-center gap-2 text-sm">
                            <span className="font-mono text-muted-foreground">arg{idx + 1}:</span>
                            <Badge variant="outline">{sort}</Badge>
                          </div>
                        ))}
                      </div>
                    </div>
                    <div>
                      <h4 className="text-sm font-medium mb-2">Usage Example</h4>
                      <div className="bg-muted rounded-lg p-3 font-mono text-sm">
                        {selectedPredicate.name}(
                        {selectedPredicate.signature.split(', ').map((_, i) => `X${i + 1}`).join(', ')}
                        )
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ) : (
                <div className="h-full flex items-center justify-center text-muted-foreground">
                  <div className="text-center">
                    <GitBranch className="size-12 mx-auto mb-2 opacity-50" />
                    <p>Select a predicate to view details</p>
                  </div>
                </div>
              )}
            </TabsContent>

            <TabsContent value="graph" className="flex-1 mt-4">
              <Card className="h-full flex flex-col">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Network className="size-5" />
                    Domain Graph
                  </CardTitle>
                  <CardDescription>
                    Predicates grouped by domain
                  </CardDescription>
                </CardHeader>
                <CardContent className="flex-1">
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                    {Object.entries(predicatesByDomain).map(([domain, preds]) => (
                      <Card key={domain} className={cn('p-3', getDomainColor(domain))}>
                        <h4 className="font-medium mb-2">{domain}</h4>
                        <p className="text-2xl font-bold">{preds.length}</p>
                        <p className="text-xs opacity-70">predicates</p>
                      </Card>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  )
}
