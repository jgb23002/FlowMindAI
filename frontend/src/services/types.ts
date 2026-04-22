export interface Workflow {
  id: string
  title: string
  description: string
  steps: WorkflowStep[]
  trigger: string
  trigger_config: Record<string, any>
  enabled: boolean
  created_at: string
  updated_at: string
  created_by?: string
  execution_count: number
  last_executed?: string
}

export interface WorkflowStep {
  id: string
  action_type: 'email' | 'slack' | 'http' | 'calendar' | 'database' | 'conditional' | 'delay' | 'webhook'
  description: string
  config: Record<string, any>
  parameters: Record<string, any>
  order: number
  depends_on?: string[]
}

export interface ParseResponse {
  success: boolean
  workflow?: Workflow
  workflow_id?: string
  steps_count: number
  confidence_score: string
  issues: string[]
  suggestions: string[]
  requires_review: boolean
}

export interface ExecutionResult {
  execution_id: string
  workflow_id: string
  status: 'success' | 'failed' | 'partial'
  steps_completed: number
  total_steps: number
  results: any[]
  errors: string[]
  execution_time_ms: number
}
