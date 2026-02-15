import { Fragment } from "react";
import {
  ContextMenu,
  ContextMenuContent,
  ContextMenuItem,
  ContextMenuSeparator,
  ContextMenuTrigger,
} from "@/components/ui/context-menu";
import type { ReactNode } from "react";
import type { LucideIcon } from "lucide-react";

interface ContextAction {
  label: string;
  icon?: LucideIcon;
  onClick: () => void;
  variant?: "default" | "destructive";
  disabled?: boolean;
  separator?: boolean; // show separator before this item
}

interface ViewContextMenuProps {
  children: ReactNode;
  actions: ContextAction[];
}

export function ViewContextMenu({ children, actions }: ViewContextMenuProps) {
  if (actions.length === 0) return <>{children}</>;

  return (
    <ContextMenu>
      <ContextMenuTrigger asChild>{children}</ContextMenuTrigger>
      <ContextMenuContent>
        {actions.map((action, i) => (
          <Fragment key={action.label}>
            {action.separator && i > 0 && <ContextMenuSeparator />}
            <ContextMenuItem
              onClick={action.onClick}
              disabled={action.disabled}
              variant={action.variant}
            >
              {action.icon && <action.icon className="size-4" />}
              {action.label}
            </ContextMenuItem>
          </Fragment>
        ))}
      </ContextMenuContent>
    </ContextMenu>
  );
}

export type { ContextAction };
