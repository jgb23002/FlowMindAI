import { useState } from 'react'
import { X, Plus, Trash2, Play } from 'lucide-react'

interface ExecuteModalProps {
  workflowTitle: string
  onExecute: (context: Record<string, string>, dryRun: boolean) => void
  onClose: () => void
}

export function ExecuteModal({ workflowTitle, onExecute, onClose }: ExecuteModalProps) {
  const [fields, setFields] = useState<{ key: string; value: string }[]>([
    { key: 'to', value: '' },
    { key: 'name', value: '' },
  ])
  const [dryRun, setDryRun] = useState(false)

  const addField = () => setFields([...fields, { key: '', value: '' }])

  const removeField = (i: number) => setFields(fields.filter((_, idx) => idx !== i))

  const updateField = (i: number, part: 'key' | 'value', val: string) => {
    const updated = [...fields]
    updated[i][part] = val
    setFields(updated)
  }

  const handleSubmit = () => {
    const context: Record<string, string> = {}
    fields.forEach(({ key, value }) => {
      if (key.trim()) context[key.trim()] = value
    })
    onExecute(context, dryRun)
    onClose()
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-lg">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-gray-200">
          <div>
            <h2 className="text-lg font-bold text-gray-900">Execute Workflow</h2>
            <p className="text-sm text-gray-500 mt-0.5">{workflowTitle}</p>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:bg-gray-100 transition">
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>

        {/* Body */}
        <div className="p-5 space-y-4">
          <p className="text-sm text-gray-600">
            Add input data that will be passed to the workflow steps (e.g. email recipient, form fields, message content).
          </p>

          <div className="space-y-2">
            {fields.map((field, i) => (
              <div key={i} className="flex gap-2 items-center">
                <input
                  type="text"
                  placeholder="key (e.g. to, name, message)"
                  value={field.key}
                  onChange={e => updateField(i, 'key', e.target.value)}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <input
                  type="text"
                  placeholder="value"
                  value={field.value}
                  onChange={e => updateField(i, 'value', e.target.value)}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <button
                  onClick={() => removeField(i)}
                  className="p-2 text-red-400 hover:text-red-600 hover:bg-red-50 rounded transition"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>

          <button
            onClick={addField}
            className="flex items-center gap-1 text-sm text-blue-600 hover:text-blue-800 transition"
          >
            <Plus className="w-4 h-4" /> Add field
          </button>

          <label className="flex items-center gap-2 text-sm text-gray-700 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={dryRun}
              onChange={e => setDryRun(e.target.checked)}
              className="rounded"
            />
            Dry run (simulate without sending emails/Slack messages)
          </label>

          {/* Common presets */}
          <div className="border-t border-gray-100 pt-3">
            <p className="text-xs text-gray-500 mb-2">Quick presets:</p>
            <div className="flex flex-wrap gap-2">
              {[
                { label: 'Email test', data: [{ key: 'to', value: 'test@example.com' }, { key: 'subject', value: 'Test' }, { key: 'body', value: 'Hello from FlowMind!' }] },
                { label: 'Form submit', data: [{ key: 'name', value: 'John Doe' }, { key: 'email', value: 'john@example.com' }, { key: 'message', value: 'Hello!' }] },
                { label: 'Slack test', data: [{ key: 'message', value: 'Test notification from FlowMind AI' }, { key: 'channel', value: '#general' }] },
              ].map(preset => (
                <button
                  key={preset.label}
                  onClick={() => setFields(preset.data)}
                  className="px-3 py-1 text-xs bg-gray-100 hover:bg-gray-200 rounded-full transition"
                >
                  {preset.label}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex gap-3 p-5 border-t border-gray-200">
          <button
            onClick={onClose}
            className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50 transition text-sm font-medium"
          >
            Cancel
          </button>
          <button
            onClick={handleSubmit}
            className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition text-sm font-medium"
          >
            <Play className="w-4 h-4" />
            {dryRun ? 'Simulate' : 'Execute'}
          </button>
        </div>
      </div>
    </div>
  )
}
