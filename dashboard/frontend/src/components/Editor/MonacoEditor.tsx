import Editor, { type OnMount } from '@monaco-editor/react'
import { useCallback, useRef } from 'react'
import type { editor } from 'monaco-editor'
import { useSettingsStore } from '@/stores/settingsStore'

interface MonacoEditorProps {
  value: string
  onChange: (value: string) => void
  filename?: string
  readOnly?: boolean
}

// Detect language from filename
function getLanguage(filename?: string): string {
  if (!filename) return 'plaintext'
  if (filename.endsWith('.lp') || filename.endsWith('.asp')) return 'clingo'
  if (filename.endsWith('.yaml') || filename.endsWith('.yml')) return 'yaml'
  if (filename.endsWith('.json')) return 'json'
  if (filename.endsWith('.md')) return 'markdown'
  if (filename.endsWith('.py')) return 'python'
  return 'plaintext'
}

export function MonacoEditor({
  value,
  onChange,
  filename,
  readOnly = false,
}: MonacoEditorProps) {
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null)
  const settings = useSettingsStore((s) => s.editor)

  const handleMount: OnMount = useCallback((editor, monaco) => {
    editorRef.current = editor

    // Register Clingo/ASP language if not exists
    if (!monaco.languages.getLanguages().some((l: { id: string }) => l.id === 'clingo')) {
      monaco.languages.register({ id: 'clingo' })
      monaco.languages.setMonarchTokensProvider('clingo', {
        tokenizer: {
          root: [
            [/%.*$/, 'comment'],
            [/#[a-z]+/, 'keyword'],
            [/:-|:~|\.|,|;|\|/, 'delimiter'],
            [/not\b/, 'keyword'],
            [/[A-Z][a-zA-Z0-9_]*/, 'variable'],
            [/[a-z][a-zA-Z0-9_]*/, 'identifier'],
            [/\d+/, 'number'],
            [/"[^"]*"/, 'string'],
          ],
        },
      })
    }
  }, [])

  const language = getLanguage(filename)

  return (
    <Editor
      height="100%"
      language={language}
      value={value}
      onChange={(val) => onChange(val ?? '')}
      onMount={handleMount}
      theme="vs-dark"
      options={{
        readOnly,
        minimap: { enabled: settings.minimap },
        fontSize: settings.fontSize,
        fontFamily: 'JetBrains Mono, Menlo, Monaco, monospace',
        lineNumbers: settings.lineNumbers ? 'on' : 'off',
        scrollBeyondLastLine: false,
        automaticLayout: true,
        tabSize: settings.tabSize,
        wordWrap: settings.wordWrap ? 'on' : 'off',
      }}
    />
  )
}
