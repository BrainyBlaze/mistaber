import { Skeleton } from "@/components/ui/skeleton";

interface ListSkeletonProps {
  rows?: number;
  showIcon?: boolean;
  showBadge?: boolean;
}

function ListSkeleton({
  rows = 5,
  showIcon = false,
  showBadge = false,
}: ListSkeletonProps) {
  return (
    <div className="space-y-1">
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="flex items-center gap-3 p-2">
          {showIcon && <Skeleton className="size-5 rounded" />}
          <div className="flex-1 space-y-1.5">
            <Skeleton className="h-3.5 w-3/5" />
            <Skeleton className="h-3 w-2/5" />
          </div>
          {showBadge && <Skeleton className="h-5 w-14 rounded-full" />}
        </div>
      ))}
    </div>
  );
}

export { ListSkeleton };
export type { ListSkeletonProps };
