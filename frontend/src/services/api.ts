import axios from 'axios'

const API_BASE_URL = '/api'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// API client for workflow operations
export const workflowAPI = {
  // Parse natural language description
  parse: async (description: string) => {
    const response = await api.post('/workflows/parse', { description })
    return response.data
  },

  // Get a specific workflow
  getWorkflow: async (workflowId: string) => {
    const response = await api.get(`/workflows/workflows/${workflowId}`)
    return response.data
  },

  // List all workflows
  listWorkflows: async () => {
    const response = await api.get('/workflows/workflows')
    return response.data
  },

  // Update a workflow
  updateWorkflow: async (workflowId: string, data: any) => {
    const response = await api.put(`/workflows/workflows/${workflowId}`, data)
    return response.data
  },

  // Delete a workflow
  deleteWorkflow: async (workflowId: string) => {
    const response = await api.delete(`/workflows/workflows/${workflowId}`)
    return response.data
  },

  // Execute a workflow
  executeWorkflow: async (workflowId: string, context?: any, dryRun?: boolean) => {
    const response = await api.post(`/workflows/execute/${workflowId}`, {
      context: context || {},
      dry_run: dryRun || false,
    })
    return response.data
  },

  // Get execution status
  getExecutionStatus: async (executionId: string) => {
    const response = await api.get(`/workflows/execution/${executionId}`)
    return response.data
  },

  // Validate workflow
  validateWorkflow: async (workflow: any) => {
    const response = await api.post('/workflows/validate', workflow)
    return response.data
  },

  // Health check
  healthCheck: async () => {
    const response = await api.get('/workflows/health')
    return response.data
  },
}
