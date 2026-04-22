import { useState } from 'react'
import { WorkflowParser } from './components/WorkflowParser'
import { Dashboard } from './pages/Dashboard'
import type { ParseResponse } from './services/types'
import { Zap } from 'lucide-react'

export function App() {
  const [newWorkflow, setNewWorkflow] = useState<ParseResponse | null>(null)

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-emerald-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-r from-blue-600 to-emerald-600 rounded-lg">
                <Zap className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold gradient-text">FlowMind AI</h1>
                <p className="text-xs text-gray-600">Natural Language Workflow Automation</p>
              </div>
            </div>
            <div className="text-right text-xs text-gray-600">
              <p>powered by AI</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Parser */}
          <div className="lg:col-span-1">
            <WorkflowParser onSuccess={setNewWorkflow} />
          </div>

          {/* Right Column - Dashboard */}
          <div className="lg:col-span-2">
            <Dashboard newWorkflow={newWorkflow} />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Features</h3>
              <ul className="text-sm text-gray-600 space-y-1">
                <li><a href="#" className="hover:text-blue-600">Natural Language Parsing</a></li>
                <li><a href="#" className="hover:text-blue-600">Workflow Automation</a></li>
                <li><a href="#" className="hover:text-blue-600">API Integration</a></li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Support</h3>
              <ul className="text-sm text-gray-600 space-y-1">
                <li><a href="#" className="hover:text-blue-600">Documentation</a></li>
                <li><a href="#" className="hover:text-blue-600">API Reference</a></li>
                <li><a href="#" className="hover:text-blue-600">Examples</a></li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">About</h3>
              <p className="text-sm text-gray-600">FlowMind AI - Making automation accessible to everyone.</p>
            </div>
          </div>
          <div className="border-t border-gray-200 mt-8 pt-8 text-center text-sm text-gray-600">
            <p>&copy; 2024 FlowMind AI. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
