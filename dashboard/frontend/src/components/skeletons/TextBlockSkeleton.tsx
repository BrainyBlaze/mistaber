import { cn } from "@/lib/utils";
import { Skeleton } from "@/components/ui/skeleton";

interface TextBlockSkeletonProps {
  lines?: number;
  rtl?: boolean;
}

function TextBlockSkeleton({
  lines = 8,
  rtl = false,
}: TextBlockSkeletonProps) {
  return (
    <div className="space-y-2.5">
      {Array.from({ length: lines }, (_, i) => {
        const width = `${70 + Math.sin(i * 1.5) * 25}%`;
        return (
          <Skeleton
            key={i}
            className={cn("h-3.5", rtl && "ml-auto")}
            style={{ width }}
          />
        );
      })}
    </div>
  );
}

export { TextBlockSkeleton };
export type { TextBlockSkeletonProps };
