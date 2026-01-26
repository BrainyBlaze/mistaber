import { Skeleton } from "@/components/ui/skeleton";

interface PanelSkeletonProps {
  showTitle?: boolean;
  blocks?: number;
}

function PanelSkeleton({ showTitle = true, blocks = 4 }: PanelSkeletonProps) {
  return (
    <div className="space-y-6">
      {showTitle && (
        <div className="flex items-center justify-between">
          <Skeleton className="h-5 w-1/4" />
          <Skeleton className="h-7 w-24 rounded-md" />
        </div>
      )}
      <div className="space-y-5">
        {Array.from({ length: blocks }, (_, i) => (
          <div key={i} className="space-y-2">
            <Skeleton className="h-3.5 w-full" />
            <Skeleton className="h-3.5 w-11/12" />
            <Skeleton className="h-3.5 w-4/5" />
          </div>
        ))}
      </div>
    </div>
  );
}

export { PanelSkeleton };
export type { PanelSkeletonProps };
