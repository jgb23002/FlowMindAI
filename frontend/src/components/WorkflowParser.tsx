import React, { useState } from 'react'
import { workflowAPI } from '../services/api'
import { AlertCircle, Lightbulb, CheckCircle } from 'lucide-react'
import type { ParseResponse } from '../services/types'

interface WorkflowParserProps {
  onSuccess: (parseResponse: ParseResponse) => void
}

export function WorkflowParser({ onSuccess }: WorkflowParserProps) {
  const [description, setDescription] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [lastResponse, setLastResponse] = useState<ParseResponse | null>(null)

  const handleParse = async () => {
    if (!description.trim()) {
      setError('Please describe your workflow')
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const response = await workflowAPI.parse(description)
      setLastResponse(response)
      onSuccess(response)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to parse workflow'
      setError(errorMessage)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <h2 className="text-2xl font-bold mb-4">Describe Your Workflow</h2>
        
        <div className="space-y-4">
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Example: Every Monday at 9am, summarize my unread emails and send me a Slack digest"
            className="w-full h-32 p-4 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
            disabled={isLoading}
          />

          <button
            onClick={handleParse}
            disabled={isLoading}
            className="w-full py-3 bg-gradient-to-r from-blue-600 to-emerald-600 text-white rounded-lg hover:from-blue-700 hover:to-emerald-700 disabled:opacity-50 transition font-semibold"
          >
            {isLoading ? 'Parsing...' : 'Generate Workflow'}
          </button>
        </div>

        <div className="mt-4 text-sm text-gray-600 space-y-2">
          <p className="font-semibold text-gray-700">Example workflows:</p>
          <ul className="list-disc list-inside space-y-1">
            <li>Send me daily email digests at 9am</li>
            <li>Post new blog posts to Twitter automatically</li>
            <li>Update spreadsheet when form is submitted</li>
            <li>Create calendar events from email invitations</li>
          </ul>
        </div>
      </div>

      {error && (
        <div className="card bg-red-50 border border-red-300">
          <div className="flex gap-3">
            <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0" />
            <div>
              <h3 className="font-semibold text-red-900">Error</h3>
              <p className="text-sm text-red-700">{error}</p>
            </div>
          </div>
        </div>
      )}

      {lastResponse && (
        <div className={`card ${lastResponse.success ? 'bg-green-50 border border-green-300' : 'bg-amber-50 border border-amber-300'}`}>
          <div className="flex gap-3 mb-4">
            {lastResponse.success ? (
              <>
                <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-green-900">Workflow Parsed Successfully</h3>
                  <p className="text-sm text-green-700">Confidence: {lastResponse.confidence_score}</p>
                </div>
              </>
            ) : (
              <>
                <AlertCircle className="w-6 h-6 text-amber-600 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-amber-900">Review Required</h3>
                  <p className="text-sm text-amber-700">The workflow needs your input</p>
                </div>
              </>
            )}
          </div>

          <div className="grid grid-cols-2 gap-4 text-sm mb-4">
            <div>
              <p className="text-gray-600 font-medium">Steps Found</p>
              <p className="text-lg font-bold">{lastResponse.steps_count}</p>
            </div>
            <div>
              <p className="text-gray-600 font-medium">Confidence</p>
              <p className="text-lg font-bold">{lastResponse.confidence_score}</p>
            </div>
          </div>

          {lastResponse.issues.length > 0 && (
            <div className="mb-4 p-3 bg-red-100 rounded text-sm text-red-800">
              <p className="font-semibold mb-2">Issues:</p>
              <ul className="list-disc list-inside space-y-1">
                {lastResponse.issues.map((issue, i) => (
                  <li key={i}>{issue}</li>
                ))}
              </ul>
            </div>
          )}

          {lastResponse.suggestions.length > 0 && (
            <div className="p-3 bg-blue-100 rounded text-sm text-blue-800">
              <div className="flex gap-2 items-start">
                <Lightbulb className="w-5 h-5 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="font-semibold mb-2">Suggestions:</p>
                  <ul className="space-y-1">
                    {lastResponse.suggestions.map((suggestion, i) => (
                      <li key={i}>{suggestion}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
