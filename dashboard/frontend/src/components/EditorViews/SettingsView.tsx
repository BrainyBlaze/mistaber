import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Separator } from '@/components/ui/separator'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Settings,
  Palette,
  Terminal,
  Server,
  Keyboard,
  Info,
  ExternalLink
} from 'lucide-react'

export function SettingsView() {

  // Local settings state (would typically be persisted)
  const [settings, setSettings] = useState({
    theme: 'dark',
    fontSize: '14',
    autoSave: true,
    showLineNumbers: true,
    wordWrap: false,
    apiEndpoint: 'http://localhost:8000',
    terminalFontSize: '13',
  })

  const updateSetting = <K extends keyof typeof settings>(key: K, value: typeof settings[K]) => {
    setSettings(prev => ({ ...prev, [key]: value }))
  }

  return (
    <div className="h-full flex flex-col">
      <div className="p-4 border-b">
        <div className="flex items-center gap-2">
          <Settings className="size-5" />
          <h2 className="text-lg font-semibold">Settings</h2>
        </div>
        <p className="text-sm text-muted-foreground mt-1">
          Customize your Mistaber experience
        </p>
      </div>

      <ScrollArea className="flex-1 p-4">
        <div className="max-w-2xl space-y-6">
          {/* Appearance */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Palette className="size-4" />
                Appearance
              </CardTitle>
              <CardDescription>
                Customize the look and feel
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <Label>Theme</Label>
                  <p className="text-sm text-muted-foreground">Select color theme</p>
                </div>
                <Select value={settings.theme} onValueChange={(v) => updateSetting('theme', v)}>
                  <SelectTrigger className="w-32">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="dark">Dark</SelectItem>
                    <SelectItem value="light">Light</SelectItem>
                    <SelectItem value="system">System</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <Separator />

              <div className="flex items-center justify-between">
                <div>
                  <Label>Editor Font Size</Label>
                  <p className="text-sm text-muted-foreground">Size in pixels</p>
                </div>
                <Input
                  type="number"
                  value={settings.fontSize}
                  onChange={(e) => updateSetting('fontSize', e.target.value)}
                  className="w-20"
                  min="10"
                  max="24"
                />
              </div>
            </CardContent>
          </Card>

          {/* Editor */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Settings className="size-4" />
                Editor
              </CardTitle>
              <CardDescription>
                Code editor preferences
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <Label>Auto Save</Label>
                  <p className="text-sm text-muted-foreground">Automatically save changes</p>
                </div>
                <Switch
                  checked={settings.autoSave}
                  onCheckedChange={(v) => updateSetting('autoSave', v)}
                />
              </div>

              <Separator />

              <div className="flex items-center justify-between">
                <div>
                  <Label>Line Numbers</Label>
                  <p className="text-sm text-muted-foreground">Show line numbers in editor</p>
                </div>
                <Switch
                  checked={settings.showLineNumbers}
                  onCheckedChange={(v) => updateSetting('showLineNumbers', v)}
                />
              </div>

              <Separator />

              <div className="flex items-center justify-between">
                <div>
                  <Label>Word Wrap</Label>
                  <p className="text-sm text-muted-foreground">Wrap long lines</p>
                </div>
                <Switch
                  checked={settings.wordWrap}
                  onCheckedChange={(v) => updateSetting('wordWrap', v)}
                />
              </div>
            </CardContent>
          </Card>

          {/* Terminal */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Terminal className="size-4" />
                Terminal
              </CardTitle>
              <CardDescription>
                Terminal panel settings
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <Label>Terminal Font Size</Label>
                  <p className="text-sm text-muted-foreground">Size in pixels</p>
                </div>
                <Input
                  type="number"
                  value={settings.terminalFontSize}
                  onChange={(e) => updateSetting('terminalFontSize', e.target.value)}
                  className="w-20"
                  min="10"
                  max="20"
                />
              </div>
            </CardContent>
          </Card>

          {/* Connection */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Server className="size-4" />
                Connection
              </CardTitle>
              <CardDescription>
                Backend server configuration
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>API Endpoint</Label>
                <Input
                  value={settings.apiEndpoint}
                  onChange={(e) => updateSetting('apiEndpoint', e.target.value)}
                  placeholder="http://localhost:8000"
                />
                <p className="text-xs text-muted-foreground">
                  The URL of the Mistaber backend server
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Keyboard Shortcuts */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Keyboard className="size-4" />
                Keyboard Shortcuts
              </CardTitle>
              <CardDescription>
                View and customize shortcuts
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Toggle Terminal</span>
                  <kbd className="px-2 py-0.5 bg-muted rounded text-xs font-mono">Ctrl+`</kbd>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Toggle Sidebar</span>
                  <kbd className="px-2 py-0.5 bg-muted rounded text-xs font-mono">Ctrl+B</kbd>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Command Palette</span>
                  <kbd className="px-2 py-0.5 bg-muted rounded text-xs font-mono">Ctrl+K</kbd>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Run Query</span>
                  <kbd className="px-2 py-0.5 bg-muted rounded text-xs font-mono">Ctrl+Enter</kbd>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Show Shortcuts</span>
                  <kbd className="px-2 py-0.5 bg-muted rounded text-xs font-mono">Shift+?</kbd>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* About */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Info className="size-4" />
                About
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="text-sm">
                <span className="text-muted-foreground">Version: </span>
                <span className="font-mono">0.1.0</span>
              </div>
              <div className="text-sm">
                <span className="text-muted-foreground">Build: </span>
                <span className="font-mono">dashboard-finalization</span>
              </div>
              <Button variant="outline" size="sm" className="gap-2">
                <ExternalLink className="size-3" />
                View Documentation
              </Button>
            </CardContent>
          </Card>
        </div>
      </ScrollArea>
    </div>
  )
}
