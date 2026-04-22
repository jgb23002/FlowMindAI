import { CheckCircle, AlertCircle, XCircle, Clock } from 'lucide-react'

interface ExecutionResultProps {
  result: any
  isLoading?: boolean
}

export function ExecutionResult({ result, isLoading }: ExecutionResultProps) {
  if (isLoading) {
    return (
      <div className="card">
        <div className="flex items-center justify-center space-x-2">
          <Clock className="w-5 h-5 animate-spin text-blue-600" />
          <span>Executing workflow...</span>
        </div>
      </div>
    )
  }

  if (!result) return null

  const statusConfig = {
    success: { icon: CheckCircle, color: 'text-green-600', bg: 'bg-green-50', label: 'Success' },
    failed: { icon: XCircle, color: 'text-red-600', bg: 'bg-red-50', label: 'Failed' },
    partial: { icon: AlertCircle, color: 'text-amber-600', bg: 'bg-amber-50', label: 'Partial' },
  }

  const config = statusConfig[result.status as keyof typeof statusConfig] || statusConfig.failed
  const Icon = config.icon

  return (
    <div className={`card ${config.bg}`}>
      <div className="space-y-4">
        <div className="flex items-center gap-3">
          <Icon className={`w-6 h-6 ${config.color}`} />
          <div>
            <h3 className="font-semibold text-lg">{config.label}</h3>
            <p className="text-sm text-gray-600">Execution ID: {result.execution_id}</p>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-3 text-sm">
          <div>
            <p className="text-gray-600">Steps Completed</p>
            <p className="text-lg font-semibold">{result.steps_completed}/{result.total_steps}</p>
          </div>
          <div>
            <p className="text-gray-600">Time</p>
            <p className="text-lg font-semibold">{(result.execution_time_ms / 1000).toFixed(2)}s</p>
          </div>
          <div>
            <p className="text-gray-600">Status</p>
            <p className="text-lg font-semibold capitalize">{result.status}</p>
          </div>
        </div>

        {result.errors && result.errors.length > 0 && (
          <div className="mt-4 p-3 bg-red-100 border border-red-300 rounded text-sm text-red-800">
            <p className="font-semibold mb-2">Errors:</p>
            <ul className="list-disc list-inside space-y-1">
              {result.errors.map((error: string, i: number) => (
                <li key={i}>{error}</li>
              ))}
            </ul>
          </div>
        )}

        {result.results && result.results.length > 0 && (
          <div className="mt-4 p-3 bg-white rounded border border-gray-200 text-sm">
            <p className="font-semibold mb-2">Results:</p>
            <div className="space-y-2">
              {result.results.map((res: any, i: number) => (
                <div key={i} className="text-xs">
                  <span className="font-medium">{res.step_id}:</span> {res.status}
                  {res.message && ` - ${res.message}`}
                  {res.error && <span className="text-red-600"> ✗ {res.error}</span>}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
