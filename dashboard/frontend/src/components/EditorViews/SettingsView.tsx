/**
 * SettingsView — user preferences panel.
 *
 * Reads/writes from settingsStore (persisted to localStorage).
 * Sections: Editor, Terminal, Test Runner, Keyboard Shortcuts, About.
 */

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Settings,
  Terminal,
  Keyboard,
  Info,
  RotateCcw,
  FileCode,
  TestTube,
} from "lucide-react";
import {
  useSettingsStore,
  DEFAULT_EDITOR,
  DEFAULT_TERMINAL,
  DEFAULT_TEST_RUNNER,
} from "@/stores/settingsStore";

// ---------------------------------------------------------------------------
// Reusable setting row components
// ---------------------------------------------------------------------------

function SettingRow({
  label,
  description,
  children,
}: {
  label: string;
  description?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="flex items-center justify-between">
      <div className="space-y-0.5">
        <Label>{label}</Label>
        {description && (
          <p className="text-sm text-muted-foreground">{description}</p>
        )}
      </div>
      {children}
    </div>
  );
}

function NumberInput({
  value,
  onChange,
  min,
  max,
  className = "w-20",
}: {
  value: number;
  onChange: (v: number) => void;
  min: number;
  max: number;
  className?: string;
}) {
  return (
    <Input
      type="number"
      value={value}
      onChange={(e) => {
        const n = parseInt(e.target.value, 10);
        if (!isNaN(n) && n >= min && n <= max) onChange(n);
      }}
      className={className}
      min={min}
      max={max}
    />
  );
}

// ---------------------------------------------------------------------------
// Main component
// ---------------------------------------------------------------------------

export function SettingsView() {
  const {
    editor,
    terminal,
    testRunner,
    updateEditor,
    updateTerminal,
    updateTestRunner,
    resetAll,
  } = useSettingsStore();

  const hasChanges =
    JSON.stringify(editor) !== JSON.stringify(DEFAULT_EDITOR) ||
    JSON.stringify(terminal) !== JSON.stringify(DEFAULT_TERMINAL) ||
    JSON.stringify(testRunner) !== JSON.stringify(DEFAULT_TEST_RUNNER);

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <Settings className="size-5" />
            <h2 className="text-lg font-semibold">Settings</h2>
          </div>
          <p className="text-sm text-muted-foreground mt-1">
            Customize your Mistaber experience
          </p>
        </div>
        {hasChanges && (
          <Button
            variant="outline"
            size="sm"
            className="gap-1.5"
            onClick={resetAll}
          >
            <RotateCcw className="size-3" />
            Reset All
          </Button>
        )}
      </div>

      <ScrollArea className="flex-1 min-h-0">
        <div className="max-w-2xl space-y-6 p-4">
          {/* ── Editor ──────────────────────────────────────────────── */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <FileCode className="size-4" />
                Editor
              </CardTitle>
              <CardDescription>Code editor preferences</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <SettingRow
                label="Font Size"
                description="Editor font size in pixels (10–24)"
              >
                <NumberInput
                  value={editor.fontSize}
                  onChange={(v) => updateEditor({ fontSize: v })}
                  min={10}
                  max={24}
                />
              </SettingRow>

              <Separator />

              <SettingRow
                label="Tab Size"
                description="Number of spaces per tab"
              >
                <Select
                  value={String(editor.tabSize)}
                  onValueChange={(v) => updateEditor({ tabSize: Number(v) })}
                >
                  <SelectTrigger className="w-20">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="2">2</SelectItem>
                    <SelectItem value="4">4</SelectItem>
                    <SelectItem value="8">8</SelectItem>
                  </SelectContent>
                </Select>
              </SettingRow>

              <Separator />

              <SettingRow
                label="Word Wrap"
                description="Wrap long lines in editor"
              >
                <Switch
                  checked={editor.wordWrap}
                  onCheckedChange={(v) => updateEditor({ wordWrap: v })}
                />
              </SettingRow>

              <Separator />

              <SettingRow
                label="Minimap"
                description="Show code minimap on the right side"
              >
                <Switch
                  checked={editor.minimap}
                  onCheckedChange={(v) => updateEditor({ minimap: v })}
                />
              </SettingRow>

              <Separator />

              <SettingRow
                label="Line Numbers"
                description="Show line numbers in gutter"
              >
                <Switch
                  checked={editor.lineNumbers}
                  onCheckedChange={(v) => updateEditor({ lineNumbers: v })}
                />
              </SettingRow>
            </CardContent>
          </Card>

          {/* ── Terminal ────────────────────────────────────────────── */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Terminal className="size-4" />
                Terminal
              </CardTitle>
              <CardDescription>
                Terminal and output panel preferences
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <SettingRow
                label="Font Size"
                description="Terminal font size in pixels (10–20)"
              >
                <NumberInput
                  value={terminal.fontSize}
                  onChange={(v) => updateTerminal({ fontSize: v })}
                  min={10}
                  max={20}
                />
              </SettingRow>
            </CardContent>
          </Card>

          {/* ── Test Runner ─────────────────────────────────────────── */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <TestTube className="size-4" />
                Test Runner
              </CardTitle>
              <CardDescription>
                Timeouts for running tests and queries
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <SettingRow
                label="Query Timeout"
                description="Max seconds for .lp file execution (5–120)"
              >
                <NumberInput
                  value={testRunner.lpTimeout}
                  onChange={(v) => updateTestRunner({ lpTimeout: v })}
                  min={5}
                  max={120}
                  className="w-20"
                />
              </SettingRow>

              <Separator />

              <SettingRow
                label="Test Timeout"
                description="Max seconds for pytest execution (5–300)"
              >
                <NumberInput
                  value={testRunner.pyTimeout}
                  onChange={(v) => updateTestRunner({ pyTimeout: v })}
                  min={5}
                  max={300}
                  className="w-20"
                />
              </SettingRow>
            </CardContent>
          </Card>

          {/* ── Keyboard Shortcuts ──────────────────────────────────── */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Keyboard className="size-4" />
                Keyboard Shortcuts
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                {[
                  ["Toggle Terminal", "Ctrl+`"],
                  ["Toggle Sidebar", "Ctrl+B"],
                  ["Command Palette", "Ctrl+K"],
                  ["Run Query", "Ctrl+Enter"],
                  ["Show Shortcuts", "Shift+?"],
                ].map(([label, shortcut]) => (
                  <div key={label} className="flex justify-between">
                    <span className="text-muted-foreground">{label}</span>
                    <kbd className="px-2 py-0.5 bg-muted rounded text-xs font-mono">
                      {shortcut}
                    </kbd>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* ── About ───────────────────────────────────────────────── */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Info className="size-4" />
                About
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div>
                <span className="text-muted-foreground">Version: </span>
                <span className="font-mono">0.1.0</span>
              </div>
              <div>
                <span className="text-muted-foreground">API: </span>
                <span className="font-mono text-xs">
                  {import.meta.env.VITE_API_BASE || "http://localhost:8001/api"}
                </span>
              </div>
            </CardContent>
          </Card>
        </div>
      </ScrollArea>
    </div>
  );
}
