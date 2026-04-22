import { useEffect, useState } from 'react'
import { workflowAPI } from '../services/api'
import type { Workflow, ParseResponse } from '../services/types'
import { WorkflowCard } from '../components/WorkflowCard'
import { ExecutionResult } from '../components/ExecutionResult'
import { ExecuteModal } from '../components/ExecuteModal'
import { Plus, RefreshCw } from 'lucide-react'

interface DashboardProps {
  newWorkflow: ParseResponse | null
}

export function Dashboard({ newWorkflow }: DashboardProps) {
  const [workflows, setWorkflows] = useState<Workflow[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [executionResult, setExecutionResult] = useState<any>(null)
  const [isExecuting, setIsExecuting] = useState(false)
  const [modalWorkflow, setModalWorkflow] = useState<Workflow | null>(null)

  useEffect(() => { loadWorkflows() }, [])

  useEffect(() => {
    if (newWorkflow?.success && newWorkflow?.workflow_id) loadWorkflows()
  }, [newWorkflow])

  const loadWorkflows = async () => {
    setIsLoading(true)
    try {
      const data = await workflowAPI.listWorkflows()
      setWorkflows(data.workflows || [])
    } catch (error) {
      console.error('Failed to load workflows:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleExecute = (workflowId: string) => {
    const wf = workflows.find(w => w.id === workflowId)
    if (wf) setModalWorkflow(wf)
  }

  const handleModalExecute = async (context: Record<string, string>, dryRun: boolean) => {
    if (!modalWorkflow) return
    setIsExecuting(true)
    setExecutionResult(null)
    try {
      const result = await workflowAPI.executeWorkflow(modalWorkflow.id, context, dryRun)
      setExecutionResult(result)
      loadWorkflows()
    } catch (error) {
      console.error('Failed to execute workflow:', error)
      setExecutionResult({ status: 'failed', errors: ['Failed to execute workflow'] })
    } finally {
      setIsExecuting(false)
      setModalWorkflow(null)
    }
  }

  const handleDelete = async (workflowId: string) => {
    if (window.confirm('Are you sure you want to delete this workflow?')) {
      try {
        await workflowAPI.deleteWorkflow(workflowId)
        setWorkflows(workflows.filter(w => w.id !== workflowId))
      } catch (error) {
        console.error('Failed to delete workflow:', error)
      }
    }
  }

  return (
    <div className="space-y-6">
      {(isExecuting || executionResult) && (
        <ExecutionResult result={executionResult} isLoading={isExecuting} />
      )}

      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold">Your Workflows</h2>
          <button
            onClick={loadWorkflows}
            disabled={isLoading}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50 transition"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>

        {isLoading ? (
          <div className="text-center py-8 text-gray-600">Loading workflows...</div>
        ) : workflows.length === 0 ? (
          <div className="text-center py-12">
            <Plus className="w-12 h-12 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-600 font-medium">No workflows yet</p>
            <p className="text-sm text-gray-500">Create your first workflow above</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {workflows.map(workflow => (
              <WorkflowCard
                key={workflow.id}
                workflow={workflow}
                onExecute={handleExecute}
                onEdit={() => {}}
                onDelete={handleDelete}
              />
            ))}
          </div>
        )}
      </div>

      {modalWorkflow && (
        <ExecuteModal
          workflowTitle={modalWorkflow.title}
          onExecute={handleModalExecute}
          onClose={() => setModalWorkflow(null)}
        />
      )}
    </div>
  )
}
