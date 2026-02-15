import { Button } from "@/components/ui/button";
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
import { Keyboard, LogOut } from "lucide-react";
import { useAuthStore } from "@/stores/authStore";
import { useNavigate } from "react-router-dom";

interface HeaderProps {
  onShowShortcuts?: () => void;
}

export function Header({ onShowShortcuts }: HeaderProps) {
  const { user, clearAuth } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    clearAuth();
    navigate("/auth");
  };

  return (
    <header className="h-12 border-b bg-background/80 backdrop-blur-sm px-4 flex items-center justify-between">
      {/* Left: Brand */}
      <div className="flex items-center gap-3">
        {/* Logo mark */}
        <div className="size-8 rounded-md bg-primary flex items-center justify-center">
          <span className="text-primary-foreground text-2xl font-bold leading-none">
            מ
          </span>
        </div>

        {/* Brand name */}
        <span className="text-lg font-semibold">Mistaber Code IDE</span>
      </div>

      {/* Right: Help */}
      <div className="flex items-center gap-2">
        {onShowShortcuts && (
          <Tooltip>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon-xs"
                onClick={onShowShortcuts}
                aria-label="Keyboard shortcuts"
              >
                <Keyboard className="size-3.5" />
              </Button>
            </TooltipTrigger>
            <TooltipContent>
              <p>Keyboard shortcuts (Shift+?)</p>
            </TooltipContent>
          </Tooltip>
        )}

        {user && (
          <Tooltip>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon-xs"
                onClick={handleLogout}
                aria-label="Logout"
              >
                <LogOut className="size-3.5" />
              </Button>
            </TooltipTrigger>
            <TooltipContent>
              <p>Logout</p>
            </TooltipContent>
          </Tooltip>
        )}
      </div>
    </header>
  );
}
