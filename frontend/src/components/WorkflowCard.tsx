import React from 'react'
import { Workflow } from '../services/types'
import { Play, FileText, Clock, AlertCircle } from 'lucide-react'

interface WorkflowCardProps {
  workflow: Workflow
  onExecute: (id: string) => void
  onEdit: (id: string) => void
  onDelete: (id: string) => void
}

export function WorkflowCard({ workflow, onExecute, onEdit, onDelete }: WorkflowCardProps) {
  return (
    <div className="card border border-gray-200 hover:shadow-lg transition">
      <div className="space-y-3">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <h3 className="text-lg font-semibold text-gray-900">{workflow.title}</h3>
            <p className="text-sm text-gray-600 mt-1">{workflow.description}</p>
          </div>
          {workflow.enabled ? (
            <span className="px-2 py-1 bg-green-100 text-green-800 text-xs font-medium rounded">
              Active
            </span>
          ) : (
            <span className="px-2 py-1 bg-gray-100 text-gray-800 text-xs font-medium rounded">
              Inactive
            </span>
          )}
        </div>

        <div className="grid grid-cols-2 gap-2 text-xs text-gray-600">
          <div className="flex items-center gap-1">
            <FileText className="w-4 h-4" />
            {workflow.steps.length} steps
          </div>
          <div className="flex items-center gap-1">
            <Clock className="w-4 h-4" />
            Executed {workflow.execution_count} times
          </div>
        </div>

        <div className="flex gap-2 pt-3 border-t border-gray-100">
          <button
            onClick={() => onExecute(workflow.id)}
            className="flex-1 flex items-center justify-center gap-2 px-3 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition text-sm font-medium"
          >
            <Play className="w-4 h-4" />
            Execute
          </button>
          <button
            onClick={() => onEdit(workflow.id)}
            className="flex-1 px-3 py-2 bg-gray-200 text-gray-900 rounded hover:bg-gray-300 transition text-sm font-medium"
          >
            Edit
          </button>
          <button
            onClick={() => onDelete(workflow.id)}
            className="px-3 py-2 bg-red-100 text-red-700 rounded hover:bg-red-200 transition text-sm font-medium"
          >
            Delete
          </button>
        </div>
      </div>
    </div>
  )
}
