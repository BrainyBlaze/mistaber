import { useQuery, useMutation } from "@tanstack/react-query"
import { api } from "@/lib/api"
import type { QueryRequest } from "@/lib/api"

export function useWorlds() {
  return useQuery({
    queryKey: ["worlds"],
    queryFn: () => api.getWorlds(),
  })
}

export function usePredicates() {
  return useQuery({
    queryKey: ["predicates"],
    queryFn: () => api.getPredicates(),
  })
}

export function useQueryMutation() {
  return useMutation({
    mutationFn: (request: QueryRequest) => api.query(request),
  })
}

export function useHealth() {
  return useQuery({
    queryKey: ["health"],
    queryFn: () => api.health(),
    refetchInterval: 30000, // Check every 30s
  })
}
