import { useState } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { useQueryMutation } from "@/hooks/useEngine"

export function QueryView() {
  const [pattern, setPattern] = useState("world(X)")
  const queryMutation = useQueryMutation()

  const handleQuery = () => {
    queryMutation.mutate({ pattern })
  }

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>Query Builder</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex gap-2">
            <Input
              placeholder="Enter query pattern..."
              value={pattern}
              onChange={(e) => setPattern(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleQuery()}
              className="font-mono"
            />
            <Button onClick={handleQuery} disabled={queryMutation.isPending}>
              {queryMutation.isPending ? "Running..." : "Run"}
            </Button>
          </div>

          <div className="flex gap-2 flex-wrap">
            <span className="text-sm text-muted-foreground">Quick:</span>
            {["world(X)", "holds(sakana(M), W)", "machloket(T, A, B, E)"].map((q) => (
              <Badge
                key={q}
                variant="outline"
                className="cursor-pointer hover:bg-secondary"
                onClick={() => setPattern(q)}
              >
                {q}
              </Badge>
            ))}
          </div>
        </CardContent>
      </Card>

      {queryMutation.data && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              Results
              <Badge variant="secondary">{queryMutation.data.count} results</Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="bg-muted p-4 rounded-lg overflow-auto max-h-96 text-sm">
              {JSON.stringify(queryMutation.data.results, null, 2)}
            </pre>
          </CardContent>
        </Card>
      )}

      {queryMutation.error && (
        <Card className="border-destructive">
          <CardContent className="pt-4">
            <p className="text-destructive">
              Error: {(queryMutation.error as Error).message}
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
