import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

const LINE_WIDTHS = ["85%", "70%", "90%", "75%", "80%", "65%", "95%", "60%"];

interface CardSkeletonProps {
  count?: number;
  showHeader?: boolean;
  lines?: number;
}

function CardSkeleton({
  count = 3,
  showHeader = true,
  lines = 3,
}: CardSkeletonProps) {
  return (
    <div className="grid gap-4">
      {Array.from({ length: count }, (_, cardIndex) => (
        <Card
          key={cardIndex}
          className="shadow-none bg-muted/30 border-transparent"
        >
          {showHeader && (
            <CardHeader>
              <Skeleton className="h-4 w-2/5" />
            </CardHeader>
          )}
          <CardContent className="space-y-2.5">
            {Array.from({ length: lines }, (_, lineIndex) => (
              <Skeleton
                key={lineIndex}
                className="h-3"
                style={{
                  width:
                    LINE_WIDTHS[
                      (cardIndex * lines + lineIndex) % LINE_WIDTHS.length
                    ],
                }}
              />
            ))}
          </CardContent>
        </Card>
      ))}
    </div>
  );
}

export { CardSkeleton };
export type { CardSkeletonProps };
